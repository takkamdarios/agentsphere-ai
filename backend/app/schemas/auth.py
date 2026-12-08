"""Auth request/response schemas."""

from pydantic import BaseModel, EmailStr, Field

from app.core.security import Role


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserOut(BaseModel):
    id: str
    email: EmailStr
    full_name: str
    role: Role
    organization_id: str
    department: str
    is_active: bool

    model_config = {"from_attributes": True}
