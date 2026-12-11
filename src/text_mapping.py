"""Line-local text views retain one token index per character."""
from collections import defaultdict
from dataclasses import dataclass

from src.models import OcrToken


@dataclass(frozen=True)
class MappedText:
    text: str
    token_ids: tuple[int, ...]

    def indices(self, start: int, end: int) -> list[int]:
        return sorted(set(self.token_ids[start:end]) - {-1})


def line_views(tokens: list[OcrToken]) -> list[tuple[MappedText, MappedText]]:
    groups = defaultdict(list)
    for index, token in enumerate(tokens):
        groups[(token.block_id, token.paragraph_id, token.line_id)].append((index, token))
    result = []
    for key in sorted(groups):
        ordered = sorted(groups[key], key=lambda item: (item[1].word_index, item[1].box.x1))
        chars, ids = [], []
        for index, token in ordered:
            if chars:
                chars.append(" ")
                ids.append(-1)
            chars.extend(token.text)
            ids.extend([index] * len(token.text))
        regular = MappedText("".join(chars), tuple(ids))
        compact_chars, compact_ids = [], []
        for char, index in zip(chars, ids):
            if not char.isspace():
                compact_chars.append(char)
                compact_ids.append(index)
        result.append((regular, MappedText("".join(compact_chars), tuple(compact_ids))))
    return result
