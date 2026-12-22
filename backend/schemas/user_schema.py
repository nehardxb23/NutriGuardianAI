
from pydantic import BaseModel, EmailStr


# ==========================
# User Registration Schema
# ==========================
class UserCreate(BaseModel):
    name: str
    email: EmailStr
    password: str
    age: int
    gender: str
    height: float
    weight: float


# ==========================
# User Response Schema
# ==========================
class UserResponse(BaseModel):
    id: int
    name: str
    email: EmailStr
    age: int
    gender: str
    height: float
    weight: float

    class Config:
        from_attributes = True


# ==========================
# User Update Schema
# ==========================
class UserUpdate(BaseModel):
    name: str | None = None
    age: int | None = None
    gender: str | None = None
    height: float | None = None
    weight: float | None = None
