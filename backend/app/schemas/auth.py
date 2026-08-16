from typing import Optional
from pydantic import BaseModel, EmailStr, Field, ConfigDict


class SignupRequest(BaseModel):
    email: EmailStr = Field(..., description="Student email address", json_schema_extra={"example": "alex@student.edu"})
    password: str = Field(..., min_length=6, description="Password (at least 6 characters)", json_schema_extra={"example": "password123"})
    full_name: str = Field(..., min_length=2, max_length=150, description="Full name of the student", json_schema_extra={"example": "Alex Chen"})

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "email": "alex@student.edu",
                "password": "password123",
                "full_name": "Alex Chen"
            }
        }
    )


class LoginRequest(BaseModel):
    email: EmailStr = Field(..., description="Student email address", json_schema_extra={"example": "alex@student.edu"})
    password: str = Field(..., description="Account password", json_schema_extra={"example": "password123"})

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "email": "alex@student.edu",
                "password": "password123"
            }
        }
    )


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: int
    profile_id: int
    email: str
    full_name: str

    model_config = ConfigDict(from_attributes=True)


class TokenPayload(BaseModel):
    sub: Optional[str] = None
