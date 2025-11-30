from enum import Enum
from pydantic import BaseModel, Field, constr, conint

class Activity(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"

class UserCreate(BaseModel):
    name: constr(min_length=1, max_length=50)
    age: conint(ge=1, le=120)
    gender: constr(pattern=r"^(m(ale)?|f(emale)?|남|여)$")
    height_cm: conint(ge=50, le=250)
    weight_kg: conint(ge=10, le=300)
    activity_level: Activity
    password: constr(min_length=8, max_length=128)

class UserRead(BaseModel):
    id: int
    name: str
    age: int
    gender: str
    height_cm: int
    weight_kg: int
    activity_level: Activity

    model_config = {"from_attributes": True}  # Pydantic v2
