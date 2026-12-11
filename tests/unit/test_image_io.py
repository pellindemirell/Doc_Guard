from io import BytesIO

from PIL import Image, PngImagePlugin
import pytest

from src.config import Limits, get_mode
from src.image_io import ImageInputError, document_input, load_image


def encoded(image, fmt="PNG", **kwargs):
    buffer = BytesIO()
    image.save(buffer, format=fmt, **kwargs)
    return buffer.getvalue()


@pytest.mark.parametrize("fmt", ["PNG", "JPEG"])
def test_valid_formats(fmt):
    result = load_image(encoded(Image.new("RGB", (30, 20), "red"), fmt))
    assert result.size == (30, 20) and result.mode == "RGB" and result.info == {}


@pytest.mark.parametrize("data", [b"", b"hello", b"\x89PNG\r\n\x1a\n", b"<svg/>"])
def test_corrupt_input(data):
    with pytest.raises(ImageInputError):
        load_image(data)


def test_actual_format_and_limits():
    image = Image.new("RGB", (40, 30))
    with pytest.raises(ImageInputError):
        load_image(encoded(image, "GIF"))
    for limits in [Limits(max_bytes=10), Limits(max_pixels=100), Limits(max_edge=20)]:
        with pytest.raises(ImageInputError):
            load_image(encoded(image), limits)


def test_alpha_and_metadata_are_removed():
    image = Image.new("RGBA", (20, 10), (255, 0, 0, 0))
    info = PngImagePlugin.PngInfo()
    info.add_text("private", "fixture-only")
    result = load_image(encoded(image, pnginfo=info))
    assert result.getpixel((0, 0)) == (255, 255, 255)
    assert result.info == {}


def test_exif_orientation():
    image = Image.new("RGB", (30, 20), "white")
    exif = Image.Exif()
    exif[274] = 6
    result = load_image(encoded(image, "JPEG", exif=exif))
    assert result.size == (20, 30) and not result.getexif()


def test_animation_rejected():
    image = Image.new("RGB", (20, 20), "red")
    data = encoded(image, save_all=True, append_images=[Image.new("RGB", (20, 20), "blue")], duration=100)
    with pytest.raises(ImageInputError):
        load_image(data)


def test_bomb_warning_is_error(monkeypatch):
    data = encoded(Image.new("RGB", (10, 10)))
    monkeypatch.setattr(Image, "MAX_IMAGE_PIXELS", 70)
    with pytest.raises(ImageInputError):
        load_image(data)


@pytest.mark.parametrize("mode", ["demo", "", "LOCAL", "unknown"])
def test_backend_rejects_demo_upload(mode):
    with pytest.raises(ImageInputError, match="yükleme kapalı"):
        document_input(mode, upload=b"anything")


@pytest.mark.parametrize("value", [None, "", "LOCAL", "unknown", "demo", "local"])
def test_fail_closed_mode(monkeypatch, value):
    if value is None:
        monkeypatch.delenv("DOCGUARD_MODE", raising=False)
    else:
        monkeypatch.setenv("DOCGUARD_MODE", value)
    assert get_mode() == ("local" if value == "local" else "demo")
