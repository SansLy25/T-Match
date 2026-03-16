from dishka.integrations.fastapi import DishkaRoute, FromDishka
from fastapi import APIRouter, Response, status

from src.application.commands.interaction.block_user.dto import BlockUserInput
from src.application.commands.interaction.block_user.handler import BlockUserUsecase
from src.application.commands.interaction.dislike_user.dto import DislikeUserInput
from src.application.commands.interaction.dislike_user.handler import DislikeUserUsecase
from src.application.commands.interaction.like_user.dto import LikeUserInput
from src.application.commands.interaction.like_user.handler import LikeUserUsecase
from src.application.commands.interaction.report_user.dto import ReportUserInput
from src.application.commands.interaction.report_user.handler import ReportUserUsecase
from src.application.commands.interaction.unblock_user.dto import UnblockUserInput
from src.application.commands.interaction.unblock_user.handler import UnblockUserUsecase
from src.application.queries.interaction.list_audit.dto import ListAuditEventsInput
from src.application.queries.interaction.list_audit.interface import ListAuditEventsQueryHandlerInterface
from src.application.queries.interaction.list_incoming_likes.dto import ListIncomingLikesInput
from src.application.queries.interaction.list_incoming_likes.handler import (
    ListIncomingLikesUsecase,
)
from src.application.queries.interaction.list_matches.dto import ListMatchesInput
from src.application.queries.interaction.list_matches.interface import ListMatchesQueryHandlerInterface
from src.presentation.api.dependencies.security import CurrentUserId
from src.presentation.api.schemas.interaction import (
    AuditEventReadSchema,
    IncomingLikeReadSchema,
    InteractionTargetSchema,
    LikeUserResultSchema,
    MatchReadSchema,
    UserReportCreateSchema,
)

router = APIRouter(prefix="/interactions", route_class=DishkaRoute)


@router.post(
    "/likes",
    status_code=status.HTTP_200_OK,
    tags=["Взаимодействия"],
    summary="Поставить лайк пользователю",
    description=(
        "Фиксирует лайк текущего пользователя. Лайк можно поставить только пользователю, "
        "который ранее был показан в ленте рекомендаций. Если лайк взаимный, метод вернёт "
        "информацию о мэтче и созданном чате. Забаненный пользователь не может ставить лайки."
    ),
    response_description="Результат лайка и информация о мэтче, если он произошёл.",
    responses={
        200: {"description": "Лайк успешно сохранён."},
        401: {"description": "Пользователь не авторизован."},
        403: {"description": "Пользователь ограничен или действие недоступно."},
        404: {"description": "Целевой пользователь не найден."},
        422: {"description": "Некорректные входные данные."},
    },
)
async def like_user(
    body: InteractionTargetSchema,
    user_id: CurrentUserId,
    usecase: FromDishka[LikeUserUsecase],
) -> LikeUserResultSchema:
    result = await usecase.execute(
        LikeUserInput(
            actor_user_id=user_id.value,
            target_user_id=body.target_user_id,
        )
    )
    return LikeUserResultSchema(
        is_match=result.is_match,
        match_id=result.match_id,
        matched_user_id=result.matched_user_id,
        chat_id=result.chat_id,
    )


@router.get(
    "/incoming_likes",
    status_code=status.HTTP_200_OK,
    tags=["Взаимодействия"],
    summary="Получить пользователей, которые лайкнули меня",
    description=(
        "Возвращает пользователей, которые поставили лайк текущему пользователю и ещё не получили "
        "от него ответного действия. Если текущий пользователь уже лайкнул, дизлайкнул или "
        "заблокировал этого человека, в список он не попадёт. При получении списка такие профили "
        "помечаются как просмотренные, поэтому на них можно сразу ответить действием."
    ),
    response_description="Список входящих лайков, ожидающих ответа.",
    responses={
        200: {"description": "Список входящих лайков успешно получен."},
        401: {"description": "Пользователь не авторизован."},
    },
)
async def list_incoming_likes(
    user_id: CurrentUserId,
    usecase: FromDishka[ListIncomingLikesUsecase],
) -> list[IncomingLikeReadSchema]:
    result = await usecase.execute(ListIncomingLikesInput(user_id=user_id.value))
    return [
        IncomingLikeReadSchema(
            liked_by_user_id=like.liked_by_user_id,
            first_name=like.first_name,
            second_name=like.second_name,
            age=like.age,
            city=like.city,
            description=like.description,
            photo_file_keys=like.photo_file_keys,
            created_at=like.created_at,
        )
        for like in result
    ]


