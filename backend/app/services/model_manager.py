import gc
import logging
from threading import Lock
from typing import Any, Callable

from app.utils.constants import AVAILABLE_MODELS, DEFAULT_MODEL_ID

logger = logging.getLogger(__name__)

StatusCallback = Callable[[str, str], None]


def new_session(model_id: str) -> Any:
    from rembg import new_session as rembg_new_session

    return rembg_new_session(model_id)


def _is_model_cached(model_id: str) -> bool:
    from app.runtime_paths import resolve_model_cache_dir

    cache_dir = resolve_model_cache_dir()
    if not cache_dir.is_dir():
        return False
    return any(
        f.name.startswith(model_id) and f.suffix == ".onnx"
        for f in cache_dir.iterdir()
        if f.is_file()
    )


class ModelManager:
    def __init__(self, default_model: str = DEFAULT_MODEL_ID) -> None:
        self._current_session: Any | None = None
        self._current_model_id: str | None = None
        self._lock = Lock()
        self.default_model = default_model

    def get_session(
        self,
        model_id: str,
        status_callback: StatusCallback | None = None,
    ) -> Any:
        if model_id not in AVAILABLE_MODELS:
            raise ValueError(
                f"Неизвестная модель: {model_id}. "
                f"Доступные: {', '.join(AVAILABLE_MODELS.keys())}"
            )

        with self._lock:
            if self._current_model_id == model_id:
                return self._current_session

            model_name = AVAILABLE_MODELS[model_id]

            if self._current_session is not None:
                prev_name = AVAILABLE_MODELS.get(
                    self._current_model_id or "", self._current_model_id or ""
                )
                if status_callback:
                    status_callback(
                        "unloading_model", f"Выгружаем модель {prev_name}…"
                    )
                logger.info("Выгрузка модели: %s", self._current_model_id)
                self._current_session = None
                self._current_model_id = None
                gc.collect()

            cached = _is_model_cached(model_id)
            if cached:
                if status_callback:
                    status_callback(
                        "loading_model", f"Загружаем модель {model_name}…"
                    )
            else:
                if status_callback:
                    status_callback(
                        "downloading_model", f"Скачиваем модель {model_name}…"
                    )

            logger.info("Загрузка модели: %s", model_id)
            self._current_session = new_session(model_id)
            self._current_model_id = model_id
            logger.info("Модель загружена: %s", model_id)
            return self._current_session

    def get_available_models(self) -> dict[str, str]:
        return AVAILABLE_MODELS.copy()

    def preload_default(self) -> None:
        self.get_session(self.default_model)
