# backend/scripts/bulk_fatsecret_seed.py

"""
FatSecret → FOODS 테이블 시드 스크립트
 - 한글 검색 MISS 시 사전 기반 영어 키워드 fallback
 - 재시도(backoff) + 호출 간 throttle
 - DB 중복(fatsecret_id ↔ 모델 PK id) 스킵
"""

import json
import time
import asyncio
from tqdm import tqdm
from sqlalchemy import select, insert, func
from sqlalchemy.exc import IntegrityError
from fastapi import HTTPException

from backend.app.services.fatsecret import fatsecret
from backend.app.db.session import AsyncSessionLocal
from backend.app.models.food import Food
from backend.app.core.config import settings

SEED_FILE     = "backend/data/korean_food_seed.json"
ENG_MAP_FILE  = "backend/data/korean_food_eng_map.json"
MAX_RETRIES   = 3
PAUSE_SECONDS = 2.0

async def first_hit(term: str) -> list[dict]:
    """
    한글 검색 → 실패 시 영어 키워드 fallback →
    에러 12(rate limit) 시 지수 backoff 재시도 →
    최종적으로 빈 리스트 반환
    """
    # 영어 맵 로드
    try:
        eng_map = json.load(open(ENG_MAP_FILE, encoding="utf-8"))
    except FileNotFoundError:
        eng_map = {}

    # 한글(term) 먼저, 다음 영어(term) 시도
    for t in (term, eng_map.get(term)):
        if not t:
            continue

        delay = PAUSE_SECONDS
        for attempt in range(1, MAX_RETRIES + 1):
            try:
                hit = fatsecret.foods_search(t, 1)
                if hit:
                    return hit
                # 빈 결과면 retry 없이 다음 term
                break
            except HTTPException as e:
                msg = str(getattr(e, "detail", e))
                if "error 12" in msg or "too many" in msg.lower():
                    print(f"⚠️ Rate limit on '{t}', retry {attempt}/{MAX_RETRIES} after {delay}s")
                    time.sleep(delay)
                    delay *= 2
                    continue
                # 다른 에러면 바로 예외 전파
                raise
        # term 간에도 짧게 throttle
        time.sleep(1)

    return []


async def main():
    # 시드 리스트 로드
    try:
        names = json.load(open(SEED_FILE, encoding="utf-8"))
    except FileNotFoundError:
        print(f"❌ Seed file not found: {SEED_FILE}")
        return

    print("👾 ORACLE USER =", settings.ORA_USER)
    inserted = 0

    # DB 세션 열기
    async with AsyncSessionLocal() as session:
        # 기존에 삽입된 PK(id) 집합 조회
        rows = await session.execute(select(Food.id))
        existing = {row[0] for row in rows}

        for kor in tqdm(names, desc="FatSecret seed"):
            # ① FatSecret 검색 + fallback + backoff
            hits = await first_hit(kor)
            if not hits:
                print(f"MISS {kor}")
                continue

            info = hits[0]
            fid = int(info["food_id"])

            # ② DB 중복 체크
            if fid in existing:
                print(f"SKIP (exists) {kor} → {fid}")
                continue

            # ③ 첫 번째 제공량(serving) 정보 추출
            servings = info.get("servings", {}).get("serving", [])
            serving = servings[0] if isinstance(servings, list) and servings else servings
            try:
                calories  = float(serving.get("calories", 0))
                protein_g = float(serving.get("protein", 0))
                fat_g     = float(serving.get("fat", 0))
                carbs_g   = float(serving.get("carbohydrate", 0))
            except Exception:
                calories = protein_g = fat_g = carbs_g = 0.0

            brand = info.get("brand_name")

            # ④ INSERT
            stmt = insert(Food).values(
                id         = fid,
                name       = kor,
                calories   = calories,
                protein_g  = protein_g,
                fat_g      = fat_g,
                carbs_g    = carbs_g,
                brand      = brand,
            )
            try:
                await session.execute(stmt)
                await session.commit()
                existing.add(fid)
                inserted += 1
                print(f"INSERT {kor} → {fid}")
            except IntegrityError:
                await session.rollback()
                print(f"ERROR inserting {kor} → {fid}")

        # ⑤ 최종 커밋 & 통계 출력
        total = await session.scalar(select(func.count()).select_from(Food))
        print(f"✅ Done! Inserted {inserted} new rows")
        print(f"🔎 FOODS total rows: {total}")


if __name__ == "__main__":
    asyncio.run(main())