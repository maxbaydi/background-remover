import asyncio
import logging

from fastapi import APIRouter, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import Response

from app.config import get_settings
from app.schemas.api_models import ModelInfo, ModelsListResponse
from app.services.background_remover import BackgroundRemoverService
from app.services.model_manager import ModelManager
from app.utils.constants import AVAILABLE_MODELS, OUTPUT_FORMATS
from app.utils.validators import ValidationError, validate_image_file, validate_model_id

logger = logging.getLogger(__name__)
router = APIRouter(tags=["background-removal"])

_process_lock = asyncio.Lock()

_service: BackgroundRemoverService | None = None


def get_bg_service() -> BackgroundRemoverService:
    global _service
    if _service is None:
        settings = get_settings()
        manager = ModelManager(default_model=settings.default_model)
        _service = BackgroundRemoverService(manager)
    return _service


CONTENT_TYPES = {"png": "image/png", "webp": "image/webp"}


@router.post("/remove-background")
async def remove_background(
    request: Request,
    file: UploadFile = File(...),
    model: str | None = Form(None),
    output_format: str = Form("png"),
) -> Response:
    settings = get_settings()
    model_id = model or settings.default_model

    if output_format not in OUTPUT_FORMATS:
        raise HTTPException(
            status_code=400,
            detail=f"Формат {output_format} не поддерживается",
        )

    image_data = await file.read()

    if await request.is_disconnected():
        logger.info("Клиент разорвал соединение до обработки")
        raise HTTPException(status_code=499, detail="Клиент разорвал соединение")

    try:
        validate_image_file(
            image_data,
            file.filename or "",
            file.content_type or "",
            settings.max_file_size_bytes,
        )
        validate_model_id(model_id)
    except ValidationError as e:
        raise HTTPException(status_code=400, detail=e.message) from e

    try:
        async with _process_lock:
            if await request.is_disconnected():
                logger.info("Клиент разорвал соединение перед стартом обработки")
                raise HTTPException(
                    status_code=499,
                    detail="Клиент разорвал соединение",
                )
            result_bytes = await asyncio.wait_for(
                asyncio.to_thread(
                    get_bg_service().process,
                    image_data,
                    model_id,
                    output_format,
                ),
                timeout=float(settings.processing_timeout_sec),
            )
    except asyncio.TimeoutError:
        logger.error("Превышен таймаут обработки изображения")
        raise HTTPException(
            status_code=504,
            detail="Превышено время ожидания обработки изображения",
        ) from None
    except HTTPException:
        raise
    except Exception:
        logger.exception("Ошибка при обработке изображения")
        raise HTTPException(
            status_code=500,
            detail="Ошибка при обработке изображения",
        ) from None

    return Response(
        content=result_bytes,
        media_type=CONTENT_TYPES.get(output_format, "image/png"),
        headers={
            "Content-Disposition": f'attachment; filename="result.{output_format}"',
        },
    )


@router.get("/models", response_model=ModelsListResponse)
async def list_models() -> ModelsListResponse:
    settings = get_settings()
    models = [ModelInfo(id=k, name=v) for k, v in AVAILABLE_MODELS.items()]
    return ModelsListResponse(models=models, default_model=settings.default_model)
