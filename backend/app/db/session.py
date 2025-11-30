"""
Async Oracle session (SQLAlchemy 2.x + asyncio)
"""

from __future__ import annotations

from typing import AsyncIterator

from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from backend.app.core.config import settings
from backend.app.db.base import Base   # ← 경로 수정

# ─── 1. Oracle URL ─────────────────────────────────────────
DB_URL = (
    f"oracle+oracledb_async://{settings.ORA_USER}:{settings.ORA_PWD}"
    f"@{settings.ORA_HOST}:{settings.ORA_PORT}/?service_name={settings.ORA_SERVICE}"
)

# ─── 2. Async Engine ───────────────────────────────────────
engine = create_async_engine(
    DB_URL,
    echo=False,
    pool_pre_ping=True,
    pool_size=5,
    max_overflow=10,
)

# ─── 3. Session factory ────────────────────────────────────
AsyncSessionLocal: async_sessionmaker[AsyncSession] = async_sessionmaker(
    bind=engine,
    expire_on_commit=False,
)

# ─── 4. FastAPI dependency ─────────────────────────────────
async def get_db() -> AsyncIterator[AsyncSession]:
    async with AsyncSessionLocal() as session:
        yield session

# ─── 5. Optional health-check ──────────────────────────────
async def ping() -> bool:
    try:
        async with engine.connect() as conn:
            await conn.execute("SELECT 1 FROM DUAL")
        return True
    except Exception:
        return False
