import io
from unittest.mock import MagicMock, patch

import pytest
from PIL import Image

from app.services.background_remover import BackgroundRemoverService


def create_test_image(width: int = 100, height: int = 100) -> bytes:
    img = Image.new("RGB", (width, height), color="blue")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def test_remove_background_returns_rgba() -> None:
    service = BackgroundRemoverService.__new__(BackgroundRemoverService)
    input_img = Image.new("RGB", (100, 100), "red")
    result_img = Image.new("RGBA", (100, 100), (0, 0, 0, 0))

    with patch("app.services.background_remover.remove", return_value=result_img):
        mock_manager = MagicMock()
        mock_manager.get_session.return_value = MagicMock()
        service._model_manager = mock_manager
        service._processor = MagicMock()
        service._processor.load_from_bytes.return_value = input_img
        service._processor.to_bytes.return_value = b"png_bytes"

        result = service.process(create_test_image(), "birefnet-general", "png")
        assert result == b"png_bytes"


def test_service_init_stores_manager() -> None:
    mock_manager = MagicMock()
    service = BackgroundRemoverService(mock_manager)
    assert service._model_manager is mock_manager


def test_process_with_invalid_data_raises() -> None:
    service = BackgroundRemoverService.__new__(BackgroundRemoverService)
    service._processor = MagicMock()
    service._processor.load_from_bytes.side_effect = ValueError("bad image")
    service._model_manager = MagicMock()

    with pytest.raises(ValueError, match="bad image"):
        service.process(b"invalid", "birefnet-general", "png")
