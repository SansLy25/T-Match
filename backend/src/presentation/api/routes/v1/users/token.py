from dishka.integrations.fastapi import DishkaRoute, FromDishka
from fastapi import APIRouter, HTTPException, status

from src.application.commands.user.refresh_token.dto import RefreshTokenInput
from src.application.commands.user.refresh_token.handler import RefreshTokenUsecase
from src.domain.user.exceptions import InvalidRefreshTokenError, UserNotFoundError
from src.presentation.api.schemas.user import RefreshTokenSchema, TokenReadSchema

router = APIRouter(prefix="/users/token", tags=["Пользователи"], route_class=DishkaRoute)

@router.post("/refresh", response_model=TokenReadSchema, status_code=status.HTTP_200_OK)
async def refresh_token(
    body: RefreshTokenSchema,
    usecase: FromDishka[RefreshTokenUsecase],
) -> TokenReadSchema:
    try:
        result = await usecase.execute(
            RefreshTokenInput(refresh_token=body.refresh_token)
        )
    except InvalidRefreshTokenError as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(exc)) from exc
    except UserNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(exc)) from exc

    return TokenReadSchema(
        access_token=result.access_token,
        refresh_token=result.refresh_token,
    )
