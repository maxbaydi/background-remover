from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

import run

APP_VERSION = "1.0.0"
BUILD_DIR_NAME = "desktop-build"
DIST_DIR_NAME = "dist-desktop"
INSTALLER_DIR_NAME = "installer-output"
DESKTOP_SPEC_FILENAME = "desktop.spec"
INSTALLER_SCRIPT_PATH = Path("installer") / "background-remover.iss"
REQUIRED_BRANDING_FILES = (
    Path("branding") / "app-logo.png",
    Path("branding") / "app-icon.ico",
)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Сборка desktop-версии Background Remover для Windows."
    )
    parser.add_argument("--rebuild-frontend", action="store_true")
    parser.add_argument("--skip-installer", action="store_true")
    parser.add_argument("--clean", action="store_true")
    return parser.parse_args(argv)


def run_checked(command: list[str], cwd: Path, env: dict[str, str] | None = None) -> None:
    try:
        subprocess.run(command, cwd=cwd, env=env, check=True)
    except subprocess.CalledProcessError as exc:
        raise RuntimeError(
            f"Команда завершилась с ошибкой ({exc.returncode}): {' '.join(command)}"
        ) from exc


def ensure_desktop_dependencies(backend_python: Path, backend_dir: Path) -> None:
    print("Устанавливаю desktop-зависимости Python...")
    run_checked(
        [
            str(backend_python),
            "-m",
            "pip",
            "install",
            "-r",
            "requirements-desktop.txt",
        ],
        cwd=backend_dir,
    )


def clean_outputs(repo_root: Path) -> None:
    for name in (BUILD_DIR_NAME, DIST_DIR_NAME, INSTALLER_DIR_NAME):
        target = repo_root / name
        if target.exists():
            shutil.rmtree(target)


def resolve_required_branding_assets(repo_root: Path) -> tuple[Path, Path]:
    resolved_paths: list[Path] = []
    missing_assets: list[str] = []

    for relative_path in REQUIRED_BRANDING_FILES:
        asset_path = (repo_root / relative_path).resolve()
        if asset_path.is_file():
            resolved_paths.append(asset_path)
            continue
        missing_assets.append(relative_path.as_posix())

    if missing_assets:
        missing = ", ".join(missing_assets)
        raise FileNotFoundError(
            f"Отсутствуют обязательные branding-ассеты: {missing}."
        )

    logo_path, icon_path = resolved_paths
    return logo_path, icon_path


def build_pyinstaller_bundle(
    backend_python: Path,
    repo_root: Path,
) -> None:
    print("Собираю desktop bundle через PyInstaller...")
    run_checked(
        [
            str(backend_python),
            "-m",
            "PyInstaller",
            "--noconfirm",
            "--clean",
            "--distpath",
            DIST_DIR_NAME,
            "--workpath",
            str(Path(BUILD_DIR_NAME) / "pyinstaller"),
            DESKTOP_SPEC_FILENAME,
        ],
        cwd=repo_root,
    )


def find_inno_setup_compiler() -> Path | None:
    path_compiler = shutil.which("ISCC.exe")
    if path_compiler:
        return Path(path_compiler)

    repo_root = run.resolve_repo_root()
    candidates = [
        repo_root / "tools" / "InnoSetup6" / "ISCC.exe",
        Path(r"C:\Program Files (x86)\Inno Setup 6\ISCC.exe"),
        Path(r"C:\Program Files\Inno Setup 6\ISCC.exe"),
    ]
    for path in candidates:
        if path.is_file():
            return path
    return None


def build_installer(repo_root: Path) -> bool:
    compiler = find_inno_setup_compiler()
    if compiler is None:
        print("Inno Setup не найден. Installer script подготовлен, но Setup.exe не собран.")
        return False

    print("Собираю Windows installer через Inno Setup...")
    run_checked(
        [
            str(compiler),
            f"/DMyAppVersion={APP_VERSION}",
            str(INSTALLER_SCRIPT_PATH),
        ],
        cwd=repo_root,
    )
    return True


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    repo_root = run.resolve_repo_root()
    backend_dir = run.resolve_backend_dir(repo_root)
    frontend_dir = run.resolve_frontend_dir(repo_root)
    backend_python = run.resolve_backend_python(backend_dir)
    build_dir = repo_root / BUILD_DIR_NAME
    build_dir.mkdir(parents=True, exist_ok=True)
    logo_path, icon_path = resolve_required_branding_assets(repo_root)

    if args.clean:
        clean_outputs(repo_root)
        build_dir.mkdir(parents=True, exist_ok=True)

    print(f"Использую логотип: {logo_path}")
    print(f"Использую иконку: {icon_path}")
    run.ensure_frontend_build(frontend_dir, rebuild=args.rebuild_frontend)
    ensure_desktop_dependencies(backend_python, backend_dir)
    build_pyinstaller_bundle(backend_python, repo_root)

    if args.skip_installer:
        return 0

    build_installer(repo_root)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
