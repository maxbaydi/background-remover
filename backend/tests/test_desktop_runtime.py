import os
from pathlib import Path

from app.desktop_runtime import (
    PRELOAD_MODEL_ENV_VAR,
    configure_desktop_environment,
    find_available_port,
    wait_for_server,
)
from app.runtime_paths import APP_DIR_NAME, MODEL_CACHE_ENV_VAR


def test_wait_for_server_returns_true_after_retry() -> None:
    calls = {"count": 0}

    def opener(_url: str) -> bool:
        calls["count"] += 1
        return calls["count"] >= 3

    assert wait_for_server(
        "http://127.0.0.1:9999/health",
        timeout_sec=1.0,
        poll_interval_sec=0.01,
        opener=opener,
    )


def test_wait_for_server_returns_false_on_timeout() -> None:
    assert not wait_for_server(
        "http://127.0.0.1:9999/health",
        timeout_sec=0.05,
        poll_interval_sec=0.01,
        opener=lambda _url: False,
    )


def test_find_available_port_returns_positive_port() -> None:
    assert find_available_port() > 0


def test_configure_desktop_environment_sets_persistent_cache(
    monkeypatch,
    tmp_path: Path,
) -> None:
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    monkeypatch.delenv(MODEL_CACHE_ENV_VAR, raising=False)
    monkeypatch.setenv(PRELOAD_MODEL_ENV_VAR, "true")

    user_data_dir = configure_desktop_environment()

    expected_model_dir = tmp_path / APP_DIR_NAME / "models"
    assert user_data_dir == (tmp_path / APP_DIR_NAME).resolve()
    assert os.environ[MODEL_CACHE_ENV_VAR] == str(expected_model_dir.resolve())
    assert os.environ[PRELOAD_MODEL_ENV_VAR] == "false"
