# backend/app/routers/recommend.py
from fastapi import APIRouter, Depends, Query, HTTPException

from backend.app.agents.menu_agent import MenuAgent
from backend.app.agents.dish_agent import DishAgent
from backend.app.services.kakao import search_restaurants
from backend.app.agents.pipeline import RecommendationPipeline
from backend.app.agents.location_agent import LocationAgent
from backend.app.agents.health_agent import HealthAgent
from backend.app.agents.emotion_agent import EmotionAgent
from backend.app.agents.explanation_agent import ExplanationAgent
from backend.app.utils.kakao_adapt import kakao_to_candidate
from backend.app.db.session import get_db
from backend.app.core.deps import get_current_user
from backend.app.agents.menu_agent import MenuAgent
from backend.app.agents.dish_agent import DishAgent

router = APIRouter(prefix="/recommend", tags=["Recommend"])

@router.get("")
async def rec(
    lat: float = Query(..., description="위도"),
    lng: float = Query(..., description="경도"),
    q: str = Query("", description="기분 또는 음식 키워드"),
    db=Depends(get_db),
    user=Depends(get_current_user),
):
    # 1. 후보 장소 조회 (Kakao Map)
    docs = await search_restaurants("음식점", lat, lng, size=15)
    candidates = [kakao_to_candidate(d) for d in docs]

    # 2. 추천 파이프라인 실행 (위치 → 건강 → 감정 → 설명) : 스웜 , 리엑트 에이전트 형태
    pipeline = RecommendationPipeline(
        LocationAgent(),
        MenuAgent(),
        DishAgent(),    # 필요x
        HealthAgent(db),
        EmotionAgent(db),
        ExplanationAgent(),
    )
    results = await pipeline.run(
        user_input=q,
        user_ctx={"user": user, "max_distance_m": 3000},
        initial=candidates,
    )
    top5 = results[:5]


    if not top5:
        raise HTTPException(status_code=404, detail="추천된 음식점이 없습니다.")

    # JSON 직렬화 시 필요한 필드만 골라서 반환

    return [
        {
            "place_id": c.get("place_id"),
            "place_name": c.get("place_name"),
            "distance": c.get("distance"),
            "calorie": c.get("calorie"),
            "note": c.get("note"),
            "menus": c.get("menus", []),  # MenuAgent 결과
            "dish_name": c.get("dish_name"),  # DishAgent 결과
            "dish_explanation": c.get("dish_explanation"),  # DishAgent 설명
            "emotion": c.get("emotion"),  # EmotionAgent 결과
            "emotion_explanation": c.get("emotion_explanation"),  # ExplanationAgent 결과
        }
        for c in top5
    ]