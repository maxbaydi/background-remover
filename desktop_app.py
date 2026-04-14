from __future__ import annotations

import base64
import json
import logging
import sys
import threading
import time
from dataclasses import dataclass
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent
BACKEND_DIR = ROOT_DIR / "backend"

if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

import uvicorn
import webview

from app.desktop_runtime import (
    DEFAULT_HOST,
    configure_desktop_environment,
    find_available_port,
    wait_for_server,
)
from app.runtime_paths import resolve_resource_root

APP_TITLE = "Background Remover"
HEALTH_ENDPOINT = "/api/health"
STARTUP_TIMEOUT_SEC = 180.0
WINDOW_WIDTH = 1440
WINDOW_HEIGHT = 960
WINDOW_MIN_SIZE = (1100, 720)
INITIAL_STARTUP_PROGRESS = 14

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class StartupProgressState:
    value: int
    title: str
    detail: str


INITIAL_STARTUP_STATE = StartupProgressState(
    value=INITIAL_STARTUP_PROGRESS,
    title="Подготавливаем окно",
    detail="Запускаем desktop-оболочку и подготавливаем локальное окружение.",
)


def build_app_url(host: str, port: int) -> str:
    return f"http://{host}:{port}"


def normalize_progress_value(value: int) -> int:
    return max(0, min(100, int(value)))


def build_startup_progress_script(state: StartupProgressState) -> str:
    payload = json.dumps(
        {
            "value": normalize_progress_value(state.value),
            "title": state.title,
            "detail": state.detail,
        },
        ensure_ascii=False,
    )
    return (
        "(() => {"
        f"const payload = {payload};"
        "if (typeof window.updateStartupProgress === 'function') {"
        "window.updateStartupProgress(payload);"
        "}"
        "})()"
    )


PROGRESS_MIN_INTERVAL_SEC = 0.35


class StartupProgressController:
    def __init__(self, window: webview.Window) -> None:
        self._window = window
        self._lock = threading.Lock()
        self._value = INITIAL_STARTUP_STATE.value
        self._last_update_at = 0.0

    @property
    def value(self) -> int:
        with self._lock:
            return self._value

    def update(self, value: int, title: str, detail: str) -> None:
        normalized = normalize_progress_value(value)
        with self._lock:
            if normalized <= self._value:
                return
            self._value = normalized

            now = time.monotonic()
            wait = PROGRESS_MIN_INTERVAL_SEC - (now - self._last_update_at)
            if wait > 0:
                time.sleep(wait)

            script = build_startup_progress_script(
                StartupProgressState(value=normalized, title=title, detail=detail)
            )

            try:
                self._window.evaluate_js(script)
            except Exception:
                logger.debug("Не удалось обновить startup progress", exc_info=True)

            self._last_update_at = time.monotonic()


def load_startup_logo_data_url() -> str:
    logo_path = resolve_resource_root() / "branding" / "app-logo.png"
    if not logo_path.is_file():
        return ""

    encoded = base64.b64encode(logo_path.read_bytes()).decode("ascii")
    return f"data:image/png;base64,{encoded}"


