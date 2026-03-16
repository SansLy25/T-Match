from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from src.domain.user.enums import Gender


class UserCreateSchema(BaseModel):
    first_name: str = Field(..., min_length=2, max_length=50, description="Имя пользователя.")
    second_name: str = Field(..., min_length=2, max_length=50, description="Фамилия пользователя.")
    gender: Gender = Field(description="Пол пользователя.")
    age: int = Field(description="Возраст пользователя в полных годах.", ge=18, le=120)
    city: str = Field(description="Город пользователя.")
    email: EmailStr = Field(description="Email, используемый для входа в приложение.")
    in_bank_id: str = Field(
        description="Внешний идентификатор пользователя в банковской системе.",
        min_length=1,
    )
    description: str | None = Field(default=None, description="Краткое описание профиля.")
    photo_file_keys: list[str] | None = Field(
        default=None,
        description="Ключи файлов фотографий в файловом хранилище.",
    )
    android_push_token: str | None = Field(
        default=None,
        min_length=1,
        description="FCM token Android-устройства для push-уведомлений.",
    )
    password: str = Field(..., min_length=8, description="Пароль пользователя.")


class UserLoginSchema(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "email": "seed.user.0001@example.com",
                "password": "Password123!",
                "android_push_token": "fcm-device-token",
            }
        }
    )

    email: EmailStr = Field(description="Email пользователя.")
    password: str = Field(description="Пароль пользователя.")
    android_push_token: str | None = Field(
        default=None,
        min_length=1,
        description="Необязательный FCM token Android-устройства, который можно сохранить при логине.",
    )


class UserReadSchema(BaseModel):
    id: UUID = Field(description="Идентификатор пользователя в системе.")
    first_name: str = Field(description="Имя пользователя.")
    second_name: str = Field(description="Фамилия пользователя.")
    email: EmailStr = Field(description="Email пользователя.")
    description: str | None = Field(default=None, description="Краткое описание профиля.")
    photo_file_keys: list[str] | None = Field(
        default=None,
        description="Ключи фотографий пользователя в файловом хранилище.",
    )
    ready_to_give: bool = Field(
        default=False,
        description="Признак того, что профиль заполнен достаточно для участия в рекомендациях.",
    )

class UserUpdateProfileSchema(BaseModel):
    description: str | None = Field(default=None, description="Новое описание профиля.")
    photo_file_keys: list[str] | None = Field(
        default=None,
        description="Новый список ключей фотографий пользователя.",
    )
    android_push_token: str | None = Field(
        default=None,
        min_length=1,
        description="FCM token Android-устройства. Передайте `null`, чтобы удалить токен.",
    )


class TokenReadSchema(BaseModel):
    access_token: str = Field(description="JWT access token для авторизации запросов.")
    refresh_token: str = Field(description="JWT refresh token для обновления access token.")


class RefreshTokenSchema(BaseModel):
    refresh_token: str = Field(description="Refresh token, полученный ранее при логине или регистрации.")


class UserRegisterSchema(BaseModel):
    user: UserReadSchema = Field(description="Созданный пользователь.")
    tokens: TokenReadSchema = Field(description="Пара токенов для дальнейшей авторизации.")
