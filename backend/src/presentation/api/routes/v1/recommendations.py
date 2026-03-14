from dishka.integrations.fastapi import DishkaRoute, FromDishka
from fastapi import APIRouter, status

from src.application.commands.recommendation.get_feed.dto import (
    GetFeedInput,
    GetFeedOutput,
    RecommendedUserOutput,
)
from src.application.commands.recommendation.get_feed.handler import GetFeedUsecase
from src.presentation.api.dependencies.security import CurrentUserId

router = APIRouter(prefix="/recommendations", tags=["Лента"], route_class=DishkaRoute)


@router.get("", status_code=status.HTTP_200_OK, response_model=list[RecommendedUserOutput])
async def get_feed(
    user_id: CurrentUserId,
    usecase: FromDishka[GetFeedUsecase],
) -> list[RecommendedUserOutput]:
    result = await usecase.execute(GetFeedInput(user_id=user_id.value))
    return result.candidates
