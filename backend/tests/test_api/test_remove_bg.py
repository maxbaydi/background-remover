import io
from unittest.mock import MagicMock, patch

import pytest
from httpx import ASGITransport, AsyncClient
from PIL import Image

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
