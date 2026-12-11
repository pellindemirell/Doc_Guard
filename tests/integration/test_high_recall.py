from pathlib import Path

from PIL import Image
import pytest

from src.high_recall import analyze_document
from src.image_io import load_image
from src.workflow import DocumentSession

ROOT=Path(__file__).resolve().parents[2]


@pytest.mark.ocr
@pytest.mark.parametrize("number",[1,4,7])
def test_real_selected_pipeline_rotated_low_resolution_and_multiline(number):
    image=load_image((ROOT/f"data/recall-v1/development/development-{number:03}.png").read_bytes())
    detections=analyze_document(image)
    assert {d.kind for d in detections}=={"tckn","iban_tr","phone_tr","email"}
    for detection in detections:
        for box in detection.boxes: box.validate(*image.size)
    session=DocumentSession(image); session.replace(detections)
    session.approve_and_export(reviewed=True)
    assert session.downloadable
