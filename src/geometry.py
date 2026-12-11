"""Geometry helpers shared by mapping, redaction, and evaluation."""
from src.models import Box


def union_box(boxes: list[Box], width: int, height: int, padding: int = 3) -> Box:
    if not boxes:
        raise ValueError("Birleştirilecek kutu yok.")
    return Box(max(0, min(b.x1 for b in boxes) - padding),
               max(0, min(b.y1 for b in boxes) - padding),
               min(width, max(b.x2 for b in boxes) + padding),
               min(height, max(b.y2 for b in boxes) + padding)).validate(width, height)


def intersection_area(a: Box, b: Box) -> int:
    return max(0, min(a.x2, b.x2) - max(a.x1, b.x1)) * max(0, min(a.y2, b.y2) - max(a.y1, b.y1))


def union_area(boxes: list[Box]) -> int:
    """Exact rectangle union via vertical strips; no raster-sized allocations."""
    xs = sorted({v for b in boxes for v in (b.x1, b.x2)})
    area = 0
    for left, right in zip(xs, xs[1:]):
        intervals = sorted((b.y1, b.y2) for b in boxes if b.x1 < right and b.x2 > left)
        end = -1
        covered = 0
        for low, high in intervals:
            covered += max(0, high - max(low, end))
            end = max(end, high)
        area += (right - left) * covered
    return area


def overlap_area(a: list[Box], b: list[Box]) -> int:
    intersections = []
    for first in a:
        for second in b:
            x1, y1 = max(first.x1, second.x1), max(first.y1, second.y1)
            x2, y2 = min(first.x2, second.x2), min(first.y2, second.y2)
            if x1 < x2 and y1 < y2:
                intersections.append(Box(x1, y1, x2, y2))
    return union_area(intersections)
