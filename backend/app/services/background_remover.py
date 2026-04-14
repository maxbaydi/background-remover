import logging
import time

from PIL import Image
from rembg import remove

from app.services.image_processor import ImageProcessor
from app.services.model_manager import ModelManager

logger = logging.getLogger(__name__)


class BackgroundRemoverService:
    def __init__(self, model_manager: ModelManager) -> None:
        self._model_manager = model_manager
        self._processor = ImageProcessor()

    def process(
        self,
        image_data: bytes,
        model_id: str,
        output_format: str = "png",
    ) -> bytes:
        start = time.monotonic()

        input_image = self._processor.load_from_bytes(image_data)
        input_image = self._processor.ensure_rgb(input_image)

        session = self._model_manager.get_session(model_id)

        result_image: Image.Image = remove(
            input_image,
            session=session,
            post_process_mask=True,
        )

        output_bytes = self._processor.to_bytes(result_image, output_format)

        elapsed = time.monotonic() - start
        logger.info(
            "Обработка завершена: модель=%s, размер=%dx%d, время=%.2fс",
            model_id,
            input_image.size[0],
            input_image.size[1],
            elapsed,
        )

        return output_bytes
