from uuid import UUID

from pydantic import BaseModel, EmailStr, Field

from src.domain.user.enums import Gender


class UserCreateSchema(BaseModel):
    first_name: str = Field(..., min_length=2, max_length=50)
    second_name: str = Field(..., min_length=2, max_length=50)
    gender: Gender
    age: int
    city: str
    email: EmailStr
    in_bank_id: str
    description: str | None = None
    photo_file_keys: list[str] | None = None
    password: str = Field(..., min_length=8)


class UserLoginSchema(BaseModel):
    email: EmailStr
    password: str


class UserReadSchema(BaseModel):
    id: UUID
    first_name: str
    second_name: str
    email: EmailStr
    description: str | None = None
    photo_file_keys: list[str] | None = None
    ready_to_give: bool = False

class UserUpdateProfileSchema(BaseModel):
    description: str | None = None
    photo_file_keys: list[str] | None = None


class TokenReadSchema(BaseModel):
    access_token: str
    refresh_token: str


class RefreshTokenSchema(BaseModel):
    refresh_token: str


class UserRegisterSchema(BaseModel):
    user: UserReadSchema
    tokens: TokenReadSchema
