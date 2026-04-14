import io

from PIL import Image

from app.utils.constants import (
    AVAILABLE_MODELS,
    MAX_IMAGE_DIMENSION,
    MIN_IMAGE_DIMENSION,
    SUPPORTED_EXTENSIONS,
    SUPPORTED_IMAGE_FORMATS,
)


class ValidationError(Exception):
    def __init__(self, message: str, code: str = "validation_error") -> None:
        self.message = message
        self.code = code
        super().__init__(self.message)


def validate_image_file(
    data: bytes, filename: str, content_type: str, max_size: int
) -> bool:
    ext = "." + filename.rsplit(".", 1)[-1].lower() if "." in filename else ""

    if content_type not in SUPPORTED_IMAGE_FORMATS and ext not in SUPPORTED_EXTENSIONS:
        raise ValidationError(
            f"Неподдерживаемый формат файла. Допустимые: {', '.join(sorted(SUPPORTED_EXTENSIONS))}",
            code="unsupported_format",
        )

    if len(data) == 0:
        raise ValidationError("Файл не содержит данных", code="empty_file")

    if len(data) > max_size:
        raise ValidationError(
            f"Файл слишком большой. Максимальный размер: {max_size // (1024 * 1024)} МБ",
            code="file_too_large",
        )

    try:
        img = Image.open(io.BytesIO(data))
        img.load()
        width, height = img.size
    except Exception:
        raise ValidationError("Не удалось прочитать изображение", code="invalid_image")

    if width > MAX_IMAGE_DIMENSION or height > MAX_IMAGE_DIMENSION:
        raise ValidationError(
            f"Изображение слишком большое. Максимальный размер: {MAX_IMAGE_DIMENSION}x{MAX_IMAGE_DIMENSION}px",
            code="dimensions_too_large",
        )

    if width < MIN_IMAGE_DIMENSION or height < MIN_IMAGE_DIMENSION:
        raise ValidationError(
            f"Изображение слишком маленькое. Минимальный размер: {MIN_IMAGE_DIMENSION}x{MIN_IMAGE_DIMENSION}px",
            code="dimensions_too_small",
        )

    return True


def validate_model_id(model_id: str) -> bool:
    if model_id not in AVAILABLE_MODELS:
        raise ValidationError(
            f"Неизвестная модель: {model_id}. Доступные: {', '.join(AVAILABLE_MODELS.keys())}",
            code="unknown_model",
        )
    return True
