"""Strict image ingress; public input can only resolve allowlisted samples."""
from io import BytesIO
import json
from pathlib import Path
import warnings

from PIL import Image, ImageOps, UnidentifiedImageError

from src.config import Limits

SAMPLE_ROOT = Path(__file__).resolve().parents[1] / "data/sample"


class ImageInputError(ValueError):
    pass


def load_image(data: bytes, limits: Limits = Limits()) -> Image.Image:
    if not isinstance(data, bytes) or not data:
        raise ImageInputError("Görüntü boş veya geçersiz.")
    if len(data) > limits.max_bytes:
        raise ImageInputError("Dosya 10 MiB sınırını aşıyor.")
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            with Image.open(BytesIO(data)) as probe:
                if probe.format not in {"PNG", "JPEG"}:
                    raise ImageInputError("Yalnız gerçek PNG ve JPEG görüntüleri kabul edilir.")
                width, height = probe.size
                if width * height > limits.max_pixels or max(width, height) > limits.max_edge:
                    raise ImageInputError("Görüntü en fazla 12 milyon piksel ve 6000 px kenar olabilir.")
                if getattr(probe, "n_frames", 1) != 1 or getattr(probe, "is_animated", False):
                    raise ImageInputError("Animasyonlu veya çok kareli görüntü desteklenmiyor.")
                probe.verify()
            with Image.open(BytesIO(data)) as source:
                source.load()
                normalized = ImageOps.exif_transpose(source)
                rgba = normalized.convert("RGBA")
                background = Image.new("RGBA", rgba.size, (255, 255, 255, 255))
                background.alpha_composite(rgba)
                rgb = background.convert("RGB")
                clean = Image.new("RGB", rgb.size)
                clean.paste(rgb)
                return clean
    except ImageInputError:
        raise
    except (UnidentifiedImageError, OSError, ValueError, SyntaxError,
            Image.DecompressionBombWarning, Image.DecompressionBombError):
        raise ImageInputError("Görüntü açılamadı. Sağlam bir PNG/JPEG dosyası seçin.") from None


def sample_manifest() -> list[dict]:
    manifest = json.loads((SAMPLE_ROOT / "manifest.json").read_text(encoding="utf-8"))
    return manifest["samples"]


def public_samples() -> list[dict]:
    return [sample for sample in sample_manifest() if sample.get("public") is True]


def sample_bytes(sample_id: str, *, public_only: bool = True) -> bytes:
    candidates = public_samples() if public_only else sample_manifest()
    sample = next((s for s in candidates if s["sample_id"] == sample_id), None)
    if sample is None:
        raise ImageInputError("Örnek kimliği izin verilen listede değil.")
    root = (SAMPLE_ROOT / "public").resolve() if public_only else SAMPLE_ROOT.resolve()
    path = (SAMPLE_ROOT / sample["image_path"]).resolve()
    if not path.is_relative_to(root) or path.suffix.lower() not in {".png", ".jpg", ".jpeg"}:
        raise ImageInputError("Örnek yolu izin verilen alanın dışında.")
    return path.read_bytes()


def document_input(mode: str, *, sample_id: str | None = None, upload: bytes | None = None) -> Image.Image:
    if mode != "local" and upload is not None:
        raise ImageInputError("Demo modunda belge yükleme kapalıdır.")
    if sample_id is not None:
        return load_image(sample_bytes(sample_id))
    if mode == "local" and upload is not None:
        return load_image(upload)
    raise ImageInputError("Önce izin verilen bir örnek veya yerel görüntü seçin.")
