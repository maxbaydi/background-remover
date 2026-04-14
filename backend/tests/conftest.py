import pytest

from app.config import get_settings


@pytest.fixture(autouse=True)
def disable_model_preload(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("PRELOAD_MODEL_ON_STARTUP", "false")
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()


@pytest.fixture(autouse=True)
def reset_remove_bg_singleton() -> None:
    yield
    import app.api.remove_bg as remove_bg_module

    remove_bg_module._service = None
