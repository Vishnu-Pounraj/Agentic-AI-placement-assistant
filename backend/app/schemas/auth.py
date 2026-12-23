from datetime import date, datetime
from decimal import Decimal
from typing import Literal
from pydantic import BaseModel, ConfigDict, EmailStr, Field


class SignupRequest(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=120)
    email: EmailStr
    password: str = Field(..., min_length=6, max_length=128)
    preferred_language: Literal["en", "ta", "bilingual"] = "bilingual"


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=1, max_length=128)


class ProfileSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    college: str | None = None
    degree: str | None = None
    branch: str | None = None
    graduation_year: int | None = None
    cgpa: Decimal | None = None
    target_role: str | None = None
    target_companies: list[str] | None = None
    preferred_language: str = "bilingual"
    xp_total: int = 0
    current_level: int = 1
    current_streak: int = 0
    longest_streak: int = 0
    last_active_date: date | None = None
    bio: str | None = None


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    full_name: str
    email: str
    role: str
    is_active: bool
    created_at: datetime | None = None
    profile: ProfileSummary | None = None


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


class ProfileUpdateRequest(BaseModel):
    full_name: str | None = Field(default=None, min_length=2, max_length=120)
    college: str | None = Field(default=None, max_length=180)
    degree: str | None = Field(default=None, max_length=100)
    branch: str | None = Field(default=None, max_length=100)
    graduation_year: int | None = Field(default=None, ge=2000, le=2035)
    cgpa: Decimal | None = Field(default=None, ge=0, le=10)
    target_role: str | None = Field(default=None, max_length=120)
    target_companies: list[str] | None = None
    preferred_language: Literal["en", "ta", "bilingual"] | None = None
    bio: str | None = Field(default=None, max_length=1000)
