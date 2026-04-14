from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest


def load_build_desktop_module():
    module_path = Path(__file__).resolve().parents[2] / "build_desktop.py"
    spec = importlib.util.spec_from_file_location("background_remover_build_desktop", module_path)
    if spec is None or spec.loader is None:
        raise AssertionError("Не удалось загрузить build_desktop.py")

    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_resolve_required_branding_assets_returns_resolved_paths(tmp_path: Path) -> None:
    build_desktop = load_build_desktop_module()
    branding_dir = tmp_path / "branding"
    branding_dir.mkdir()

    logo_path = branding_dir / "app-logo.png"
    icon_path = branding_dir / "app-icon.ico"
    logo_path.write_bytes(b"logo")
    icon_path.write_bytes(b"icon")

    resolved_logo, resolved_icon = build_desktop.resolve_required_branding_assets(tmp_path)

    assert resolved_logo == logo_path.resolve()
    assert resolved_icon == icon_path.resolve()


def test_resolve_required_branding_assets_raises_for_missing_files(
    tmp_path: Path,
) -> None:
    build_desktop = load_build_desktop_module()
    branding_dir = tmp_path / "branding"
    branding_dir.mkdir()
    (branding_dir / "app-logo.png").write_bytes(b"logo")

    with pytest.raises(FileNotFoundError, match="branding/app-icon.ico"):
        build_desktop.resolve_required_branding_assets(tmp_path)
