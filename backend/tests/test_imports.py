import os
import subprocess
import sys
from pathlib import Path


def test_remove_bg_import_does_not_import_rembg() -> None:
    backend_dir = Path(__file__).resolve().parents[1]
    script = """
import importlib
import sys

importlib.import_module("app.api.remove_bg")
raise SystemExit(1 if "rembg" in sys.modules else 0)
"""
    result = subprocess.run(
        [sys.executable, "-c", script],
        cwd=backend_dir,
        env={**os.environ, "PYTHONPATH": str(backend_dir)},
        check=False,
    )

    assert result.returncode == 0