def render_loading_html() -> str:
    logo_data_url = load_startup_logo_data_url()
    logo_markup = (
        f'<img class="logo" src="{logo_data_url}" alt="" aria-hidden="true" />'
        if logo_data_url
        else ""
    )
    initial_percent = INITIAL_STARTUP_STATE.value
    initial_title = INITIAL_STARTUP_STATE.title
    initial_detail = INITIAL_STARTUP_STATE.detail
    return (
        """
<!DOCTYPE html>
<html lang="ru">
<head>
  <meta charset="utf-8" />
  <title>Background Remover</title>
  <style>
    :root { color-scheme: light; }
    body {
      margin: 0;
      font-family: "Segoe UI", Arial, sans-serif;
      background:
        radial-gradient(circle at top, #f2f4f8 0%, #e7ebf1 48%, #d8dde6 100%);
      color: #121826;
      min-height: 100vh;
      display: grid;
      place-items: center;
    }
    .card {
      width: min(520px, calc(100vw - 48px));
      border-radius: 24px;
      background: rgba(255, 255, 255, 0.82);
      border: 1px solid rgba(18, 24, 38, 0.08);
      box-shadow: 0 24px 60px rgba(15, 23, 42, 0.14);
      padding: 32px;
      backdrop-filter: blur(18px);
    }
    .logo {
      width: 64px;
      height: 64px;
      object-fit: contain;
      margin-bottom: 18px;
    }
    .title {
      margin: 0 0 8px;
      font-size: 28px;
      font-weight: 700;
      letter-spacing: -0.03em;
    }
    .text {
      margin: 0;
      line-height: 1.6;
      color: #4b5563;
    }
    .progress-panel {
      margin-top: 28px;
      display: grid;
      gap: 12px;
    }
    .progress-meta {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      font-size: 14px;
      font-weight: 600;
      color: #1f2937;
    }
    .progress-track {
      width: 100%;
      height: 14px;
      border-radius: 999px;
      background: rgba(17, 24, 39, 0.08);
      overflow: hidden;
      position: relative;
    }
    .progress-fill {
      height: 100%;
      width: 0;
      border-radius: inherit;
      background: linear-gradient(90deg, #0f5ea6 0%, #3c8dd9 50%, #8dc4f6 100%);
      transition: width 0.28s ease;
      box-shadow: inset 0 0 0 1px rgba(255, 255, 255, 0.2);
    }
    .progress-detail {
      margin: 0;
      font-size: 14px;
      line-height: 1.6;
      color: #6b7280;
    }
  </style>
</head>
<body>
  <section class="card">
    __LOGO_MARKUP__
    <h1 class="title">Background Remover</h1>
    <p class="text">Приложение запускается. Окно откроется автоматически, как только локальный backend будет готов.</p>
    <div class="progress-panel">
      <div class="progress-meta">
        <span id="startup-progress-title">__INITIAL_TITLE__</span>
        <span id="startup-progress-value">__INITIAL_PERCENT__%</span>
      </div>
      <div
        id="startup-progress-track"
        class="progress-track"
        role="progressbar"
        aria-valuemin="0"
        aria-valuemax="100"
        aria-valuenow="__INITIAL_PERCENT__"
        aria-label="Прогресс запуска приложения"
      >
        <div
          id="startup-progress-fill"
          class="progress-fill"
          style="width: __INITIAL_PERCENT__%"
        ></div>
      </div>
      <p id="startup-progress-detail" class="progress-detail">__INITIAL_DETAIL__</p>
    </div>
  </section>
  <script>
    window.updateStartupProgress = (payload) => {
      const value = Math.max(0, Math.min(100, Number(payload.value) || 0));
      const title = String(payload.title || "");
      const detail = String(payload.detail || "");
      const fill = document.getElementById("startup-progress-fill");
      const valueNode = document.getElementById("startup-progress-value");
      const titleNode = document.getElementById("startup-progress-title");
      const detailNode = document.getElementById("startup-progress-detail");
      const track = document.getElementById("startup-progress-track");
      if (fill) {
        fill.style.width = `${value}%`;
      }
      if (valueNode) {
        valueNode.textContent = `${value}%`;
      }
      if (titleNode) {
        titleNode.textContent = title;
      }
      if (detailNode) {
        detailNode.textContent = detail;
      }
      if (track) {
        track.setAttribute("aria-valuenow", String(value));
      }
    };
  </script>
</body>
</html>
"""
        .replace("__LOGO_MARKUP__", logo_markup)
        .replace("__INITIAL_TITLE__", initial_title)
        .replace("__INITIAL_DETAIL__", initial_detail)
        .replace("__INITIAL_PERCENT__", str(initial_percent))
    )


def render_startup_error_html(message: str) -> str:
    logo_data_url = load_startup_logo_data_url()
    logo_markup = (
        f'<img class="logo" src="{logo_data_url}" alt="" aria-hidden="true" />'
        if logo_data_url
        else ""
    )
    return f"""
<!DOCTYPE html>
<html lang="ru">
<head>
  <meta charset="utf-8" />
  <title>Ошибка запуска</title>
  <style>
    body {{
      margin: 0;
      font-family: "Segoe UI", Arial, sans-serif;
      background: #f7f7f8;
      color: #111827;
      min-height: 100vh;
      display: grid;
      place-items: center;
      padding: 24px;
    }}
    .card {{
      width: min(560px, 100%);
      background: #ffffff;
      border: 1px solid #ef4444;
      border-radius: 20px;
      padding: 28px;
      box-shadow: 0 18px 40px rgba(17, 24, 39, 0.12);
    }}
    .logo {{
      width: 64px;
      height: 64px;
      object-fit: contain;
      margin-bottom: 18px;
    }}
    h1 {{
      margin: 0 0 10px;
      font-size: 26px;
    }}
    p {{
      margin: 0;
      line-height: 1.7;
      color: #374151;
      white-space: pre-wrap;
    }}
  </style>
</head>
<body>
  <section class="card">
    {logo_markup}
    <h1>Не удалось запустить приложение</h1>
    <p>{message}</p>
  </section>
</body>
</html>
"""


