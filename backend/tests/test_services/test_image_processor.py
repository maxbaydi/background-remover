import io

import pytest
from PIL import Image

from app.services.image_processor import ImageProcessor


def create_test_image(width: int = 200, height: int = 200, mode: str = "RGB") -> bytes:
    img = Image.new(mode, (width, height), color="red")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def test_load_image_from_bytes() -> None:
    data = create_test_image()
    img = ImageProcessor.load_from_bytes(data)
    assert img.size == (200, 200)


def test_load_invalid_bytes_raises() -> None:
    with pytest.raises(ValueError):
        ImageProcessor.load_from_bytes(b"not an image")


def test_convert_to_png() -> None:
    img = Image.new("RGBA", (50, 50), (255, 0, 0, 128))
    result = ImageProcessor.to_bytes(img, "png")
    loaded = Image.open(io.BytesIO(result))
    assert loaded.format == "PNG"


def test_convert_to_webp() -> None:
    img = Image.new("RGBA", (50, 50), (255, 0, 0, 128))
    result = ImageProcessor.to_bytes(img, "webp")
    loaded = Image.open(io.BytesIO(result))
    assert loaded.format == "WEBP"


def test_resize_large_image() -> None:
    img = Image.new("RGB", (5000, 3000))
    resized = ImageProcessor.fit_to_max_dimension(img, max_dim=2048)
    assert max(resized.size) <= 2048
    assert resized.size[0] / resized.size[1] == pytest.approx(5000 / 3000, rel=0.01)


def test_no_resize_small_image() -> None:
    img = Image.new("RGB", (500, 300))
    result = ImageProcessor.fit_to_max_dimension(img, max_dim=2048)
    assert result.size == (500, 300)


def test_ensure_rgb() -> None:
    gray = Image.new("L", (50, 50))
    rgb = ImageProcessor.ensure_rgb(gray)
    assert rgb.mode == "RGB"


def test_ensure_rgb_keeps_rgb() -> None:
    img = Image.new("RGB", (50, 50))
    result = ImageProcessor.ensure_rgb(img)
    assert result.mode == "RGB"


def test_ensure_rgb_keeps_rgba() -> None:
    img = Image.new("RGBA", (50, 50))
    result = ImageProcessor.ensure_rgb(img)
    assert result is img
    assert result.mode == "RGBA"
