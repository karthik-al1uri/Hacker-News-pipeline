"""Database connection and session management."""

import os

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, declarative_base, sessionmaker

load_dotenv()

Base = declarative_base()

_engine: Engine | None = None
_session_factory: sessionmaker | None = None


def get_engine() -> Engine:
    """Return a cached SQLAlchemy engine built from the DB_URL environment variable."""
    global _engine
    if _engine is None:
        db_url = os.getenv("DB_URL")
        if not db_url:
            raise RuntimeError("DB_URL is not set. Copy .env.example to .env or export DB_URL.")
        _engine = create_engine(db_url, pool_pre_ping=True)
    return _engine


def SessionLocal() -> Session:  # noqa: N802 - keeps the familiar SQLAlchemy name
    """Open a new database session bound to the shared engine."""
    global _session_factory
    if _session_factory is None:
        _session_factory = sessionmaker(autocommit=False, autoflush=False, bind=get_engine())
    return _session_factory()


def reset_engine() -> None:
    """Drop the cached engine (used by tests that switch DB_URL)."""
    global _engine, _session_factory
    if _engine is not None:
        _engine.dispose()
    _engine = None
    _session_factory = None


def init_db() -> None:
    """Create all tables that do not exist yet."""
    from storage.models import Story  # noqa: F401 - registers the model on Base

    Base.metadata.create_all(bind=get_engine())
