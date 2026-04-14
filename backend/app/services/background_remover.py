import logging
import time
from typing import Callable

from PIL import Image

from app.services.image_processor import ImageProcessor
from app.services.model_manager import ModelManager

logger = logging.getLogger(__name__)

StatusCallback = Callable[[str, str], None]


def remove(*args, **kwargs) -> Image.Image:
    from rembg import remove as rembg_remove

    return rembg_remove(*args, **kwargs)


class BackgroundRemoverService:
    def __init__(self, model_manager: ModelManager) -> None:
        self._model_manager = model_manager
        self._processor = ImageProcessor()

    def process(
        self,
        image_data: bytes,
        model_id: str,
        output_format: str = "png",
        status_callback: StatusCallback | None = None,
    ) -> bytes:
        start = time.monotonic()

        if status_callback:
            status_callback("preparing_image", "Подготавливаем изображение…")

        input_image = self._processor.load_from_bytes(image_data)
        input_image = self._processor.ensure_rgb(input_image)

        session = self._model_manager.get_session(
            model_id, status_callback=status_callback
        )

        if status_callback:
            status_callback("removing_background", "Удаляем фон…")

        result_image: Image.Image = remove(
            input_image,
            session=session,
            post_process_mask=True,
        )

        if status_callback:
            status_callback("encoding_result", "Кодируем результат…")

        output_bytes = self._processor.to_bytes(result_image, output_format)

        elapsed = time.monotonic() - start
        logger.info(
            "Обработка завершена: модель=%s, размер=%dx%d, время=%.2fс",
            model_id,
            input_image.size[0],
            input_image.size[1],
            elapsed,
        )

        if status_callback:
            status_callback("done", "Готово")

        return output_bytes
