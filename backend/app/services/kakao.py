# backend/app/services/kakao.py
import json

import httpx
from typing import List, Dict, Any
from backend.app.core.config import settings

KAKAO_HEADERS = {"Authorization": f"KakaoAK {settings.KAKAO_REST_KEY}"}
print("▶ KAKAO_HEADERS =", KAKAO_HEADERS)

async def search_restaurants(
    query: str, lat: float, lng: float, radius: int = 2000, size: int = 12
) -> List[Dict[str, Any]]:
    url = "https://dapi.kakao.com/v2/local/search/keyword.json"
    params = {"query": query, "y": lat, "x": lng, "radius": radius, "size": size}
    async with httpx.AsyncClient(timeout=5) as client:
        r = await client.get(url, headers=KAKAO_HEADERS, params=params)
        print("▶ 실제 요청 헤더 =", dict(r.request.headers))
        try:
            r.raise_for_status()
        except httpx.HTTPStatusError:
            print("카카오 응답 →", r.text)
            raise

        return r.json()["documents"]          # name, road_address_name, phone, ...
