import pytest

from app.config import Settings


def test_default_settings() -> None:
    settings = Settings()
    assert settings.backend_host == "127.0.0.1"
    assert settings.backend_port == 8000
    assert settings.max_file_size_mb == 20
    assert settings.default_model == "birefnet-general"


def test_max_file_size_bytes() -> None:
    settings = Settings()
    assert settings.max_file_size_bytes == 20 * 1024 * 1024


def test_custom_settings(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("MAX_FILE_SIZE_MB", "50")
    monkeypatch.setenv("DEFAULT_MODEL", "u2net")
    settings = Settings()
    assert settings.max_file_size_mb == 50
    assert settings.default_model == "u2net"
