from __future__ import annotations

import logging
from typing import Sequence, Dict, Any, List
from sqlalchemy import select
from backend.app.db.session import AsyncSession
from backend.app.models.food import Food
from backend.app.services.fatsecret import fatsecret
from backend.app.agents._base import Agent, Candidate

DEFAULT_KCAL = 600.0

class HealthAgent(Agent):
    name = "health"

    def __init__(self, db: AsyncSession):  # DB 세션 주입
        self.db = db

    async def run(
        self,
        *,
        user_input: str,
        user_ctx: Dict[str, Any],
        candidates: Sequence[Candidate],
    ) -> Sequence[Candidate]:

        logging.info("[MenuAgent] 실행됨 – 후보 %d개", len(candidates))

        results: List[Candidate] = []
        for c in candidates:
            kcal = await self._get_kcal(c["place_name"])
            if kcal is None:          # 마지막까지 못 구했으면 기본값
                kcal = DEFAULT_KCAL
                c["note"] = "칼로리 추정치"

            c["calorie"] = kcal
            results.append(c)

        # 예: 낮은 칼로리 우선 정렬
        results.sort(key=lambda x: x["calorie"])
        return results

    # ────────────────────────── helper ──────────────────────────
    async def _get_kcal(self, name: str) -> float | None:
        """
        1) FOODS 테이블 조회 → hit
        2) FatSecret 한글 검색 → hit
        3) ENG_MAP 번역 검색  → hit
        4) None 반환
        """
        # ① DB 먼저
        food = await self.db.scalar(
            select(Food).where(Food.name.ilike(f"%{name}%"))
        )
        if food and food.calories:
            return float(food.calories)

        # ② FatSecret 한글
        hit = fatsecret.foods_search(name, 1)
        kcal = self._extract_kcal(hit)
        if kcal:
            return kcal

        # ③ 영어 fallback
        from backend.scripts.bulk_fatsecret_seed import ENG_MAP
        eng = ENG_MAP.get(name)
        if eng:
            hit = fatsecret.foods_search(eng, 1)
            kcal = self._extract_kcal(hit)
            if kcal:
                return kcal

        # ④ 실패
        return None

    @staticmethod
    def _extract_kcal(hit: list | None) -> float | None:
        """FatSecret 검색 결과(hit[0])에서 kcal을 안전하게 추출"""
        if not hit:
            return None
        try:
            fid = int(hit[0]["food_id"])
            s = fatsecret.food_get(fid)["servings"]["serving"][0]
            kcal = float(s["calories"])
            return kcal if kcal > 0 else None
        except Exception:
            return None