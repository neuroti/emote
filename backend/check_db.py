import os, asyncio, dotenv
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy import text

dotenv.load_dotenv()   # .env 읽기
url = (
    f"oracle+oracledb_async://{os.getenv('ORA_USER')}:{os.getenv('ORA_PWD')}"
    f"@{os.getenv('ORA_HOST')}:{os.getenv('ORA_PORT')}/?service_name={os.getenv('ORA_SERVICE')}"
)
print("URL =", url)

async def main():
    eng = create_async_engine(url)
    async with eng.connect() as conn:
        pong = await conn.scalar(text("SELECT 'pong' FROM dual"))  # ← text(...)
        print("✅ DB 연결 성공:", pong)

asyncio.run(main())
