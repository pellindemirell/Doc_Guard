"""Fail-closed runtime settings. No user data is cached globally."""
import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Limits:
    max_bytes: int = 10 * 1024 * 1024
    max_pixels: int = 12_000_000
    max_edge: int = 6000


def get_mode() -> str:
    return "local" if os.environ.get("DOCGUARD_MODE") == "local" else "demo"


OCR_TIMEOUT = 30
