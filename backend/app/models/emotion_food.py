from sqlalchemy import Integer, String
from sqlalchemy.orm import mapped_column, Mapped
from backend.app.db.base import Base

class EmotionFood(Base):
    __tablename__ = "emotion_food"
    id:          Mapped[int]  = mapped_column(Integer, primary_key=True)
    emotion:     Mapped[str]  = mapped_column(String(20))
    food:        Mapped[str]  = mapped_column(String(100))
    explanation: Mapped[str]  = mapped_column(String(4000))
