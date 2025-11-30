# backend/scripts/init_db.py
import asyncio
from backend.app.db.session import engine, Base
from backend.app.db.base import Base

# print("테이블 개수:", len(Base.metadata.tables))   # ← 0 이면 import 누락

async def run():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

if __name__ == "__main__":
    asyncio.run(run())
