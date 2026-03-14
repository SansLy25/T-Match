from dishka.integrations.fastapi import DishkaRoute, FromDishka
from fastapi import APIRouter, status

from src.application.commands.recommendation.get_feed.dto import (
    GetFeedInput,
    GetFeedOutput,
)
from src.application.commands.recommendation.get_feed.handler import GetFeedUsecase
from src.presentation.api.dependencies.security import CurrentUserId

router = APIRouter(prefix="/recommendations", tags=["Лента"], route_class=DishkaRoute)


@router.get("", status_code=status.HTTP_200_OK)
async def get_feed(
    user_id: CurrentUserId,
    usecase: FromDishka[GetFeedUsecase],
) -> GetFeedOutput:
    return await usecase.execute(GetFeedInput(user_id=user_id.value))
