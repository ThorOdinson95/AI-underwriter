from __future__ import annotations

import os

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.config import settings
from app.database.base import Base

DATABASE_URL = os.getenv("DATABASE_URL") or (
    f"postgresql+psycopg://{settings.postgres_user}:{settings.postgres_password}"
    f"@{settings.postgres_host}:{settings.postgres_port}/{settings.postgres_db}"
)

connect_args = {}
poolclass = None
if DATABASE_URL.startswith("sqlite"):
    connect_args = {"check_same_thread": False}
    # A StaticPool is required for an in-memory test database, but sharing one
    # connection across concurrent web requests corrupts file-backed SQLite.
    if DATABASE_URL in {"sqlite://", "sqlite:///:memory:"}:
        poolclass = StaticPool

engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    connect_args=connect_args,
    poolclass=poolclass,
)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)


def init_db() -> None:
    Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
