"""DocGuard's OCR override and fail-closed mode settings."""
import pytesseract
import pytest

from src.config import get_mode
from src.runtime import OcrError, configure_tesseract


@pytest.fixture(autouse=True)
def restore_tesseract_cmd():
    previous = pytesseract.pytesseract.tesseract_cmd
    yield
    pytesseract.pytesseract.tesseract_cmd = previous


def test_docguard_tesseract_cmd_wins_over_path(monkeypatch):
    monkeypatch.setenv("DOCGUARD_TESSERACT_CMD", "configured-tesseract")
    monkeypatch.setattr("src.runtime.shutil.which", lambda name: "path-tesseract")
    assert configure_tesseract() == "configured-tesseract"
    assert pytesseract.pytesseract.tesseract_cmd == "configured-tesseract"


def test_unset_tesseract_cmd_uses_path(monkeypatch):
    monkeypatch.delenv("DOCGUARD_TESSERACT_CMD", raising=False)
    monkeypatch.setattr("src.runtime.shutil.which", lambda name: "path-tesseract")
    assert configure_tesseract() == "path-tesseract"


def test_missing_tesseract_is_a_safe_error(monkeypatch):
    monkeypatch.delenv("DOCGUARD_TESSERACT_CMD", raising=False)
    monkeypatch.setattr("src.runtime.shutil.which", lambda name: None)
    with pytest.raises(OcrError):
        configure_tesseract()


@pytest.mark.parametrize(("mode", "expected"), [
    (None, "demo"),
    ("demo", "demo"),
    ("local", "local"),
    ("", "demo"),
])
def test_mode_requires_explicit_opt_in_for_local(monkeypatch, mode, expected):
    if mode is None:
        monkeypatch.delenv("DOCGUARD_MODE", raising=False)
    else:
        monkeypatch.setenv("DOCGUARD_MODE", mode)
    assert get_mode() == expected
