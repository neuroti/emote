# backend/app/models/food.py
from sqlalchemy import Integer, String, Float, Identity
from sqlalchemy.orm import Mapped, mapped_column
from backend.app.db.base import Base

class Food(Base):
    __tablename__ = "foods"

    id: Mapped[int] = mapped_column(Integer, Identity(), primary_key=True)
    name: Mapped[str] = mapped_column(String(200), index=True)
    calories: Mapped[float] = mapped_column(Float)
    protein_g: Mapped[float] = mapped_column(Float)
    fat_g: Mapped[float] = mapped_column(Float)
    carbs_g: Mapped[float] = mapped_column(Float)
    brand: Mapped[str | None] = mapped_column(String(100), nullable=True)
