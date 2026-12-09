import pytest

from storage import db as db_module


@pytest.fixture
def sqlite_db(tmp_path, monkeypatch):
    """Point the storage layer at a throwaway SQLite database."""
    monkeypatch.setenv("DB_URL", f"sqlite:///{tmp_path / 'test.db'}")
    db_module.reset_engine()
    db_module.init_db()
    yield db_module
    db_module.reset_engine()
