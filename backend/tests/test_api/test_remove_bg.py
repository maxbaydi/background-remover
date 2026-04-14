import asyncio
import io
import time
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from httpx import ASGITransport, AsyncClient
from PIL import Image
from starlette.requests import Request

from app.main import create_app


def create_test_png(width: int = 100, height: int = 100) -> bytes:
    img = Image.new("RGB", (width, height), "green")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


@pytest.fixture
def app():
    return create_app()


@pytest.fixture
async def client(app):
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        yield c


@pytest.mark.asyncio
async def test_remove_bg_success(client):
    result_img = Image.new("RGBA", (100, 100), (0, 0, 0, 0))
    result_buf = io.BytesIO()
    result_img.save(result_buf, format="PNG")

    with patch("app.api.remove_bg.get_bg_service") as mock_get:
        mock_service = MagicMock()
        mock_service.process.return_value = result_buf.getvalue()
        mock_get.return_value = mock_service

        png_data = create_test_png()
        response = await client.post(
            "/api/remove-background",
            files={"file": ("test.png", png_data, "image/png")},
            data={"model": "birefnet-general", "output_format": "png"},
        )
        assert response.status_code == 200
        assert "image/png" in response.headers.get("content-type", "")


@pytest.mark.asyncio
async def test_remove_bg_no_file(client):
    response = await client.post("/api/remove-background")
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_remove_bg_invalid_format(client):
    response = await client.post(
        "/api/remove-background",
        files={"file": ("test.txt", b"not an image", "text/plain")},
    )
    assert response.status_code == 400


@pytest.mark.asyncio
async def test_get_models(client):
    response = await client.get("/api/models")
    assert response.status_code == 200
    data = response.json()
    assert "models" in data
    assert "default_model" in data
    assert len(data["models"]) > 0


@pytest.mark.asyncio
async def test_remove_bg_invalid_output_format(client):
    png_data = create_test_png()
    response = await client.post(
        "/api/remove-background",
        files={"file": ("test.png", png_data, "image/png")},
        data={"output_format": "jpeg"},
    )
    assert response.status_code == 400


@pytest.mark.asyncio
async def test_remove_bg_empty_file(client):
    response = await client.post(
        "/api/remove-background",
        files={"file": ("empty.png", b"", "image/png")},
    )
    assert response.status_code == 400


@pytest.mark.asyncio
async def test_remove_bg_timeout(client, monkeypatch):
    monkeypatch.setenv("PROCESSING_TIMEOUT_SEC", "1")
    from app.config import get_settings

    get_settings.cache_clear()

    def slow_process(*args, **kwargs):
        time.sleep(3)
        return b"x"

    with patch("app.api.remove_bg.get_bg_service") as mock_get:
        mock_svc = MagicMock()
        mock_svc.process = slow_process
        mock_get.return_value = mock_svc

        png_data = create_test_png()
        response = await client.post(
            "/api/remove-background",
            files={"file": ("test.png", png_data, "image/png")},
        )
        assert response.status_code == 504


@pytest.mark.asyncio
async def test_remove_bg_process_error_returns_500(client):
    with patch("app.api.remove_bg.get_bg_service") as mock_get:
        mock_svc = MagicMock()
        mock_svc.process.side_effect = RuntimeError("ml failed")
        mock_get.return_value = mock_svc

        png_data = create_test_png()
        response = await client.post(
            "/api/remove-background",
            files={"file": ("test.png", png_data, "image/png")},
        )
        assert response.status_code == 500


@pytest.mark.asyncio
async def test_remove_bg_client_disconnected_before_validate(client, monkeypatch):
    monkeypatch.setattr(Request, "is_disconnected", AsyncMock(return_value=True))
    png_data = create_test_png()
    response = await client.post(
        "/api/remove-background",
        files={"file": ("test.png", png_data, "image/png")},
    )
    assert response.status_code == 499


@pytest.mark.asyncio
async def test_remove_bg_client_disconnected_in_lock(client, monkeypatch):
    calls = {"n": 0}

    async def disc(self) -> bool:
        calls["n"] += 1
        return calls["n"] > 1

    monkeypatch.setattr(Request, "is_disconnected", disc)
    png_data = create_test_png()
    response = await client.post(
        "/api/remove-background",
        files={"file": ("test.png", png_data, "image/png")},
    )
    assert response.status_code == 499


@pytest.mark.asyncio
async def test_remove_bg_serializes_concurrent_requests(client):
    order: list[str] = []

    def slow_process(*args, **kwargs):
        order.append("start")
        time.sleep(0.08)
        order.append("end")
        buf = io.BytesIO()
        Image.new("RGBA", (10, 10), (0, 0, 0, 0)).save(buf, format="PNG")
        return buf.getvalue()

    with patch("app.api.remove_bg.get_bg_service") as mock_get:
        mock_svc = MagicMock()
        mock_svc.process = slow_process
        mock_get.return_value = mock_svc

        async def post_one():
            return await client.post(
                "/api/remove-background",
                files={"file": ("t.png", create_test_png(), "image/png")},
            )

        results = await asyncio.gather(post_one(), post_one())
        assert all(r.status_code == 200 for r in results)

    assert order == ["start", "end", "start", "end"]


def test_get_bg_service_lazy_singleton(monkeypatch):
    monkeypatch.setenv("PRELOAD_MODEL_ON_STARTUP", "false")
    from app.config import get_settings

    get_settings.cache_clear()
    import app.api.remove_bg as rb

    rb._service = None
    with patch.object(rb, "ModelManager") as MM:
        with patch.object(rb, "BackgroundRemoverService") as BS:
            a = rb.get_bg_service()
            b = rb.get_bg_service()
            assert a is b
            BS.assert_called_once()
            MM.assert_called_once()
