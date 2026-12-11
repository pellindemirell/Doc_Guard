"""Real OCR only; callers may continue manual review on OcrError."""
from PIL import Image
import pytesseract

from src.config import OCR_TIMEOUT
from src.models import Box, OcrToken
from src.runtime import OcrError, runtime_info


def extract_tokens(image: Image.Image, timeout: int = OCR_TIMEOUT) -> list[OcrToken]:
    runtime_info()
    try:
        data = pytesseract.image_to_data(image, lang="tur+eng", config="--psm 6",
                                         output_type=pytesseract.Output.DICT, timeout=timeout)
    except (RuntimeError, OSError, pytesseract.TesseractError):
        raise OcrError("OCR tamamlanamadı veya 30 saniyelik süre doldu. Alanları elle ekleyebilirsiniz.") from None
    tokens = []
    for i, text in enumerate(data["text"]):
        if not text.strip():
            continue
        x, y, w, h = (int(data[key][i]) for key in ("left", "top", "width", "height"))
        if w <= 0 or h <= 0:
            continue
        box = Box(max(0, x), max(0, y), min(image.width, x+w), min(image.height, y+h))
        tokens.append(OcrToken(text, box.validate(*image.size), float(data["conf"][i]),
                               int(data["block_num"][i]), int(data["par_num"][i]),
                               int(data["line_num"][i]), int(data["word_num"][i])))
    return tokens
