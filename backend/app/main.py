import logging
from contextlib import asynccontextmanager
from typing import Callable
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from app.api.remove_bg import get_bg_service
from app.api.router import api_router
from app.config import get_settings
from app.runtime_paths import resolve_resource_root
from app.utils.validators import ValidationError

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

FRONTEND_DIR_NAME = "frontend"
FRONTEND_DIST_DIR_NAME = "dist"
FRONTEND_INDEX_FILENAME = "index.html"
FRONTEND_ASSETS_DIR_NAME = "assets"
type StartupProgressReporter = Callable[[int, str, str], None]


def emit_startup_progress(
    startup_progress_reporter: StartupProgressReporter | None,
    value: int,
    title: str,
    detail: str,
) -> None:
    if startup_progress_reporter is None:
        return

    startup_progress_reporter(value, title, detail)


def resolve_repo_root() -> Path:
    return resolve_resource_root()


def resolve_frontend_dist_dir() -> Path | None:
    repo_root = resolve_repo_root()
    dist_dir = repo_root / FRONTEND_DIR_NAME / FRONTEND_DIST_DIR_NAME
    index_file = dist_dir / FRONTEND_INDEX_FILENAME
    if not index_file.is_file():
        return None
    return dist_dir


def configure_frontend(app: FastAPI) -> None:
    dist_dir = resolve_frontend_dist_dir()
    if dist_dir is None:
        logger.info("Собранный frontend не найден, backend работает в API-режиме")
        return

    assets_dir = dist_dir / FRONTEND_ASSETS_DIR_NAME
    if assets_dir.is_dir():
        app.mount(
            "/assets",
            StaticFiles(directory=assets_dir),
            name="frontend-assets",
        )

    index_file = dist_dir / FRONTEND_INDEX_FILENAME

    @app.middleware("http")
    async def frontend_fallback(request: Request, call_next):
        response = await call_next(request)
        if response.status_code != 404 or request.method not in {"GET", "HEAD"}:
            return response

        full_path = request.url.path.lstrip("/")
        if full_path in {"api", "openapi.json"} or full_path.startswith(
            ("api/", "docs", "redoc")
        ):
            return response

        requested_path = (dist_dir / full_path).resolve()
        if requested_path.is_file() and requested_path.is_relative_to(dist_dir):
            return FileResponse(requested_path)

        if Path(full_path).suffix:
            return response

        return FileResponse(index_file)


@asynccontextmanager
async def lifespan(app: FastAPI):
    startup_progress_reporter = getattr(app.state, "startup_progress_reporter", None)
    settings = get_settings()
    emit_startup_progress(
        startup_progress_reporter,
        72,
        "Запускаем сервисы",
        "Проверяем настройки и состояние локального backend.",
    )
    if settings.preload_model_on_startup:
        logger.info("Предзагрузка модели: %s", settings.default_model)
        emit_startup_progress(
            startup_progress_reporter,
            82,
            "Загружаем модель",
            f"Предзагружаем {settings.default_model} для первого запроса.",
        )
        get_bg_service()._model_manager.preload_default()
        logger.info("Модель готова")
        emit_startup_progress(
            startup_progress_reporter,
            92,
            "Модель готова",
            "Backend подготовил модель и почти готов к работе.",
        )
    else:
        logger.info("Предзагрузка модели отключена")
        emit_startup_progress(
            startup_progress_reporter,
            88,
            "Предзагрузка отключена",
            "Модель будет скачана и загружена только при первом использовании.",
        )
    yield
    logger.info("Остановка приложения")


def create_app(
    startup_progress_reporter: StartupProgressReporter | None = None,
) -> FastAPI:
    settings = get_settings()
    emit_startup_progress(
        startup_progress_reporter,
        48,
        "Собираем приложение",
        "Настраиваем API, middleware и desktop-окружение.",
    )

    app = FastAPI(
        title="Background Remover API",
        version="1.0.0",
        lifespan=lifespan,
    )
    app.state.startup_progress_reporter = startup_progress_reporter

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
    configure_frontend(app)
    emit_startup_progress(
        startup_progress_reporter,
        62,
        "API почти готов",
        "Маршруты и frontend bundle подключены, запускаем lifecycle.",
    )

    return app


app = create_app()
