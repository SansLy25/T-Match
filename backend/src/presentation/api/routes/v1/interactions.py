from dishka.integrations.fastapi import DishkaRoute, FromDishka
from fastapi import APIRouter, Response, status

from src.application.commands.interaction.record_action.dto import RecordUserActionInput
from src.application.commands.interaction.record_action.handler import RecordUserActionUsecase
from src.application.commands.interaction.report_user.dto import ReportUserInput
from src.application.commands.interaction.report_user.handler import ReportUserUsecase
from src.application.queries.interaction.list_matches.dto import ListMatchesInput
from src.application.queries.interaction.list_matches.interface import ListMatchesQueryHandlerInterface
from src.presentation.api.dependencies.security import CurrentUserId
from src.presentation.api.schemas.interaction import (
    MatchReadSchema,
    UserActionCreateSchema,
    UserActionResultSchema,
    UserReportCreateSchema,
)

router = APIRouter(prefix="/interactions", tags=["Interactions"], route_class=DishkaRoute)


@router.post("/actions", status_code=status.HTTP_200_OK)
async def record_action(
    body: UserActionCreateSchema,
    user_id: CurrentUserId,
    usecase: FromDishka[RecordUserActionUsecase],
) -> UserActionResultSchema:
    result = await usecase.execute(
        RecordUserActionInput(
            actor_user_id=user_id.value,
            target_user_id=body.target_user_id,
            action_type=body.action,
        )
    )
    return UserActionResultSchema(
        is_match=result.is_match,
        match_id=result.match_id,
        matched_user_id=result.matched_user_id,
        chat_id=result.chat_id,
    )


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


@router.get("/matches", status_code=status.HTTP_200_OK)
async def list_matches(
    user_id: CurrentUserId,
    query_handler: FromDishka[ListMatchesQueryHandlerInterface],
) -> list[MatchReadSchema]:
    result = await query_handler.execute(ListMatchesInput(user_id=user_id.value))
    return [
        MatchReadSchema(
            match_id=match.match_id,
            matched_user_id=match.matched_user_id,
            first_name=match.first_name,
            second_name=match.second_name,
            age=match.age,
            city=match.city,
            description=match.description,
            photo_file_keys=match.photo_file_keys,
            created_at=match.created_at,
        )
        for match in result
    ]
