# app/services/fatsecret.py
from requests_oauthlib import OAuth1Session
from typing import Any
from fastapi import HTTPException

from backend.app.core.config import settings


class FatSecretClient:
    BASE = "https://platform.fatsecret.com/rest/server.api"

    def __init__(self):
        self._sess = OAuth1Session(
            settings.FAT_KEY,
            client_secret=settings.FAT_SECRET,
            signature_type="query",
            signature_method="HMAC-SHA1",
        )

    def _get(self, params: dict) -> dict[str, Any]:
        r = self._sess.get(self.BASE, params={**params, "format": "json"}, timeout=10)
        r.raise_for_status()
        data = r.json()
        if "error" in data:
            # FatSecret 오류 코드를 FastAPI 400으로 변환
            raise HTTPException(
                status_code=400,
                detail=f"FatSecret error {data['error']['code']}: {data['error']['message']}"
            )
        return data


    # 예) food.get
    def food_get(self, food_id: int) -> dict[str, Any]:
        return self._get({"method": "food.get", "food_id": food_id})["food"]

    # 예) foods.search
    def foods_search(self, q: str, max_results: int = 1):
        resp = self._get({
            "method": "foods.search",
            "search_expression": q,
            "max_results": max_results,
        })
        # -------- 안전 가드 --------
        foods = resp.get("foods", {})
        if not foods or "food" not in foods:
            return []                  # 검색 결과 0 건
        result = foods["food"]
        # FatSecret은 검색 1건일 때 dict, N건일 때 list 반환
        return result if isinstance(result, list) else [result]

fatsecret = FatSecretClient()
