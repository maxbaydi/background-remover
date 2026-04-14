# -*- mode: python ; coding: utf-8 -*-

from pathlib import Path

from PyInstaller.utils.hooks import (
    collect_data_files,
    collect_dynamic_libs,
    collect_submodules,
    copy_metadata,
)


ROOT_DIR = Path(SPECPATH)
BACKEND_DIR = ROOT_DIR / "backend"
FRONTEND_DIST_DIR = ROOT_DIR / "frontend" / "dist"

datas = [
    (str(FRONTEND_DIST_DIR), "frontend/dist"),
    (str(ROOT_DIR / "branding" / "app-logo.png"), "branding"),
    (str(ROOT_DIR / "branding" / "app-icon.ico"), "branding"),
]

datas += collect_data_files("webview")
datas += copy_metadata("pymatting")
datas += copy_metadata("rembg")

binaries = collect_dynamic_libs("onnxruntime")

hiddenimports = (
    collect_submodules("webview")
    + collect_submodules("uvicorn")
    + [
        "uvicorn.loops.auto",
        "uvicorn.protocols.http.auto",
        "uvicorn.protocols.websockets.auto",
    ]
)

a = Analysis(
    ["desktop_app.py"],
    pathex=[str(ROOT_DIR), str(BACKEND_DIR)],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="BackgroundRemover",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    icon=str(ROOT_DIR / "branding" / "app-icon.ico"),
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name="BackgroundRemover",
)
