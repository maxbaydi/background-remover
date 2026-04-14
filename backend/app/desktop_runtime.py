from __future__ import annotations

import os
import socket
import time
import urllib.request
from pathlib import Path

from app.runtime_paths import MODEL_CACHE_ENV_VAR, ensure_runtime_dirs, resolve_user_data_dir

DEFAULT_HOST = "127.0.0.1"
PRELOAD_MODEL_ENV_VAR = "PRELOAD_MODEL_ON_STARTUP"


def find_available_port(host: str = DEFAULT_HOST) -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind((host, 0))
        return int(sock.getsockname()[1])


def is_server_ready(url: str) -> bool:
    with urllib.request.urlopen(url, timeout=2) as response:
        return response.status == 200


def wait_for_server(
    url: str,
    timeout_sec: float,
    poll_interval_sec: float = 0.25,
    opener=is_server_ready,
) -> bool:
    deadline = time.monotonic() + timeout_sec
    while time.monotonic() < deadline:
        try:
            if opener(url):
                return True
        except Exception:
            pass
        time.sleep(poll_interval_sec)
    return False


def configure_desktop_environment() -> Path:
    os.environ.setdefault("PYTHONUTF8", "1")
    model_cache_dir = ensure_runtime_dirs()
    user_data_dir = resolve_user_data_dir()
    user_data_dir.mkdir(parents=True, exist_ok=True)
    os.environ.setdefault(MODEL_CACHE_ENV_VAR, str(model_cache_dir))
    os.environ[PRELOAD_MODEL_ENV_VAR] = "false"
    return user_data_dir
