# backend/app/routers/users.py
from fastapi import APIRouter, Depends
from pydantic import BaseModel

from backend.app.core.deps import get_current_user
from backend.app.db.session import get_db


router = APIRouter(prefix="/users")

class Location(BaseModel):
    lat: float
    lng: float

@router.post("/location", status_code=204)
async def save_location(loc: Location,
                        db=Depends(get_db),
                        user=Depends(get_current_user)):
    user.location_lat = loc.lat
    user.location_lng = loc.lng
    await db.commit()