import io

import pytest
from PIL import Image

from app.utils.validators import ValidationError, validate_image_file, validate_model_id


def create_test_image(width: int = 100, height: int = 100, fmt: str = "PNG") -> bytes:
    img = Image.new("RGB", (width, height), color="red")
    buf = io.BytesIO()
    img.save(buf, format=fmt)
    return buf.getvalue()


def test_validate_valid_png() -> None:
    data = create_test_image(fmt="PNG")
    result = validate_image_file(data, "test.png", "image/png", max_size=1024 * 1024)
    assert result is True


def test_validate_rejects_oversized_file() -> None:
    data = create_test_image(width=100, height=100)
    with pytest.raises(ValidationError, match="размер"):
        validate_image_file(data, "test.png", "image/png", max_size=10)


def test_validate_rejects_unsupported_format() -> None:
    with pytest.raises(ValidationError, match="формат"):
        validate_image_file(b"fake", "test.svg", "image/svg+xml", max_size=1024 * 1024)


def test_validate_rejects_empty_file() -> None:
    with pytest.raises(ValidationError, match="данных"):
        validate_image_file(b"", "empty.png", "image/png", max_size=1024 * 1024)


def test_validate_rejects_corrupt_png_payload() -> None:
    with pytest.raises(ValidationError, match="прочитать"):
        validate_image_file(
            b"\x89PNG\r\n\x1a\nnot-a-valid-chunk",
            "bad.png",
            "image/png",
            max_size=1024 * 1024,
        )


def test_validate_rejects_dimensions_too_small() -> None:
    data = create_test_image(width=5, height=5)
    with pytest.raises(ValidationError, match="маленькое"):
        validate_image_file(data, "tiny.png", "image/png", max_size=1024 * 1024)


def test_validate_rejects_too_large_dimensions() -> None:
    data = create_test_image(width=5000, height=5000)
    with pytest.raises(ValidationError, match="размер"):
        validate_image_file(data, "test.png", "image/png", max_size=50 * 1024 * 1024)


def test_validate_model_id_valid() -> None:
    assert validate_model_id("birefnet-general") is True


def test_validate_model_id_invalid() -> None:
    with pytest.raises(ValidationError, match="модель"):
        validate_model_id("nonexistent-model")
