import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.remove_bg import get_bg_service
from app.api.router import api_router
from app.config import get_settings
from app.utils.validators import ValidationError

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    if settings.preload_model_on_startup:
        logger.info("Предзагрузка модели: %s", settings.default_model)
        get_bg_service()._model_manager.preload_default()
        logger.info("Модель готова")
    else:
        logger.info("Предзагрузка модели отключена")
    yield
    logger.info("Остановка приложения")


def create_app() -> FastAPI:
    settings = get_settings()

    app = FastAPI(
        title="Background Remover API",
        version="1.0.0",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.allowed_origins_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.exception_handler(ValidationError)
    async def validation_error_handler(
        request: Request,
        exc: ValidationError,
    ) -> JSONResponse:
        return JSONResponse(
            status_code=400,
            content={"error": exc.message, "code": exc.code},
        )

    app.include_router(api_router)

    return app


app = create_app()
