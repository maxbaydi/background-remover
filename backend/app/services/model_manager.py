import logging
from threading import Lock

from rembg import new_session
from rembg.sessions.base import BaseSession

from app.utils.constants import AVAILABLE_MODELS, DEFAULT_MODEL_ID

logger = logging.getLogger(__name__)


class ModelManager:
    def __init__(self, default_model: str = DEFAULT_MODEL_ID) -> None:
        self._sessions: dict[str, BaseSession] = {}
        self._lock = Lock()
        self.default_model = default_model

    def get_session(self, model_id: str) -> BaseSession:
        if model_id not in AVAILABLE_MODELS:
            raise ValueError(
                f"Неизвестная модель: {model_id}. "
                f"Доступные: {', '.join(AVAILABLE_MODELS.keys())}"
            )

        with self._lock:
            if model_id not in self._sessions:
                logger.info("Загрузка модели: %s", model_id)
                self._sessions[model_id] = new_session(model_id)
                logger.info("Модель загружена: %s", model_id)
            return self._sessions[model_id]

    def get_available_models(self) -> dict[str, str]:
        return AVAILABLE_MODELS.copy()

    def preload_default(self) -> None:
        self.get_session(self.default_model)
