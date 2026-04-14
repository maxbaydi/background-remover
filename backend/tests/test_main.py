from unittest.mock import MagicMock, patch

import pytest
from starlette.testclient import TestClient

from app.main import create_app
from app.utils.validators import ValidationError


def test_validation_error_global_handler() -> None:
    app = create_app()

    @app.get("/__validation_probe__")
    async def probe() -> None:
        raise ValidationError("probe-msg", "probe_code")

    with TestClient(app) as client:
        response = client.get("/__validation_probe__")
    assert response.status_code == 400
    body = response.json()
    assert body["error"] == "probe-msg"
    assert body["code"] == "probe_code"


def test_lifespan_preloads_when_enabled(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("PRELOAD_MODEL_ON_STARTUP", "true")
    from app.config import get_settings

    get_settings.cache_clear()
    import app.api.remove_bg as rb

    rb._service = None

    mock_pre = MagicMock()
    with patch("app.main.get_bg_service") as gbs:
        svc = MagicMock()
        svc._model_manager.preload_default = mock_pre
        gbs.return_value = svc

        with TestClient(create_app()) as client:
            assert client.get("/api/health").status_code == 200

    mock_pre.assert_called_once()
