"""Experimental recall pipeline; no caches, uploads, UI changes or external services."""
from dataclasses import replace
from hashlib import sha256
import math
import statistics
from time import monotonic

import numpy as np
from PIL import Image, ImageFilter, ImageOps
import pytesseract

from src.config import OCR_TIMEOUT
from src.detectors import email, iban
from src.detectors.pipeline import detect
from src.geometry import overlap_area, union_area, union_box
from src.models import Box, Detection, OcrToken
from src.runtime import OcrError, runtime_info
from src.text_mapping import line_views


def preprocess(image, mode):
    gray = image.convert("L")
    if mode == "contrast":
        return ImageOps.autocontrast(gray)
    if mode == "threshold":
        data = np.asarray(gray, dtype=np.int16)
        mean = np.asarray(gray.filter(ImageFilter.BoxBlur(15)), dtype=np.int16)
        return Image.fromarray(np.where(data < mean-8, 0, 255).astype(np.uint8))
    if mode == "clahe":
        # Clipped tile histograms, redistributed excess, bilinear tile-center interpolation.
        data = np.asarray(gray)
        h, w = data.shape
        ny, nx = min(8,h), min(8,w)
        ys, xs = np.linspace(0,h,ny+1,dtype=int), np.linspace(0,w,nx+1,dtype=int)
        luts = np.zeros((ny,nx,256), dtype=np.float32)
        for y in range(ny):
            for x in range(nx):
                tile = data[ys[y]:ys[y+1],xs[x]:xs[x+1]]
                hist = np.bincount(tile.ravel(), minlength=256)
                clipped = np.minimum(hist, max(1,int(2*tile.size/256)))
                excess = int(hist.sum()-clipped.sum())
                clipped += excess//256
                clipped[:excess%256] += 1
                luts[y,x] = np.cumsum(clipped)*255/tile.size
        fy = np.clip((np.arange(h)+.5)*ny/h-.5, 0, ny-1)
        fx = np.clip((np.arange(w)+.5)*nx/w-.5, 0, nx-1)
        y0, x0 = fy.astype(int), fx.astype(int)
        y1, x1 = np.minimum(y0+1,ny-1), np.minimum(x0+1,nx-1)
        wy, wx = (fy-y0)[:,None], (fx-x0)[None,:]
        top = luts[y0[:,None],x0[None,:],data]*(1-wx)+luts[y0[:,None],x1[None,:],data]*wx
        bottom = luts[y1[:,None],x0[None,:],data]*(1-wx)+luts[y1[:,None],x1[None,:],data]*wx
        return Image.fromarray(np.clip(top*(1-wy)+bottom*wy,0,255).astype(np.uint8))
    return image


def projection_angle(image):
    gray = ImageOps.autocontrast(image.convert("L"))
    gray.thumbnail((500,500))
    scores = []
    for angle in np.arange(-5,5.01,.5):
        data = np.asarray(gray.rotate(float(angle),fillcolor=255)) < 160
        row = data.sum(axis=1).astype(float)
        scores.append((float(np.square(np.diff(row)).sum()), float(angle)))
    best = max(scores)
    zero = next(score for score,angle in scores if angle==0)
    return best[1] if best[0] > zero*1.25 and abs(best[1]) >= 1 else 0.


def transformed(image, turns=0, angle=0., scale=1.):
    """Return processed image and exact affine original->processed edge transform."""
    result, matrix = image, np.eye(3)
    for _ in range(turns%4):
        w = result.width
        matrix = np.array([[0,1,0],[-1,0,w],[0,0,1]],float) @ matrix
        result = result.transpose(Image.Transpose.ROTATE_90)
    if angle:
        a = math.radians(angle)
        c, s, cx, cy = math.cos(a), math.sin(a), result.width/2, result.height/2
        rotation = np.array([[c,s,cx-c*cx-s*cy],[-s,c,cy+s*cx-c*cy],[0,0,1]])
        matrix = rotation @ matrix
        result = result.rotate(angle,resample=Image.Resampling.BICUBIC,fillcolor="white")
    if scale != 1:
        size = (max(1,round(result.width*scale)),max(1,round(result.height*scale)))
        matrix = np.diag([size[0]/result.width,size[1]/result.height,1]) @ matrix
        result = result.resize(size,Image.Resampling.LANCZOS)
    return result, matrix


def inverse_box(box, matrix, size):
    points = np.array([[x,y,1] for x in (box.x1,box.x2) for y in (box.y1,box.y2)]).T
    original = np.linalg.inv(matrix) @ points
    x1, y1 = np.floor(original[:2].min(axis=1)+1e-7).astype(int)
    x2, y2 = np.ceil(original[:2].max(axis=1)-1e-7).astype(int)
    x1,y1,x2,y2 = max(0,int(x1)),max(0,int(y1)),min(size[0],int(x2)),min(size[1],int(y2))
    return Box(x1,y1,x2,y2) if x1<x2 and y1<y2 else None


def read_tokens(image, psm=6, timeout=OCR_TIMEOUT):
    try:
        data = pytesseract.image_to_data(image,lang="tur+eng",config=f"--psm {psm}",
                                        output_type=pytesseract.Output.DICT,timeout=max(.1,timeout))
    except (RuntimeError,OSError,pytesseract.TesseractError):
        raise OcrError("OCR tamamlanamadı veya süre doldu. Alanları elle ekleyebilirsiniz.") from None
    tokens=[]
    for i,text in enumerate(data["text"]):
        if not text.strip(): continue
        x,y,w,h = [int(data[k][i]) for k in ("left","top","width","height")]
        if w<=0 or h<=0: continue
        tokens.append(OcrToken(text,Box(max(0,x),max(0,y),min(image.width,x+w),min(image.height,y+h)),
                               float(data["conf"][i]),int(data["block_num"][i]),int(data["par_num"][i]),
                               int(data["line_num"][i]),int(data["word_num"][i])))
    return tokens


