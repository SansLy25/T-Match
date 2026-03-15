from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from src.domain.user.enums import Gender


class UserCreateSchema(BaseModel):
    first_name: str = Field(..., min_length=2, max_length=50)
    second_name: str = Field(..., min_length=2, max_length=50)
    gender: Gender
    age: int
    city: str
    email: EmailStr
    in_bank_id: str
    public_key: str = Field(..., min_length=1)
    description: str | None = None
    photo_file_keys: list[str] | None = None
    password: str = Field(..., min_length=8)


class UserLoginSchema(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "email": "seed.user.001@example.com",
                "password": "Password123!",
            }
        }
    )

    email: EmailStr
    password: str


class UserReadSchema(BaseModel):
    id: UUID
    first_name: str
    second_name: str
    email: EmailStr
    public_key: str
    description: str | None = None
    photo_file_keys: list[str] | None = None
    ready_to_give: bool = False

class UserUpdateProfileSchema(BaseModel):
    description: str | None = None
    photo_file_keys: list[str] | None = None


class AndroidPushTokenSchema(BaseModel):
    token: str | None = Field(default=None, min_length=1)


class TokenReadSchema(BaseModel):
    access_token: str
    refresh_token: str


class RefreshTokenSchema(BaseModel):
    refresh_token: str


class UserRegisterSchema(BaseModel):
    user: UserReadSchema
    tokens: TokenReadSchema
