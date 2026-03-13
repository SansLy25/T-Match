from pydantic import BaseModel, EmailStr, Field, HttpUrl
from uuid import UUID


class UserCreateSchema(BaseModel):
    first_name: str = Field(..., min_length=2, max_length=50)
    second_name: str = Field(..., min_length=2, max_length=50)
    email: EmailStr
    avatar_file_key: HttpUrl | None = Field(default=None)
    password: str = Field(..., min_length=8)


class UserLoginSchema(BaseModel):
    email: EmailStr
    password: str


class UserReadSchema(BaseModel):
    id: UUID
    first_name: str
    second_name: str
    email: EmailStr
    avatar_file_key: str | None = None


class TokenReadSchema(BaseModel):
    access_token: str
    refresh_token: str


class RefreshTokenSchema(BaseModel):
    refresh_token: str


class UserRegisterSchema(BaseModel):
    user: UserReadSchema
    tokens: TokenReadSchema
