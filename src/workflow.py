"""Session-scoped revision and approval boundary, independent of Streamlit."""
from dataclasses import dataclass, field
import math
from uuid import uuid4

from PIL import Image

from src.models import Box, Detection, KINDS, VALIDATIONS
from src.redaction import redact_png


def parse_detections(payload: object, width: int, height: int) -> list[Detection]:
    if not isinstance(payload, list) or len(payload) > 500:
        raise ValueError("Alan listesi geçersiz veya çok uzun.")
    detections, identifiers = [], set()
    total = 0
    for item in payload:
        if not isinstance(item, dict):
            raise ValueError("Alan kaydı geçersiz.")
        identifier = item.get("id")
        if not isinstance(identifier, str) or not 1 <= len(identifier) <= 80 or identifier in identifiers:
            raise ValueError("Alan kimliği geçersiz veya yinelenmiş.")
        identifiers.add(identifier)
        kind, source, validation = item.get("kind"), item.get("source"), item.get("validation")
        if (not all(isinstance(v, str) for v in (kind, source, validation))
                or kind not in KINDS or source not in {"auto", "manual"} or validation not in VALIDATIONS):
            raise ValueError("Alan türü veya durumu geçersiz.")
        selected = item.get("selected")
        if type(selected) is not bool:
            raise ValueError("Alan seçimi geçersiz.")
        raw_boxes = item.get("boxes")
        if not isinstance(raw_boxes, list) or not 1 <= len(raw_boxes) <= 32:
            raise ValueError("Alan kutusu geçersiz.")
        boxes = []
        for raw in raw_boxes:
            if not isinstance(raw, dict) or set(raw) != {"x1", "y1", "x2", "y2"}:
                raise ValueError("Kutu koordinatları geçersiz.")
            # Protobuf Struct may decode JSON numbers as integral floats.
            if any(type(v) not in (int, float) or not math.isfinite(v) or int(v) != v for v in raw.values()):
                raise ValueError("Kutu koordinatları sonlu tam sayılar olmalı.")
            boxes.append(Box(**{k: int(v) for k, v in raw.items()}).validate(width, height))
        total += len(boxes)
        if total > 1000:
            raise ValueError("Çok fazla kutu var.")
        detections.append(Detection(identifier, kind, tuple(boxes), source, validation, selected))
    return detections


@dataclass
class DocumentSession:
    image: Image.Image
    document_id: str = field(default_factory=lambda: uuid4().hex)
    revision: int = 0
    detections: list[Detection] = field(default_factory=list)
    approved_revision: int | None = None
    output: bytes | None = None
    analyzed: bool = False
    ocr_error: str | None = None
    last_event_id: str | None = None
    analysis_count: int = 0
    analysis_revision: int | None = None

    def mark_analyzed(self, ocr_error: str | None = None):
        """Freeze the candidate count of this analysis; later edits keep it."""
        self.analyzed = True
        self.ocr_error = ocr_error
        self.analysis_count = len(self.detections)
        self.analysis_revision = self.revision

    @property
    def edited_since_analysis(self) -> bool:
        return self.analyzed and self.revision != self.analysis_revision

    def invalidate(self):
        self.approved_revision = None
        self.output = None

    def replace(self, detections: list[Detection]):
        checked = parse_detections([d.to_dict() for d in detections], *self.image.size)
        self.detections = checked
        self.revision += 1
        self.invalidate()

    def apply_event(self, event: object) -> bool:
        if not isinstance(event, dict):
            raise ValueError("Düzenleyici olayı geçersiz.")
        if (event.get("document_id") != self.document_id or type(event.get("revision")) not in (int, float)
                or event["revision"] != self.revision):
            return False
        event_id = event.get("event_id")
        if not isinstance(event_id, str) or not 1 <= len(event_id) <= 80:
            raise ValueError("Olay kimliği geçersiz.")
        if event_id == self.last_event_id:
            return False
        detections = parse_detections(event.get("detections"), *self.image.size)
        self.last_event_id = event_id
        if detections == self.detections:
            return False
        self.replace(detections)
        return True

    def approve_and_export(self, *, reviewed: bool) -> bytes:
        if reviewed is not True:
            raise ValueError("Önce tüm belgeyi gözden geçirip onaylayın.")
        checked = parse_detections([d.to_dict() for d in self.detections], *self.image.size)
        boxes = [box for detection in checked if detection.selected for box in detection.boxes]
        if not boxes:
            raise ValueError("Sansürlenecek en az bir alan seçin.")
        self.output = redact_png(self.image, boxes)
        self.approved_revision = self.revision
        return self.output

    @property
    def downloadable(self) -> bool:
        return self.output is not None and self.approved_revision == self.revision
