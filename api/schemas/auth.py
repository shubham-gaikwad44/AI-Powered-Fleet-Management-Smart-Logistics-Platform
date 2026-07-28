from datetime import datetime
from typing import Optional
from pydantic import BaseModel, EmailStr, Field, ConfigDict

from db.models.user import UserRole


class UserCreate(BaseModel):
    email: EmailStr = Field(..., json_schema_extra={"example": "dispatcher@fleet-ai.com"})
    password: str = Field(..., min_length=6, json_schema_extra={"example": "SecurePass123!"})
    full_name: str = Field(..., json_schema_extra={"example": "Logistics Dispatcher"})
    role: UserRole = Field(default=UserRole.DISPATCHER, json_schema_extra={"example": "DISPATCHER"})


class LoginRequest(BaseModel):
    email: EmailStr = Field(..., json_schema_extra={"example": "dispatcher@fleet-ai.com"})
    password: str = Field(..., json_schema_extra={"example": "SecurePass123!"})


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    email: EmailStr
    full_name: str
    role: str
    is_active: bool
    created_at: datetime



class TokenSchema(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


class TokenData(BaseModel):
    user_id: Optional[str] = None
    role: Optional[str] = None
    email: Optional[str] = None
