from pathlib import Path

from app import runtime_paths


def test_resolve_resource_root_uses_env_override(
    monkeypatch,
    tmp_path: Path,
) -> None:
    monkeypatch.setenv(runtime_paths.RESOURCE_ROOT_ENV_VAR, str(tmp_path))

    assert runtime_paths.resolve_resource_root() == tmp_path.resolve()


def test_resolve_model_cache_dir_uses_u2net_override(
    monkeypatch,
    tmp_path: Path,
) -> None:
    override_dir = tmp_path / "models"
    monkeypatch.setenv(runtime_paths.MODEL_CACHE_ENV_VAR, str(override_dir))

    assert runtime_paths.resolve_model_cache_dir() == override_dir.resolve()


def test_resolve_model_cache_dir_uses_localappdata(monkeypatch, tmp_path: Path) -> None:
    monkeypatch.delenv(runtime_paths.MODEL_CACHE_ENV_VAR, raising=False)
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))

    expected = tmp_path / runtime_paths.APP_DIR_NAME / "models"
    assert runtime_paths.resolve_model_cache_dir() == expected.resolve()


def test_ensure_runtime_dirs_creates_model_cache(
    monkeypatch,
    tmp_path: Path,
) -> None:
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    monkeypatch.delenv(runtime_paths.MODEL_CACHE_ENV_VAR, raising=False)

    model_dir = runtime_paths.ensure_runtime_dirs()

    assert model_dir.is_dir()
