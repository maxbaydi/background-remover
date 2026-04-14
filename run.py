from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

BACKEND_DIR_NAME = "backend"
FRONTEND_DIR_NAME = "frontend"
FRONTEND_DIST_DIR_NAME = "dist"
FRONTEND_NODE_MODULES_DIR_NAME = "node_modules"
FRONTEND_BUILD_INPUTS = (
    "src",
    "public",
    "index.html",
    "package.json",
    "package-lock.json",
    "tsconfig.json",
    "tsconfig.app.json",
    "tsconfig.node.json",
    "vite.config.ts",
    "components.json",
)


def resolve_repo_root() -> Path:
    return Path(__file__).resolve().parent


def resolve_backend_dir(repo_root: Path) -> Path:
    return repo_root / BACKEND_DIR_NAME


def resolve_frontend_dir(repo_root: Path) -> Path:
    return repo_root / FRONTEND_DIR_NAME


def resolve_backend_python(backend_dir: Path) -> Path:
    python_path = backend_dir / ".venv" / "Scripts" / "python.exe"
    if not python_path.is_file():
        raise FileNotFoundError(
            "Не найден backend/.venv/Scripts/python.exe. "
            "Сначала подготовьте backend-окружение."
        )
    return python_path


def resolve_npm_command() -> str:
    npm_path = shutil.which("npm.cmd") or shutil.which("npm")
    if not npm_path:
        raise FileNotFoundError("Не найден npm или npm.cmd в PATH.")
    return npm_path


def iter_input_files(path: Path):
    if not path.exists():
        return

    if path.is_file():
        yield path
        return

    for file_path in path.rglob("*"):
        if not file_path.is_file():
            continue
        if FRONTEND_NODE_MODULES_DIR_NAME in file_path.parts:
            continue
        if FRONTEND_DIST_DIR_NAME in file_path.parts:
            continue
        yield file_path


def latest_modified_timestamp(paths: tuple[Path, ...]) -> float:
    latest = 0.0
    for path in paths:
        for file_path in iter_input_files(path):
            latest = max(latest, file_path.stat().st_mtime)
    return latest


def frontend_build_required(frontend_dir: Path) -> bool:
    dist_index = frontend_dir / FRONTEND_DIST_DIR_NAME / "index.html"
    if not dist_index.is_file():
        return True

    input_paths = tuple(frontend_dir / item for item in FRONTEND_BUILD_INPUTS)
    latest_input_timestamp = latest_modified_timestamp(input_paths)
    return latest_input_timestamp > dist_index.stat().st_mtime


def run_checked(command: list[str], cwd: Path) -> None:
    try:
        subprocess.run(command, cwd=cwd, check=True)
    except FileNotFoundError as exc:
        raise RuntimeError(f"Не удалось запустить команду: {' '.join(command)}") from exc
    except subprocess.CalledProcessError as exc:
        raise RuntimeError(
            f"Команда завершилась с ошибкой ({exc.returncode}): {' '.join(command)}"
        ) from exc


def ensure_frontend_build(frontend_dir: Path, rebuild: bool = False) -> None:
    node_modules_dir = frontend_dir / FRONTEND_NODE_MODULES_DIR_NAME
    npm_command = resolve_npm_command()
    if not node_modules_dir.is_dir():
        print("Устанавливаю frontend-зависимости...")
        run_checked([npm_command, "install"], frontend_dir)

    if rebuild or frontend_build_required(frontend_dir):
        print("Собираю production frontend...")
        run_checked([npm_command, "run", "build"], frontend_dir)
        return

    print("Использую актуальную production-сборку frontend.")


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Единый launcher для production-сборки Background Remover."
    )
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--rebuild", action="store_true")
    parser.add_argument("--skip-build", action="store_true")
    return parser.parse_args(argv)


def start_server(backend_python: Path, backend_dir: Path, host: str, port: int) -> int:
    env = os.environ.copy()
    env.setdefault("PYTHONUTF8", "1")
    print(f"Запускаю приложение на http://{host}:{port}")
    return subprocess.call(
        [
            str(backend_python),
            "-m",
            "uvicorn",
            "app.main:app",
            "--host",
            host,
            "--port",
            str(port),
        ],
        cwd=backend_dir,
        env=env,
    )


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    repo_root = resolve_repo_root()
    backend_dir = resolve_backend_dir(repo_root)
    frontend_dir = resolve_frontend_dir(repo_root)
    backend_python = resolve_backend_python(backend_dir)

    if not args.skip_build:
        ensure_frontend_build(frontend_dir, rebuild=args.rebuild)

    return start_server(backend_python, backend_dir, args.host, args.port)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
