"""Inspect the OCR runtime without logging image or OCR contents."""
import os
import shutil

import pytesseract


class OcrError(RuntimeError):
    """Safe error message for the UI."""


def configure_tesseract() -> str:
    command = os.environ.get("DOCGUARD_TESSERACT_CMD") or shutil.which("tesseract")
    if not command:
        raise OcrError("Tesseract bulunamadı. Kurulum yönergesini izleyin veya alanları elle ekleyin.")
    pytesseract.pytesseract.tesseract_cmd = command
    return command


def runtime_info() -> dict:
    configure_tesseract()
    try:
        version = str(pytesseract.get_tesseract_version())
        languages = pytesseract.get_languages(config="")
    except (OSError, RuntimeError, pytesseract.TesseractError):
        raise OcrError("OCR ortamı çalıştırılamadı; Tesseract kurulumunu kontrol edin.") from None
    if not {"tur", "eng"}.issubset(languages):
        raise OcrError("OCR için Türkçe (tur) ve İngilizce (eng) dil paketleri gerekli. Elle inceleme kullanılabilir.")
    return {"version": version, "languages": sorted(languages)}
