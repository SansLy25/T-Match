from dishka.integrations.fastapi import DishkaRoute, FromDishka
from fastapi import APIRouter, HTTPException, status

from src.application.commands.user.authenticate.dto import AuthenticateInput
from src.application.commands.user.authenticate.handler import AuthenticateUsecase
from src.application.commands.user.refresh_token.dto import RefreshTokenInput
from src.application.commands.user.refresh_token.handler import RefreshTokenUsecase
from src.application.commands.user.register.dto import RegisterUserInput
from src.application.commands.user.register.handler import RegisterUserUsecase
from src.domain.user.exceptions import (
    InvalidCredentialsError,
    InvalidRefreshTokenError,
    UserAlreadyExistsError,
    UserNotFoundError,
)
from src.presentation.api.schemas.user import (
    RefreshTokenSchema,
    TokenReadSchema,
    UserCreateSchema,
    UserLoginSchema,
    UserReadSchema,
    UserRegisterSchema,
)

router = APIRouter(prefix="/users/auth", tags=["Пользователи"], route_class=DishkaRoute)


@router.post("/register", response_model=UserRegisterSchema, status_code=status.HTTP_201_CREATED)
async def register(
    body: UserCreateSchema,
    usecase: FromDishka[RegisterUserUsecase],
) -> UserRegisterSchema:
    try:
        result = await usecase.execute(
            RegisterUserInput(
                first_name=body.first_name,
                second_name=body.second_name,
                email=body.email,
                avatar_file_key=body.avatar_file_key,
                password=body.password,
            )
        )
    except UserAlreadyExistsError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc

    user_read = UserReadSchema(
        id=result.user_id,
        first_name=result.first_name,
        second_name=result.second_name,
        email=result.email,
        avatar_file_key=result.avatar_file_key,
    )
    tokens = TokenReadSchema(
        access_token=result.access_token,
        refresh_token=result.refresh_token,
    )
    return UserRegisterSchema(user=user_read, tokens=tokens)


@router.post("/login")
async def login(
    body: UserLoginSchema,
    usecase: FromDishka[AuthenticateUsecase],
) -> TokenReadSchema:
    try:
        result = await usecase.execute(
            AuthenticateInput(email=body.email, password=body.password)
        )
    except InvalidCredentialsError as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc)) from exc
    except UserNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc

    return TokenReadSchema(
        access_token=result.access_token,
        refresh_token=result.refresh_token,
    )