def show_error_dialog(message: str) -> None:
    try:
        import tkinter
        from tkinter import messagebox

        root = tkinter.Tk()
        root.withdraw()
        messagebox.showerror(APP_TITLE, message)
        root.destroy()
    except Exception:
        logger.exception("Не удалось показать системный диалог ошибки")


class DesktopFileApi:
    def __init__(self) -> None:
        self._window: webview.Window | None = None

    def set_window(self, window: webview.Window) -> None:
        self._window = window

    def save_file(self, base64_data: str, filename: str) -> bool:
        if self._window is None:
            return False
        try:
            result = self._window.create_file_dialog(
                webview.SAVE_DIALOG,
                save_filename=filename,
                file_types=("Image Files (*.png;*.webp)", "All Files (*.*)"),
            )
            if not result:
                return False
            file_path = result if isinstance(result, str) else result[0]
            data = base64.b64decode(base64_data)
            Path(file_path).write_bytes(data)
            return True
        except Exception:
            logger.exception("Ошибка сохранения файла")
            return False


class DesktopBackendHost:
    def __init__(
        self,
        host: str,
        port: int,
        startup_progress_reporter=None,
    ) -> None:
        self.host = host
        self.port = port
        self.startup_progress_reporter = startup_progress_reporter
        self._server: uvicorn.Server | None = None
        self._thread: threading.Thread | None = None

    def start(self) -> None:
        from app.main import create_app

        app = create_app(startup_progress_reporter=self.startup_progress_reporter)
        config = uvicorn.Config(
            app=app,
            host=self.host,
            port=self.port,
            log_level="info",
            access_log=False,
        )
        self._server = uvicorn.Server(config)
        self._thread = threading.Thread(
            target=self._server.run,
            name="background-remover-backend",
            daemon=True,
        )
        self._thread.start()

    def stop(self) -> None:
        if self._server is not None:
            self._server.should_exit = True

        if self._thread is not None:
            self._thread.join(timeout=10)


def prepare_environment() -> Path:
    user_data_dir = configure_desktop_environment()
    logger.info("Кэш моделей: %s", user_data_dir / "models")
    return user_data_dir


def bootstrap_window(window: webview.Window) -> None:
    progress = StartupProgressController(window)
    progress.update(
        22,
        "Подготавливаем запуск",
        "Выбираем локальный адрес и проверяем рабочее окружение.",
    )
    host = DEFAULT_HOST
    port = find_available_port(host)
    app_url = build_app_url(host, port)
    backend = DesktopBackendHost(
        host=host,
        port=port,
        startup_progress_reporter=progress.update,
    )

    logger.info("Запуск desktop backend на %s", app_url)
    progress.update(
        36,
        "Запускаем backend",
        f"Поднимаем локальный API на {app_url}.",
    )
    backend.start()

    try:
        health_url = f"{app_url}{HEALTH_ENDPOINT}"
        if not wait_for_server(health_url, timeout_sec=STARTUP_TIMEOUT_SEC):
            message = (
                "Локальный backend не успел подняться за ожидаемое время.\n"
                "Проверьте логи приложения и попробуйте снова."
            )
            window.load_html(render_startup_error_html(message))
            show_error_dialog(message)
            return

        progress.update(
            100,
            "Интерфейс готов",
            "Открываем основное окно приложения.",
        )
        window.load_url(app_url)
    finally:
        window.events.closed.wait()
        backend.stop()


def main() -> int:
    user_data_dir = prepare_environment()
    webview_storage_dir = user_data_dir / "webview"
    webview_storage_dir.mkdir(parents=True, exist_ok=True)
    file_api = DesktopFileApi()
    window = webview.create_window(
        APP_TITLE,
        html=render_loading_html(),
        width=WINDOW_WIDTH,
        height=WINDOW_HEIGHT,
        min_size=WINDOW_MIN_SIZE,
        resizable=True,
        text_select=True,
        js_api=file_api,
    )
    file_api.set_window(window)
    webview.start(
        bootstrap_window,
        args=(window,),
        private_mode=False,
        storage_path=str(webview_storage_dir),
        icon=str(resolve_resource_root() / "branding" / "app-icon.ico"),
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
