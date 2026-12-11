"""Flatten selected rectangles into pixels on a fresh metadata-free RGB surface."""
from io import BytesIO

from PIL import Image, ImageDraw

from src.models import Box


def redact_png(image: Image.Image, boxes: list[Box]) -> bytes:
    for box in boxes:
        box.validate(*image.size)
    clean = Image.new("RGB", image.size)
    clean.paste(image.convert("RGB"))
    draw = ImageDraw.Draw(clean)
    for box in boxes:
        draw.rectangle((box.x1, box.y1, box.x2 - 1, box.y2 - 1), fill=(0, 0, 0))
    buffer = BytesIO()
    clean.save(buffer, format="PNG", optimize=False)
    return buffer.getvalue()
