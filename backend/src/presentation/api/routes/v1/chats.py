from typing import Annotated
from dishka.integrations.fastapi import DishkaRoute, FromDishka
from fastapi import APIRouter, Path, Response, status
from uuid import UUID

from src.application.commands.chat.delete_chat.dto import DeleteChatInput
from src.application.commands.chat.delete_chat.handler import DeleteChatUsecase
from src.application.commands.chat.send_message.dto import SendChatMessageInput
from src.application.commands.chat.send_message.handler import SendChatMessageUsecase
from src.application.queries.chat.get_chat.dto import GetChatInput
from src.application.queries.chat.get_chat.interface import GetChatQueryHandlerInterface
from src.application.queries.chat.list_chats.dto import ListChatsInput
from src.application.queries.chat.list_chats.interface import ListChatsQueryHandlerInterface
from src.presentation.api.dependencies.security import CurrentUserId
from src.presentation.api.schemas.chat import (
    ChatCounterpartSchema,
    ChatReadSchema,
    ChatMessageReadSchema,
    ChatSummaryReadSchema,
    SendChatMessageSchema,
    SentChatMessageSchema,
)

router = APIRouter(prefix="/chats", tags=["Чаты"], route_class=DishkaRoute)


@router.get(
    "",
    status_code=status.HTTP_200_OK,
    summary="Получить список чатов",
    description=(
        "Возвращает все чаты текущего пользователя. Чат всегда содержит только двух участников. "
        "Даже если пользователь ограничен по жалобам, он всё равно может читать список чатов."
    ),
    response_description="Список чатов текущего пользователя.",
    responses={
        200: {"description": "Список чатов успешно получен."},
        401: {"description": "Пользователь не авторизован."},
    },
)
async def list_chats(
    user_id: CurrentUserId,
    query_handler: FromDishka[ListChatsQueryHandlerInterface],
) -> list[ChatSummaryReadSchema]:
    result = await query_handler.execute(ListChatsInput(user_id=user_id.value))
    return [
        ChatSummaryReadSchema(
            chat_id=chat.chat_id,
            status=chat.status,
            counterpart=ChatCounterpartSchema(
                user_id=chat.counterpart_user_id,
                first_name=chat.counterpart_first_name,
                second_name=chat.counterpart_second_name,
                photo_file_keys=chat.counterpart_photo_file_keys,
            ),
            created_at=chat.created_at,
            updated_at=chat.updated_at,
        )
        for chat in result
    ]


@router.get(
    "/{chat_id}",
    status_code=status.HTTP_200_OK,
    summary="Получить чат по идентификатору",
    description=(
        "Возвращает состояние чата, собеседника и сообщения. Сообщения доступны только "
        "участникам чата. В закрытом (`BLOCKED`) чате чтение доступно, но запись запрещена."
    ),
    response_description="Полное состояние чата с сообщениями.",
    responses={
        200: {"description": "Чат успешно получен."},
        401: {"description": "Пользователь не авторизован."},
        403: {"description": "Пользователь не состоит в этом чате."},
        404: {"description": "Чат не найден."},
    },
)
async def get_chat(
    chat_id: Annotated[UUID, Path(description="Идентификатор чата.")],
    user_id: CurrentUserId,
    query_handler: FromDishka[GetChatQueryHandlerInterface],
) -> ChatReadSchema:
    result = await query_handler.execute(GetChatInput(chat_id=chat_id, user_id=user_id.value))
    return ChatReadSchema(
        chat_id=result.chat_id,
        status=result.status,
        counterpart=ChatCounterpartSchema(
            user_id=result.counterpart_user_id,
            first_name=result.counterpart_first_name,
            second_name=result.counterpart_second_name,
            photo_file_keys=result.counterpart_photo_file_keys,
        ),
        messages=[
            ChatMessageReadSchema(
                message_id=message.message_id,
                sender_user_id=message.sender_user_id,
                created_at=message.created_at,
                text=message.text,
            )
            for message in result.messages
        ],
        created_at=result.created_at,
        updated_at=result.updated_at,
    )


@router.post(
    "/{chat_id}/messages",
    status_code=status.HTTP_201_CREATED,
    summary="Отправить сообщение в чат",
    description=(
        "Создаёт новое сообщение в чате. Писать можно только в существующий чат, "
        "созданный после мэтча. В чат со статусом `BLOCKED` отправка сообщений запрещена. "
        "Забаненный пользователь не может отправлять сообщения, но может читать чат."
    ),
    response_description="Идентификатор и время создания отправленного сообщения.",
    responses={
        201: {"description": "Сообщение успешно отправлено."},
        401: {"description": "Пользователь не авторизован."},
        403: {"description": "Писать в этот чат нельзя."},
        404: {"description": "Чат не найден."},
        422: {"description": "Некорректные входные данные."},
    },
)
async def send_message(
    chat_id: Annotated[UUID, Path(description="Идентификатор чата.")],
    body: SendChatMessageSchema,
    user_id: CurrentUserId,
    usecase: FromDishka[SendChatMessageUsecase],
) -> SentChatMessageSchema:
    result = await usecase.execute(
        SendChatMessageInput(
            chat_id=chat_id,
            sender_user_id=user_id.value,
            text=body.text,
        )
    )
    return SentChatMessageSchema(
        message_id=result.message_id,
        created_at=result.created_at,
    )


@router.delete(
    "/{chat_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Удалить чат",
    description=(
        "Удаляет чат. Действие доступно только участнику чата. Пользователь, ограниченный "
        "по жалобам, не может удалять чаты. Забаненный пользователь не может удалить чат."
    ),
    responses={
        204: {"description": "Чат успешно удалён."},
        401: {"description": "Пользователь не авторизован."},
        403: {"description": "Удаление недоступно для этого пользователя."},
        404: {"description": "Чат не найден."},
    },
)
async def delete_chat(
    chat_id: Annotated[UUID, Path(description="Идентификатор чата.")],
    user_id: CurrentUserId,
    usecase: FromDishka[DeleteChatUsecase],
) -> Response:
    await usecase.execute(DeleteChatInput(chat_id=chat_id, user_id=user_id.value))
    return Response(status_code=status.HTTP_204_NO_CONTENT)
