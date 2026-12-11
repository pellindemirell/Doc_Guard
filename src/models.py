"""Coordinates always refer to the EXIF-normalized original image."""
from dataclasses import asdict, dataclass
from typing import Literal

Kind = Literal["tckn", "iban_tr", "phone_tr", "email", "manual"]
KINDS = {"tckn", "iban_tr", "phone_tr", "email", "manual"}
VALIDATIONS = {"format_valid", "checksum_valid", "needs_review", "not_applicable"}


@dataclass(frozen=True)
class Box:
    x1: int
    y1: int
    x2: int
    y2: int

    def __post_init__(self):
        if any(type(v) is not int for v in (self.x1, self.y1, self.x2, self.y2)):
            raise ValueError("Kutu koordinatları tam sayı olmalı.")
        if not (0 <= self.x1 < self.x2 and 0 <= self.y1 < self.y2):
            raise ValueError("Kutu boş veya koordinatları geçersiz.")

    def validate(self, width: int, height: int) -> "Box":
        if self.x2 > width or self.y2 > height:
            raise ValueError("Kutu görüntü sınırları dışında.")
        return self

    @property
    def area(self) -> int:
        return (self.x2 - self.x1) * (self.y2 - self.y1)

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass(frozen=True)
class OcrToken:
    text: str
    box: Box
    confidence: float
    block_id: int = 0
    paragraph_id: int = 0
    line_id: int = 0
    word_index: int = 0


@dataclass(frozen=True)
class Detection:
    id: str
    kind: Kind
    boxes: tuple[Box, ...]
    source: str = "auto"
    validation: str = "needs_review"
    selected: bool = True

    def to_dict(self) -> dict:
        result = asdict(self)
        result["boxes"] = [box.to_dict() for box in self.boxes]
        return result
