from dishka.integrations.fastapi import DishkaRoute, FromDishka
from fastapi import APIRouter, Response, status

from src.application.commands.interaction.record_action.dto import RecordUserActionInput
from src.application.commands.interaction.record_action.handler import RecordUserActionUsecase
from src.application.commands.interaction.report_user.dto import ReportUserInput
from src.application.commands.interaction.report_user.handler import ReportUserUsecase
from src.presentation.api.dependencies.security import CurrentUserId
from src.presentation.api.schemas.interaction import (
    UserActionCreateSchema,
    UserReportCreateSchema,
)

router = APIRouter(prefix="/interactions", tags=["Interactions"], route_class=DishkaRoute)


@router.post("/actions", status_code=status.HTTP_204_NO_CONTENT)
async def record_action(
    body: UserActionCreateSchema,
    user_id: CurrentUserId,
    usecase: FromDishka[RecordUserActionUsecase],
) -> Response:
    await usecase.execute(
        RecordUserActionInput(
            actor_user_id=user_id.value,
            target_user_id=body.target_user_id,
            action_type=body.action,
        )
    )
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/reports", status_code=status.HTTP_204_NO_CONTENT)
async def report_user(
    body: UserReportCreateSchema,
    user_id: CurrentUserId,
    usecase: FromDishka[ReportUserUsecase],
) -> Response:
    await usecase.execute(
        ReportUserInput(
            reporter_user_id=user_id.value,
            target_user_id=body.target_user_id,
            reason=body.reason,
            comment=body.comment,
        )
    )
    return Response(status_code=status.HTTP_204_NO_CONTENT)
