"""Deterministic per-line detection, preserving the complete matched token area."""
from hashlib import sha256

from src.detectors import email, iban, phone, tckn
from src.geometry import union_box
from src.models import Detection, OcrToken
from src.text_mapping import line_views


def detect(tokens: list[OcrToken], width: int, height: int) -> list[Detection]:
    results = {}
    rules = [("tckn", tckn.PATTERN, tckn.valid_checksum),
             ("iban_tr", iban.OCR_PATTERN, iban.valid_checksum),
             ("phone_tr", phone.PATTERN, None), ("email", email.PATTERN, None)]
    for regular, _compact in line_views(tokens):
        for kind, pattern, checksum in rules:
            matches = phone.matches(regular.text) if kind == "phone_tr" else pattern.finditer(regular.text)
            for match in matches:
                indices = regular.indices(*match.span())
                if not indices:
                    continue
                box = union_box([tokens[i].box for i in indices], width, height)
                value = "".join(match.group().split())
                validation = "format_valid" if checksum is None else (
                    "checksum_valid" if checksum(value) else "needs_review")
                if kind == "iban_tr" and iban.normalize_ocr(value) != value.upper():
                    validation = "needs_review"
                identity = f"{kind}:{box.x1}:{box.y1}:{box.x2}:{box.y2}"
                identifier = sha256(identity.encode()).hexdigest()[:16]
                results[identity] = Detection(identifier, kind, (box,), validation=validation)
    # Different kinds may overlap; preserve coverage instead of discarding a candidate.
    return sorted(results.values(), key=lambda d: (d.boxes[0].y1, d.boxes[0].x1, d.kind))
