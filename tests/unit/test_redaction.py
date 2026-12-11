from io import BytesIO
import struct

from PIL import Image, PngImagePlugin
import pytest

from src.image_io import load_image
from src.models import Box
from src.redaction import redact_png
from tests.unit.test_image_io import encoded


def chunks(data):
    position = 8
    names = []
    while position < len(data):
        size = struct.unpack(">I", data[position:position+4])[0]
        names.append(data[position+4:position+8])
        position += size + 12
    return names


@pytest.mark.parametrize("boxes", [[], [Box(0, 0, 1, 1)], [Box(19, 9, 20, 10)],
                                   [Box(2, 2, 9, 6), Box(5, 3, 15, 9)]])
def test_exact_half_open_pixels_and_clean_chunks(boxes):
    image = Image.new("RGB", (20, 10), (150, 210, 240))
    image.info.update(private="fixture-only", icc_profile=b"fixture-only", exif=b"fixture-only")
    output = redact_png(image, boxes)
    with Image.open(BytesIO(output)) as result:
        assert result.mode == "RGB" and result.info == {}
        for y in range(image.height):
            for x in range(image.width):
                covered = any(b.x1 <= x < b.x2 and b.y1 <= y < b.y2 for b in boxes)
                assert result.getpixel((x, y)) == ((0, 0, 0) if covered else image.getpixel((x, y)))
    assert set(chunks(output)) <= {b"IHDR", b"IDAT", b"IEND"}
    assert image.getpixel((0, 0)) == (150, 210, 240)


def test_source_metadata_never_transferred():
    info = PngImagePlugin.PngInfo()
    info.add_text("original", "fixture-only-secret")
    source = load_image(encoded(Image.new("RGBA", (20, 10), (20, 30, 40, 150)), pnginfo=info))
    output = redact_png(source, [Box(1, 1, 5, 5)])
    assert b"fixture-only-secret" not in output
    assert Image.open(BytesIO(output)).info == {}


@pytest.mark.parametrize("coords", [(0, 0, 0, 1), (-1, 0, 1, 1), (0, 0, 1.5, 1), (0, 0, float('nan'), 1), (0, 0, float('inf'), 1), (False, 0, 1, 1)])
def test_invalid_geometry(coords):
    with pytest.raises(ValueError):
        Box(*coords)


def test_out_of_bounds():
    with pytest.raises(ValueError):
        redact_png(Image.new("RGB", (20, 10)), [Box(0, 0, 21, 5)])