def multiline(tokens, width, height):
    rows={}
    for t in tokens:
        rows.setdefault((t.block_id,t.paragraph_id,t.line_id),[]).append(t)
    rows=sorted(rows.values(),key=lambda row:min(t.box.y1 for t in row))
    result=[]
    for first,second in zip(rows,rows[1:]):
        a,b=union_box([t.box for t in first],width,height,0),union_box([t.box for t in second],width,height,0)
        median=statistics.median(t.box.y2-t.box.y1 for t in first+second)
        if not (0<=b.y1-a.y2<=2*median and abs(a.x1-b.x1)<=3*median): continue
        ordered=sorted(first,key=lambda t:t.box.x1)+sorted(second,key=lambda t:t.box.x1)
        joined=[replace(t,block_id=0,paragraph_id=0,line_id=0,word_index=i) for i,t in enumerate(ordered)]
        view=line_views(joined)[0][0]
        for kind,pattern in (("email",email.PATTERN),("iban_tr",iban.OCR_PATTERN)):
            for match in pattern.finditer(view.text):
                ids=view.indices(*match.span())
                if not any(i<len(first) for i in ids) or not any(i>=len(first) for i in ids): continue
                boxes=tuple(union_box([ordered[i].box for i in ids if (i<len(first))==top],width,height)
                            for top in (True,False))
                result.append(Detection("multiline",kind,boxes,validation="needs_review"))
    return result


def fuse(detections, width, height):
    results=[]
    # Prefer multi-line candidates over their partial same-kind matches.
    for item in sorted(detections,key=lambda d:(-len(d.boxes),d.kind)):
        duplicate=False
        for index,existing in enumerate(results):
            if item.kind!=existing.kind: continue
            intersection=overlap_area(list(item.boxes),list(existing.boxes))
            minimum=min(union_area(list(item.boxes)),union_area(list(existing.boxes)))
            if minimum and intersection/minimum>=.65:
                if len(item.boxes)==len(existing.boxes)==1:
                    areas=[item.boxes[0].area,existing.boxes[0].area]
                    if max(areas)<=min(areas)*1.35:
                        results[index]=replace(existing,boxes=(union_box([*existing.boxes,*item.boxes],width,height,0),))
                duplicate=True
                break
        if not duplicate:
            results.append(item)
    identified=[]
    for item in results:
        identity=item.kind+":"+":".join(str(b.to_dict()) for b in item.boxes)
        identified.append(replace(item,id=sha256(identity.encode()).hexdigest()[:16]))
    return sorted(identified,key=lambda d:(d.boxes[0].y1,d.boxes[0].x1,d.kind))


def analyze(image, *, psm=6, mode="none", orientation=True, deskew=False, upscale=False,
            multi=True, correction=False, _deadline=None):
    runtime_info()
    deadline=_deadline if _deadline is not None else monotonic()+OCR_TIMEOUT
    gray=ImageOps.autocontrast(image.convert("L"))
    small=gray.copy(); small.thumbnail((400,400))
    ink=np.asarray(small)<160
    horizontal=float(np.var(ink.sum(axis=1)))
    vertical=float(np.var(ink.sum(axis=0)))
    first_turn=1 if orientation and vertical>horizontal*2 else 0
    turns=[first_turn,(first_turn+2)%4] if orientation else [0]
    choices=[]
    for turn in turns:
        turned,_=transformed(image,turn)
        angle=projection_angle(turned) if deskew else 0.
        scale=2. if upscale and max(turned.size)<1000 else 1.
        processed,matrix=transformed(image,turn,angle,scale)
        processed=preprocess(processed,mode)
        remaining=deadline-monotonic()
        if remaining<=0:
            raise OcrError("OCR süresi doldu. Alanları elle ekleyebilirsiniz.")
        tokens=read_tokens(processed,psm,remaining)
        if correction:
            # Only digit-heavy single tokens; never convert arbitrary words or emails.
            repaired=[]
            for t in tokens:
                candidate=t.text.translate(str.maketrans({"O":"0","I":"1","l":"1"}))
                if len(candidate)==11 and candidate.isdigit() and sum(c.isdigit() for c in t.text)>=9:
                    repaired.append(replace(t,text=candidate))
                else: repaired.append(t)
            tokens=repaired
        found=detect(tokens,*processed.size)
        if multi: found+=multiline(tokens,*processed.size)
        quality=statistics.mean(max(0,t.confidence) for t in tokens) if tokens else 0.
        choices.append((len(fuse(found,*processed.size)),quality,found,matrix))
        if quality>=75: break
        if monotonic()>=deadline: break
    _,_,found,matrix=max(choices,key=lambda c:(c[0],c[1]))
    mapped=[]
    for d in found:
        boxes=tuple(b for box in d.boxes if (b:=inverse_box(box,matrix,image.size)) is not None)
        if boxes: mapped.append(replace(d,boxes=boxes))
    return fuse(mapped,*image.size)


def analyze_document(image):
    """Chosen development candidate; global timeout includes all three OCR passes."""
    deadline=monotonic()+OCR_TIMEOUT
    primary=analyze(image,_deadline=deadline)
    sparse=analyze(image,psm=11,deskew=True,upscale=True,_deadline=deadline)
    threshold=analyze(image,deskew=True,upscale=True,mode="threshold",_deadline=deadline)
    # Thresholded/deskewed geometry wins large disagreements; comparable boxes use union.
    # Multi-line candidates always retain their separate line regions.
    return fuse([*threshold,*sparse,*primary],*image.size)
