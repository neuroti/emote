# backend/app/routers/profile.py
from fastapi import APIRouter, Depends
from backend.app.core.deps import get_current_user
from backend.app.schemas.user import UserRead

router = APIRouter(prefix="/users", tags=["Users"])

@router.get("/me", response_model=UserRead)
async def read_me(current=Depends(get_current_user)):
    return current
