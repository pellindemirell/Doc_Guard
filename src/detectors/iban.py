import re

PATTERN = re.compile(r"(?<![A-Za-z0-9])TR(?:[ \t]*[0-9]){24}(?![ \t]*[0-9])", re.IGNORECASE)
OCR_PATTERN = re.compile(r"(?<![A-Za-z0-9])TR(?:[ \t]*[0-9OIl]){24}(?![ \t]*[0-9OIl])", re.IGNORECASE)


def normalize_ocr(value: str) -> str:
    value = "".join(value.split()).upper()
    return value[:2] + value[2:].translate(str.maketrans({"O": "0", "I": "1", "L": "1"}))


def valid_checksum(value: str) -> bool:
    value = "".join(value.split()).upper()
    if not re.fullmatch(r"TR[0-9]{24}", value):
        return False
    return int(value[4:] + "2927" + value[2:4]) % 97 == 1
