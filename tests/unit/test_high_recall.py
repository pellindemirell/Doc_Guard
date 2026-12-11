import numpy as np
from PIL import Image
import pytest

from src.high_recall import fuse, inverse_box, multiline, preprocess, transformed
from src.models import Box, Detection, OcrToken


@pytest.mark.parametrize("turns",range(4))
@pytest.mark.parametrize("scale",[1.,1.5,2.])
def test_quarter_turn_scale_inverse_exact_edges(turns,scale):
    image=Image.new("RGB",(400,260),"white")
    output,matrix=transformed(image,turns=turns,scale=scale)
    original=Box(40,60,180,120)
    points=matrix@np.array([[x,y,1] for x in (original.x1,original.x2) for y in (original.y1,original.y2)]).T
    box=Box(int(round(points[0].min())),int(round(points[1].min())),
            int(round(points[0].max())),int(round(points[1].max())))
    box.validate(*output.size)
    assert inverse_box(box,matrix,image.size)==original


@pytest.mark.parametrize("angle",[-4.,-2.,2.,4.])
def test_deskew_inverse_conservatively_contains_original(angle):
    image=Image.new("RGB",(600,400),"white")
    _,matrix=transformed(image,turns=1,angle=angle,scale=2.)
    original=Box(100,130,260,170)
    points=matrix@np.array([[x,y,1] for x in (100,260) for y in (130,170)]).T
    transformed_box=Box(int(np.floor(points[0].min())),int(np.floor(points[1].min())),
                        int(np.ceil(points[0].max())),int(np.ceil(points[1].max())))
    mapped=inverse_box(transformed_box,matrix,image.size)
    assert mapped.x1<=original.x1 and mapped.y1<=original.y1
    assert mapped.x2>=original.x2 and mapped.y2>=original.y2
    mapped.validate(*image.size)


def test_inverse_clips_and_drops_fully_outside_boxes():
    matrix=np.array([[1,0,100],[0,1,100],[0,0,1]],float)
    assert inverse_box(Box(0,0,20,20),matrix,(400,300)) is None
    assert inverse_box(Box(90,90,150,150),matrix,(400,300))==Box(0,0,50,50)


def token(text,box,line=1,word=0):
    return OcrToken(text,Box(*box),90,1,1,line,word)


def test_multiline_email_retains_two_separate_regions():
    tokens=[token("alice",(30,20,90,40)),token("@example.org",(30,52,170,72),line=2)]
    result=multiline(tokens,300,200)
    assert len(result)==1 and result[0].kind=="email"
    assert len(result[0].boxes)==2 and result[0].validation=="needs_review"
    assert result[0].boxes[0].y2<result[0].boxes[1].y1


@pytest.mark.parametrize("box",[(30,150,170,170),(200,52,290,72)])
def test_distant_or_unaligned_email_fragments_are_not_joined(box):
    assert not multiline([token("alice",(30,20,90,40)),token("@example.org",box,line=2)],300,200)


def test_multiline_iban_and_unrelated_lines():
    result=multiline([token("TR00 0000 0000",(20,20,150,40)),
                      token("0000 0000 0000 00",(20,50,190,70),line=2)],300,200)
    assert len(result)==1 and result[0].kind=="iban_tr" and len(result[0].boxes)==2
    assert not multiline([token("meeting",(20,20,150,40)),token("notes",(20,50,100,70),line=2)],300,200)


def test_fusion_deduplicates_only_overlapping_same_kind():
    detections=[Detection("a","email",(Box(10,10,100,30),)),
                Detection("b","email",(Box(12,10,101,30),)),
                Detection("c","phone_tr",(Box(10,10,100,30),)),
                Detection("d","email",(Box(160,10,240,30),))]
    result=fuse(detections,300,200)
    assert len(result)==3 and len({d.id for d in result})==3
    assert len([d for d in result if d.kind=="email"])==2


@pytest.mark.parametrize("mode",["none","contrast","threshold","clahe"])
def test_preprocessing_keeps_dimensions_and_source(mode):
    image=Image.fromarray(np.tile(np.arange(120,dtype=np.uint8),(80,1)))
    before=image.tobytes()
    output=preprocess(image,mode)
    assert output.size==image.size and image.tobytes()==before
    if mode=="threshold": assert set(np.asarray(output).ravel())<={0,255}


def test_selected_passes_share_deadline_and_preserve_source_coordinates(monkeypatch):
    import src.high_recall as module
    calls=[]
    def fake(image,**kwargs):
        calls.append(kwargs)
        return [Detection("a","email",(Box(0,0,8,8),))]
    monkeypatch.setattr(module,"analyze",fake)
    result=module.analyze_document(Image.new("RGB",(10,10)))
    assert len(calls)==3 and len({c["_deadline"] for c in calls})==1
    assert calls[1]["psm"]==11 and calls[2]["mode"]=="threshold"
    assert result[0].boxes==(Box(0,0,8,8),)


def test_exhausted_global_budget_does_not_start_ocr(monkeypatch):
    import src.high_recall as module
    from src.runtime import OcrError
    monkeypatch.setattr(module,"runtime_info",lambda:{})
    monkeypatch.setattr(module,"read_tokens",lambda *a,**k:pytest.fail("OCR must not start after deadline"))
    with pytest.raises(OcrError,match="elle"):
        module.analyze(Image.new("RGB",(40,40)),_deadline=0.)
