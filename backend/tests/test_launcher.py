from __future__ import annotations

import importlib.util
import os
from pathlib import Path


def load_launcher_module():
    launcher_path = Path(__file__).resolve().parents[2] / "run.py"
    spec = importlib.util.spec_from_file_location("background_remover_launcher", launcher_path)
    if spec is None or spec.loader is None:
        raise AssertionError("Не удалось загрузить run.py")

    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_frontend_build_required_when_dist_missing(tmp_path: Path) -> None:
    launcher = load_launcher_module()

    frontend_dir = tmp_path / "frontend"
    src_dir = frontend_dir / "src"
    src_dir.mkdir(parents=True)
    (src_dir / "App.tsx").write_text("export default null", encoding="utf-8")

    assert launcher.frontend_build_required(frontend_dir) is True


def test_frontend_build_required_when_sources_newer_than_dist(tmp_path: Path) -> None:
    launcher = load_launcher_module()

    frontend_dir = tmp_path / "frontend"
    src_dir = frontend_dir / "src"
    dist_dir = frontend_dir / "dist"
    src_dir.mkdir(parents=True)
    dist_dir.mkdir(parents=True)

    src_file = src_dir / "App.tsx"
    dist_file = dist_dir / "index.html"
    dist_file.write_text("built", encoding="utf-8")
    src_file.write_text("updated source", encoding="utf-8")
    os.utime(dist_file, (1, 1))
    os.utime(src_file, (2, 2))

    assert launcher.frontend_build_required(frontend_dir) is True
