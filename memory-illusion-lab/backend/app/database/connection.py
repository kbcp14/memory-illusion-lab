"""
Database connection — supports PostgreSQL (production) and SQLite (testing/dev).
URL read from DATABASE_URL env var. Falls back to SQLite for local dev without Postgres.
"""
from __future__ import annotations
import os
from sqlalchemy import create_engine, event, text
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import StaticPool

from app.database.base import Base  # noqa: F401 — imported so models register

DATABASE_URL: str = os.getenv(
    "DATABASE_URL",
    "sqlite:///./memory_illusion_lab.db",  # dev fallback
)

# SQLite-specific pragmas for foreign-key enforcement in tests
_IS_SQLITE = DATABASE_URL.startswith("sqlite")

if _IS_SQLITE:
    engine = create_engine(
        DATABASE_URL,
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    @event.listens_for(engine, "connect")
    def _set_sqlite_pragma(dbapi_conn, _):
        dbapi_conn.execute("PRAGMA foreign_keys=ON")
else:
    engine = create_engine(DATABASE_URL, pool_pre_ping=True)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db():
    """FastAPI dependency — yields a database session."""
    db: Session = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def create_all_tables() -> None:
    """Create all tables (called on startup when migrations are not used)."""
    # Import all models so they register with Base before create_all
    import app.models  # noqa: F401
    Base.metadata.create_all(bind=engine)


def check_connection() -> bool:
    """Return True if the database is reachable."""
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return True
    except Exception:
        return False
