from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.app.routers import users, register, auth, profile, data, recommend

app = FastAPI(title="fChatbot")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # React dev 서버 주소
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(users.router)

@app.get("/healthz")
async def health():
    return {"status": "ok"}


app.include_router(register.router)
app.include_router(auth.router)
app.include_router(profile.router)
app.include_router(data.router)
app.include_router(recommend.router)