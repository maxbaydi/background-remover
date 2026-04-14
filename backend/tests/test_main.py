from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
from starlette.testclient import TestClient

import app.main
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


def test_serves_frontend_index_when_dist_exists(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    dist_dir = tmp_path / "dist"
    dist_dir.mkdir()
    (dist_dir / "index.html").write_text(
        "<html><body>frontend</body></html>",
        encoding="utf-8",
    )

    monkeypatch.setattr(app.main, "resolve_frontend_dist_dir", lambda: dist_dir)

    with TestClient(create_app()) as client:
        response = client.get("/")

    assert response.status_code == 200
    assert "frontend" in response.text


def test_serves_frontend_index_for_spa_route(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    dist_dir = tmp_path / "dist"
    dist_dir.mkdir()
    (dist_dir / "index.html").write_text(
        "<html><body>spa</body></html>",
        encoding="utf-8",
    )

    monkeypatch.setattr(app.main, "resolve_frontend_dist_dir", lambda: dist_dir)

    with TestClient(create_app()) as client:
        response = client.get("/editor/session")

    assert response.status_code == 200
    assert "spa" in response.text


def test_resolve_frontend_dist_dir_uses_repo_root(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    dist_dir = tmp_path / "frontend" / "dist"
    dist_dir.mkdir(parents=True)
    (dist_dir / "index.html").write_text("ok", encoding="utf-8")

    monkeypatch.setattr(app.main, "resolve_repo_root", lambda: tmp_path)

    assert app.main.resolve_frontend_dist_dir() == dist_dir


def test_create_app_reports_startup_progress() -> None:
    events: list[tuple[int, str, str]] = []

    create_app(startup_progress_reporter=lambda value, title, detail: events.append((value, title, detail)))

    assert events
    assert events[0][0] >= 0
    assert events[0][1]
    assert events[0][2]
