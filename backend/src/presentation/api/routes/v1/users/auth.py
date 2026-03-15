from dishka.integrations.fastapi import DishkaRoute, FromDishka
from fastapi import APIRouter, status

from src.application.commands.user.authenticate.dto import AuthenticateInput
from src.application.commands.user.authenticate.handler import AuthenticateUsecase
from src.application.commands.user.register.dto import RegisterUserInput
from src.application.commands.user.register.handler import RegisterUserUsecase
from src.presentation.api.schemas.user import (
    TokenReadSchema,
    UserCreateSchema,
    UserLoginSchema,
    UserReadSchema,
    UserRegisterSchema,
)

router = APIRouter(prefix="/users/auth", tags=["Пользователи"], route_class=DishkaRoute)


@router.post("/register", status_code=status.HTTP_201_CREATED)
async def register(
    body: UserCreateSchema,
    usecase: FromDishka[RegisterUserUsecase],
) -> UserRegisterSchema:
    result = await usecase.execute(
        RegisterUserInput(
            first_name=body.first_name,
            second_name=body.second_name,
            gender=body.gender,
            in_bank_id=body.in_bank_id,
            email=body.email,
            public_key=body.public_key,
            description=body.description,
            photo_file_keys=body.photo_file_keys,
            password=body.password,
            age=body.age,
            city=body.city
        )
    )

    user_read = UserReadSchema(
        id=result.user_id,
        first_name=result.first_name,
        second_name=result.second_name,
        email=result.email,
        public_key=result.public_key,
        description=result.description,
        photo_file_keys=result.photo_file_keys,
        ready_to_give=bool(result.description and result.photo_file_keys),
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
    result = await usecase.execute(
        AuthenticateInput(email=body.email, password=body.password)
    )

    return TokenReadSchema(
        access_token=result.access_token,
        refresh_token=result.refresh_token,
    )
