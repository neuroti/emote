# backend/app/db/base.py
from sqlalchemy.orm import declarative_base

# 모든 모델이 import 되기 전에 Base 객체가 먼저 정의돼 있어야 합니다.
Base = declarative_base()

# ----- 모델 임포트 (여기서만) ---------------------------------
# 순환 import 방지를 위해 가장 마지막에 import 하세요.
from backend.app.models.user import User   # noqa: E402, F401
from backend.app.models.food import Food   # noqa: E402, F401
from backend.app.models.emotion_food import EmotionFood
# --------------------------------------------------------------
