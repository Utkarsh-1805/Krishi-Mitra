"""Database engine and session setup (async SQLAlchemy 2.0).

Spec-02 will add real models. For now this file gives the rest of the
codebase a single place to import the engine, session factory, and the
declarative ``Base`` that all ORM models will inherit from.
"""

from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase

from app.config import get_settings

settings = get_settings()

# The async engine talks to PostgreSQL via the asyncpg driver.
engine = create_async_engine(settings.DATABASE_URL, echo=False, future=True)

# Session factory — call this to get a fresh DB session per request.
AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


class Base(DeclarativeBase):
    """Base class for all SQLAlchemy ORM models (shared metadata)."""


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """FastAPI dependency that yields a DB session and closes it after use."""
    async with AsyncSessionLocal() as session:
        yield session
