"""Freeze synthetic family-disjoint development/evaluation data before OCR tuning."""
from hashlib import sha256
from io import BytesIO
import json
import math
from pathlib import Path
import random
import sys

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.detectors.tckn import valid_checksum

DEST = ROOT / "data/recall-v1"
GROUPS = ("normal", "rotated", "skewed", "blurred", "low_resolution",
          "low_contrast", "jpeg", "multiline", "negative")


def map_box(box, point, width, height):
    points = [point(x, y) for x in (box["x1"], box["x2"]) for y in (box["y1"], box["y2"])]
    return dict(x1=max(0, math.floor(min(x for x, y in points))),
                y1=max(0, math.floor(min(y for x, y in points))),
                x2=min(width, math.ceil(max(x for x, y in points))),
                y2=min(height, math.ceil(max(y for x, y in points))))


def generate():
    if (DEST / "lock.json").exists():
        raise SystemExit("Dataset already locked; refusing to regenerate or overwrite.")
    samples = []
    for split, families in (("development", 4), ("evaluation", 12)):
        for family in range(families):
            for group_index, group in enumerate(GROUPS):
                number = family * len(GROUPS) + group_index
                seed = (2026120200 if split == "development" else 2026129900) + number
                rng = random.Random(seed)
                # Evaluation uses different layout families, typography, positions and content namespace.
                is_dev = split == "development"
                width, height = ((1200 + 40 * family, 900) if is_dev else (1360 + 24 * family, 1040))
                margin = 60 + family * 3 if is_dev else 98 + family * 5
                font = ImageFont.truetype(str(ROOT / "assets/fonts/NotoSans-Regular.ttf"),
                                          28 + family % 3 if is_dev else 30 + family % 5)
                small = ImageFont.truetype(str(ROOT / "assets/fonts/NotoSans-Regular.ttf"), 20)
                image = Image.new("RGB", (width, height), "white")
                draw = ImageDraw.Draw(image)
                # A byte-identical rebuild of the historical set requires its original dataset commit.
                draw.text((margin, 35), "DOCGUARD / FICTIONAL BENCHMARK", font=small, fill="#172b45")
                title = ("Laboratory practice record " if is_dev else "Independent synthetic dossier ") + str(family+1)
                draw.text((margin, 90), title, font=font, fill="#172b45")
                draw.text((margin, 145), "Kurgu belgedir. Kimlik ve banka değerleri bilerek geçersizdir.", font=small, fill="#475569")
                serial = (100000 if is_dev else 700000) + number
                identity = str(10000000000 + serial * 10)
                if valid_checksum(identity):
                    identity = identity[:-1] + str((int(identity[-1]) + 1) % 10)
                values = [identity, "TR00 " + " ".join([f"{rng.randrange(10000):04}" for _ in range(5)]) + f" {rng.randrange(100):02}",
                          f"+90 (555) {serial//1000:03} {serial%1000//10:02} {serial%10:02}",
                          f"{'practice' if is_dev else 'dossier'}.{serial}@example.org"]
                expected = []
                if group == "negative":
                    draw.text((margin, 270), "Toplantı notu: paylaşılacak hassas alan bulunmuyor.", font=font, fill="#172b45")
                    draw.text((margin, 360), "Tarih 02.12.2026 / stok ABC-2048 / tutar 720 TL", font=font, fill="#172b45")
                else:
                    for row, (kind, label, value) in enumerate(zip(
                            ("tckn", "iban_tr", "phone_tr", "email"),
                            ("T.C. Kimlik", "IBAN", "Telefon", "E-posta"), values)):
                        y = 235 + row * (140 if not is_dev else 135)
                        x = margin + (270 if is_dev else (40 + family % 3 * 25))
                        draw.text((margin, y if is_dev else y-36), label + ":", font=small, fill="#475569")
                        parts = [value]
                        if group == "multiline" and kind == "email":
                            parts = value.split("@")
                            parts[1] = "@" + parts[1]
                        elif group == "multiline" and kind == "iban_tr":
                            parts = [value[:19], value[19:].strip()]
                        boxes = []
                        for line, part in enumerate(parts):
                            py = y + line * 42
                            box = draw.textbbox((x, py), part, font=font)
                            draw.text((x, py), part, font=font, fill="#172b45")
                            boxes.append(dict(zip(("x1", "y1", "x2", "y2"), box)))
                        expected.append(dict(kind=kind, boxes=boxes))
                if group == "blurred":
                    image = image.filter(ImageFilter.GaussianBlur(1.4 + family % 3 * .2))
                elif group == "low_resolution":
                    scale = .45
                    size = (int(width*scale), int(height*scale))
                    image = image.resize(size, Image.Resampling.LANCZOS)
                    for item in expected:
                        item["boxes"] = [map_box(b, lambda x,y:(x*scale,y*scale), *size) for b in item["boxes"]]
                elif group == "low_contrast":
                    image = ImageEnhance.Contrast(image).enhance(.15)
                elif group == "skewed":
                    angle = (-1 if family % 2 else 1) * (2 + family % 3)
                    image = image.rotate(angle, resample=Image.Resampling.BICUBIC, fillcolor="white")
                    a = math.radians(angle)
                    point = lambda x,y:(math.cos(a)*(x-width/2)+math.sin(a)*(y-height/2)+width/2,
                                        -math.sin(a)*(x-width/2)+math.cos(a)*(y-height/2)+height/2)
                    for item in expected:
                        item["boxes"] = [map_box(b, point, width, height) for b in item["boxes"]]
                elif group == "rotated":
                    turns = 1 + family % 3
                    for _ in range(turns):
                        image = image.transpose(Image.Transpose.ROTATE_90)
                        for item in expected:
                            item["boxes"] = [dict(x1=b["y1"], y1=width-b["x2"], x2=b["y2"], y2=width-b["x1"]) for b in item["boxes"]]
                        width, height = height, width
                suffix = ".jpg" if group == "jpeg" else ".png"
                path = Path(split) / f"{split}-{number:03}{suffix}"
                output = DEST / path
                output.parent.mkdir(parents=True, exist_ok=True)
                image.save(output, **({"quality":32, "subsampling":2} if suffix==".jpg" else {}))
                samples.append(dict(id=f"{split}-{number:03}", split=split,
                                    family=f"{'practice-row' if is_dev else 'dossier-stack'}-{family:02}",
                                    group=group, seed=seed, path=path.as_posix(),
                                    sha256=sha256(output.read_bytes()).hexdigest(),
                                    width=image.width, height=image.height, expected=expected))
    manifest = {"schema":1, "seed_policy":"2026120200 development; 2026129900 evaluation",
                "matching":"unchanged scripts.evaluate.score; kind and union IoU >= 0.5",
                "samples":samples}
    raw = (json.dumps(manifest, ensure_ascii=False, indent=2)+"\n").encode()
    (DEST / "manifest.json").write_bytes(raw)
    (DEST / "lock.json").write_text(json.dumps({"manifest_sha256":sha256(raw).hexdigest(),
        "development_documents":36,"evaluation_documents":108,
        "policy":"Family-disjoint, locked before optimization. Evaluation only after candidate freeze."},indent=2)+"\n",encoding="utf-8")
    print("Locked 36 development and 108 independent evaluation documents.")


if __name__ == "__main__":
    generate()
