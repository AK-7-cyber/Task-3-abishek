from pydantic import BaseModel, EmailStr, Field
from datetime import datetime


class UserCreate(BaseModel):
    """What a client sends to /register."""
    name: str = Field(..., example="Asha Verma")
    email: EmailStr = Field(..., example="asha@example.com")
    password: str = Field(..., min_length=8, example="StrongPassword123")


class UserLogin(BaseModel):
    """What a client sends to /login."""
    email: EmailStr
    password: str


class UserOut(BaseModel):
    """What the server sends back — the hashed_password NEVER leaves the server."""
    id: int
    name: str
    email: str
    created_at: datetime

    class Config:
        from_attributes = True


class Token(BaseModel):
    """The response from a successful login."""
    access_token: str
    token_type: str
