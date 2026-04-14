from __future__ import annotations

import importlib.util
import sys
from pathlib import Path


def load_desktop_app_module():
    module_path = Path(__file__).resolve().parents[2] / "desktop_app.py"
    spec = importlib.util.spec_from_file_location("background_remover_desktop_app", module_path)
    if spec is None or spec.loader is None:
        raise AssertionError("Не удалось загрузить desktop_app.py")

    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def test_render_loading_html_contains_progress_bar_markup() -> None:
    desktop_app = load_desktop_app_module()

    html = desktop_app.render_loading_html()

    assert "progress-track" in html
    assert "startup-progress-fill" in html
    assert "window.updateStartupProgress" in html
    assert "aria-valuenow" in html


def test_startup_progress_controller_keeps_progress_monotonic() -> None:
    desktop_app = load_desktop_app_module()
    scripts: list[str] = []

    class StubWindow:
        def evaluate_js(self, script: str) -> None:
            scripts.append(script)

    controller = desktop_app.StartupProgressController(StubWindow())
    controller.update(40, "Первый этап", "ok")
    controller.update(15, "Старое значение", "ignored")

    assert len(scripts) == 1
    assert '"value": 40' in scripts[0]
