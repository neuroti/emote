# backend/app/routers/data.py
from fastapi import APIRouter, Depends, Query
from backend.app.services.fatsecret import fatsecret
from backend.app.services.kakao import search_restaurants
from backend.app.core.deps import get_current_user     # JWT 인증

router = APIRouter(prefix="/ext", tags=["External"])

@router.get("/fat/food/{food_id}")
async def fat_food(food_id: int, _=Depends(get_current_user)):
    return fatsecret.food_get(food_id)

@router.get("/kakao/restaurants")
async def kakao_restaurants(
    lat: float = Query(...),
    lng: float = Query(...),
    keyword: str = Query("음식점"),
    size: int = Query(10, le=15),
    _=Depends(get_current_user)
):
    return await search_restaurants(keyword, lat, lng, size=size)
