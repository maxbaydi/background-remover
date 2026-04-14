from __future__ import annotations

import os
import sys
from pathlib import Path

APP_DIR_NAME = "Background Remover"
MODEL_CACHE_ENV_VAR = "U2NET_HOME"
RESOURCE_ROOT_ENV_VAR = "BACKGROUND_REMOVER_RESOURCES_DIR"


def resolve_resource_root() -> Path:
    override = os.getenv(RESOURCE_ROOT_ENV_VAR)
    if override:
        return Path(override).resolve()

    if getattr(sys, "frozen", False):
        meipass = getattr(sys, "_MEIPASS", None)
        if meipass:
            return Path(meipass).resolve()

    return Path(__file__).resolve().parents[2]


def resolve_user_data_dir() -> Path:
    local_appdata = os.getenv("LOCALAPPDATA")
    if local_appdata:
        return (Path(local_appdata) / APP_DIR_NAME).resolve()

    return (Path.home() / ".background-remover").resolve()


def resolve_model_cache_dir() -> Path:
    override = os.getenv(MODEL_CACHE_ENV_VAR)
    if override:
        return Path(override).resolve()

    return resolve_user_data_dir() / "models"


def ensure_runtime_dirs() -> Path:
    model_cache_dir = resolve_model_cache_dir()
    model_cache_dir.mkdir(parents=True, exist_ok=True)
    return model_cache_dir
