from io import BytesIO
from pathlib import Path
import tempfile

from PIL import Image
import pytest

from src.detectors.pipeline import detect
from src.image_io import document_input, load_image, sample_bytes
from src.ocr import extract_tokens
from src.runtime import OcrError, runtime_info
from src.workflow import DocumentSession


@pytest.mark.ocr
def test_real_turkish_and_english_pipeline():
    assert {"tur", "eng"} <= set(runtime_info()["languages"])
    image = document_input("demo", sample_id="sample-01")
    tokens = extract_tokens(image)
    assert tokens and all(0 <= t.box.x1 < t.box.x2 <= image.width for t in tokens)
    detections = detect(tokens, *image.size)
    assert {d.kind for d in detections} == {"tckn", "iban_tr", "phone_tr", "email"}
    session = DocumentSession(image)
    session.replace(detections)
    output = session.approve_and_export(reviewed=True)
    assert Image.open(BytesIO(output)).mode == "RGB" and session.downloadable


@pytest.mark.ocr
def test_real_ocr_normalized_exif_and_cleanup():
    before = {p.name for p in Path(tempfile.gettempdir()).glob("tess_*")}
    image = load_image(sample_bytes("sample-06", public_only=False))
    assert image.size == (1200, 800)
    assert extract_tokens(image)
    after = {p.name for p in Path(tempfile.gettempdir()).glob("tess_*")}
    assert after <= before


def test_ocr_error_allows_manual_flow(monkeypatch):
    import src.ocr as module
    monkeypatch.setattr(module, "runtime_info", lambda: {"languages": ["tur", "eng"]})
    def timeout(*args, **kwargs):
        raise RuntimeError("mocked timeout")
    monkeypatch.setattr(module.pytesseract, "image_to_data", timeout)
    with pytest.raises(OcrError, match="elle"):
        extract_tokens(Image.new("RGB", (100, 100)))
    from src.models import Box, Detection
    session = DocumentSession(Image.new("RGB", (100, 100), "white"))
    session.replace([Detection("manual", "manual", (Box(10, 10, 50, 40),), "manual", "not_applicable")])
    assert session.approve_and_export(reviewed=True)
