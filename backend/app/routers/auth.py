# backend/app/routers/auth.py
from fastapi import APIRouter, Depends, HTTPException, status, Form
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from backend.app.db.session import get_db
from backend.app.models.user import User
from backend.app.core.security import verify_pw, create_access_token

router = APIRouter(prefix="/auth", tags=["Auth"])

@router.post("/login")
async def login(
    username: str = Form(...), password: str = Form(...),
    db: AsyncSession = Depends(get_db)
):
    stmt = select(User).where(User.name == username)
    user = (await db.execute(stmt)).scalar_one_or_none()
    if not user or not verify_pw(password, user.password_hash):
        raise HTTPException(status_code=400, detail="잘못된 자격 증명")
    token = create_access_token(sub=str(user.id))
    return {"access_token": token, "token_type": "bearer"}
