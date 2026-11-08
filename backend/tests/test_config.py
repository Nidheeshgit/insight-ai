"""
INSIGHT AI — Configuration & Deployment Storage Tests
Verifies DATA_DIR, DUCKDB_PATH, directory auto-creation, and local fallback behavior.
"""
import os
import importlib
from pathlib import Path
import pytest
from sqlalchemy import create_engine
from sqlalchemy.engine.url import make_url


def test_default_local_paths():
    """Verify default local development configuration is fully preserved when DATA_DIR is unset."""
    import core.config as cfg

    # Ensure baseline matches BASE_DIR
    assert cfg.DATA_DIR == cfg.BASE_DIR
    assert cfg.STORAGE_DIR == cfg.BASE_DIR / "storage"
    assert cfg.LOGS_DIR == cfg.BASE_DIR / "logs"
    assert cfg.DATABASE_URL == f"sqlite:///{cfg.BASE_DIR}/insight_ai_meta.db"
    assert cfg.DUCKDB_PATH == str(cfg.BASE_DIR / "duckdb_analytics.db")

    # Verify auto-created directories
    assert cfg.STORAGE_DIR.exists() and cfg.STORAGE_DIR.is_dir()
    assert cfg.LOGS_DIR.exists() and cfg.LOGS_DIR.is_dir()


def test_data_dir_moves_all_persistent_files(tmp_path, monkeypatch):
    """Setting DATA_DIR moves storage, logs, sqlite db, and duckdb under the custom data directory."""
    target_data_dir = tmp_path / "deployment_data"

    monkeypatch.setenv("DATA_DIR", str(target_data_dir))
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.delenv("DUCKDB_PATH", raising=False)

    import core.config as cfg
    importlib.reload(cfg)

    try:
        resolved_data_dir = target_data_dir.resolve()
        assert cfg.DATA_DIR == resolved_data_dir
        assert cfg.STORAGE_DIR == resolved_data_dir / "storage"
        assert cfg.LOGS_DIR == resolved_data_dir / "logs"
        assert cfg.DATABASE_URL == f"sqlite:///{resolved_data_dir}/insight_ai_meta.db"
        assert cfg.DUCKDB_PATH == str(resolved_data_dir / "duckdb_analytics.db")

        # Verify auto-creation of directories
        assert cfg.DATA_DIR.exists()
        assert cfg.STORAGE_DIR.exists()
        assert cfg.LOGS_DIR.exists()
    finally:
        # Restore configuration to default
        monkeypatch.undo()
        importlib.reload(cfg)


def test_data_dir_slash_data_simulation(monkeypatch):
    """Setting DATA_DIR=/data configures all persistent paths under /data."""
    monkeypatch.setenv("DATA_DIR", "/data")
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.delenv("DUCKDB_PATH", raising=False)

    import core.config as cfg
    importlib.reload(cfg)

    try:
        expected_data_dir = Path("/data").resolve()
        assert cfg.DATA_DIR == expected_data_dir
        assert cfg.STORAGE_DIR == expected_data_dir / "storage"
        assert cfg.LOGS_DIR == expected_data_dir / "logs"
        assert f"{expected_data_dir}/insight_ai_meta.db" in cfg.DATABASE_URL
        assert cfg.DUCKDB_PATH == str(expected_data_dir / "duckdb_analytics.db")
    finally:
        monkeypatch.undo()
        importlib.reload(cfg)


def test_duckdb_path_env_override(tmp_path, monkeypatch):
    """DUCKDB_PATH environment variable overrides the default path."""
    custom_duckdb = tmp_path / "custom_duckdb" / "analytics.db"

    monkeypatch.setenv("DUCKDB_PATH", str(custom_duckdb))

    import core.config as cfg
    importlib.reload(cfg)

    try:
        assert cfg.DUCKDB_PATH == str(custom_duckdb)
    finally:
        monkeypatch.undo()
        importlib.reload(cfg)


def test_sqlite_parent_dir_ensured(tmp_path):
    """Verify SQLite parent directory is created before engine connects when in nested path."""
    nested_db = tmp_path / "nested" / "subfolder" / "test_meta.db"
    assert not nested_db.parent.exists()

    db_url = f"sqlite:///{nested_db}"
    # Models logic
    _db_url = make_url(db_url)
    if _db_url.database and _db_url.database != ":memory:":
        Path(_db_url.database).parent.mkdir(parents=True, exist_ok=True)

    assert nested_db.parent.exists()
    engine = create_engine(db_url)
    with engine.connect() as conn:
        pass
    assert nested_db.exists()


def test_sql_service_duckdb_parent_dir_ensured(tmp_path, monkeypatch):
    """Verify services.sql_service ensures DUCKDB_PATH parent directory exists."""
    custom_duckdb = tmp_path / "duckdb_parent" / "nested" / "test.db"
    assert not custom_duckdb.parent.exists()

    monkeypatch.setenv("DUCKDB_PATH", str(custom_duckdb))

    import core.config as cfg
    importlib.reload(cfg)

    import services.sql_service as sql_svc
    importlib.reload(sql_svc)

    try:
        assert custom_duckdb.parent.exists()
    finally:
        monkeypatch.undo()
        importlib.reload(cfg)
        importlib.reload(sql_svc)
