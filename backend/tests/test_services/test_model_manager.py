from unittest.mock import MagicMock, patch

import pytest

from app.services.model_manager import ModelManager


def test_get_available_models() -> None:
    manager = ModelManager()
    models = manager.get_available_models()
    assert "birefnet-general" in models
    assert isinstance(models["birefnet-general"], str)


def test_get_default_model() -> None:
    manager = ModelManager(default_model="birefnet-general")
    assert manager.default_model == "birefnet-general"


def test_create_session_caches() -> None:
    manager = ModelManager()
    with patch("app.services.model_manager.new_session") as mock_new:
        mock_session = MagicMock()
        mock_new.return_value = mock_session
        s1 = manager.get_session("u2net")
        s2 = manager.get_session("u2net")
        assert s1 is s2
        mock_new.assert_called_once()


def test_invalid_model_raises() -> None:
    manager = ModelManager()
    with pytest.raises(ValueError, match="модель"):
        manager.get_session("nonexistent")


def test_preload_default_invokes_get_session() -> None:
    manager = ModelManager(default_model="u2net")
    with patch.object(manager, "get_session") as mock_get:
        manager.preload_default()
        mock_get.assert_called_once_with("u2net")