@router.get(
    "/audit",
    status_code=status.HTTP_200_OK,
    tags=["Взаимодействия"],
    summary="Получить историю ключевых событий",
    description=(
        "Возвращает историю ключевых событий для текущего пользователя: входящие лайки, мэтчи, "
        "блокировки, разблокировки и жалобы. Список отсортирован по убыванию времени события."
    ),
    response_description="Список ключевых событий в истории пользователя.",
    responses={
        200: {"description": "История событий успешно получена."},
        401: {"description": "Пользователь не авторизован."},
    },
)
async def list_audit_events(
    user_id: CurrentUserId,
    query_handler: FromDishka[ListAuditEventsQueryHandlerInterface],
) -> list[AuditEventReadSchema]:
    result = await query_handler.execute(ListAuditEventsInput(user_id=user_id.value))
    return [
        AuditEventReadSchema(
            event_type=event.event_type,
            title=event.title,
            description=event.description,
            created_at=event.created_at,
        )
        for event in result
    ]


@router.post(
    "/dislikes",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Взаимодействия"],
    summary="Поставить дизлайк пользователю",
    description=(
        "Фиксирует дизлайк текущего пользователя. Дизлайк доступен только для пользователей, "
        "которые ранее были показаны в ленте рекомендаций. Забаненный пользователь не может "
        "ставить дизлайки."
    ),
    responses={
        204: {"description": "Дизлайк успешно сохранён."},
        401: {"description": "Пользователь не авторизован."},
        403: {"description": "Пользователь ограничен или действие недоступно."},
        404: {"description": "Целевой пользователь не найден."},
        422: {"description": "Некорректные входные данные."},
    },
)
async def dislike_user(
    body: InteractionTargetSchema,
    user_id: CurrentUserId,
    usecase: FromDishka[DislikeUserUsecase],
) -> Response:
    await usecase.execute(
        DislikeUserInput(
            actor_user_id=user_id.value,
            target_user_id=body.target_user_id,
        )
    )
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post(
    "/blocks",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Безопасность"],
    summary="Заблокировать пользователя",
    description=(
        "Создаёт блокировку на выбранного пользователя. Если между пользователями уже есть чат, "
        "он переходит в статус `BLOCKED`, и отправка новых сообщений становится недоступной. "
        "Забаненный пользователь не может блокировать других пользователей."
    ),
    responses={
        204: {"description": "Пользователь успешно заблокирован."},
        401: {"description": "Пользователь не авторизован."},
        403: {"description": "Пользователь ограничен или действие недоступно."},
        404: {"description": "Целевой пользователь не найден."},
        422: {"description": "Некорректные входные данные."},
    },
)
async def block_user(
    body: InteractionTargetSchema,
    user_id: CurrentUserId,
    usecase: FromDishka[BlockUserUsecase],
) -> Response:
    await usecase.execute(
        BlockUserInput(
            actor_user_id=user_id.value,
            target_user_id=body.target_user_id,
        )
    )
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post(
    "/unblocks",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Безопасность"],
    summary="Разблокировать пользователя",
    description=(
        "Удаляет ранее установленный блок. Если чат был закрыт только из-за этого блока "
        "и встречной блокировки нет, чат снова станет доступен для переписки. "
        "Забаненный пользователь не может разблокировать других пользователей."
    ),
    responses={
        204: {"description": "Пользователь успешно разблокирован."},
        401: {"description": "Пользователь не авторизован."},
        403: {"description": "Пользователь ограничен или действие недоступно."},
        404: {"description": "Целевой пользователь не найден."},
        422: {"description": "Некорректные входные данные."},
    },
)
async def unblock_user(
    body: InteractionTargetSchema,
    user_id: CurrentUserId,
    usecase: FromDishka[UnblockUserUsecase],
) -> Response:
    await usecase.execute(
        UnblockUserInput(
            actor_user_id=user_id.value,
            target_user_id=body.target_user_id,
        )
    )
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post(
    "/reports",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Безопасность"],
    summary="Пожаловаться на пользователя",
    description=(
        "Сохраняет жалобу на пользователя. При накоплении порога жалоб на пользователя "
        "могут быть наложены ограничения на его дальнейшие действия. Забаненный пользователь "
        "не может отправлять жалобы."
    ),
    responses={
        204: {"description": "Жалоба успешно сохранена."},
        401: {"description": "Пользователь не авторизован."},
        403: {"description": "Пользователь ограничен или действие недоступно."},
        404: {"description": "Целевой пользователь не найден."},
        422: {"description": "Некорректные входные данные."},
    },
)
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


@router.get(
    "/matches",
    status_code=status.HTTP_200_OK,
    tags=["Взаимодействия"],
    summary="Получить список мэтчей",
    description=(
        "Возвращает пользователей, с которыми произошёл взаимный лайк. "
        "Для каждого мэтча отдаются базовые данные собеседника."
    ),
    response_description="Список мэтчей текущего пользователя.",
    responses={
        200: {"description": "Список мэтчей успешно получен."},
        401: {"description": "Пользователь не авторизован."},
    },
)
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
