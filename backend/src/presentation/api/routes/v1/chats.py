from dishka.integrations.fastapi import DishkaRoute, FromDishka
from fastapi import APIRouter, Response, status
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

router = APIRouter(prefix="/chats", tags=["Chats"], route_class=DishkaRoute)


@router.get("", status_code=status.HTTP_200_OK)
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
                public_key=chat.counterpart_public_key,
            ),
            created_at=chat.created_at,
            updated_at=chat.updated_at,
        )
        for chat in result
    ]


@router.get("/{chat_id}", status_code=status.HTTP_200_OK)
async def get_chat(
    chat_id: UUID,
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
            public_key=result.counterpart_public_key,
        ),
        messages=[
            ChatMessageReadSchema(
                message_id=message.message_id,
                sender_user_id=message.sender_user_id,
                created_at=message.created_at,
                cipher_text=message.cipher_text,
            )
            for message in result.messages
        ],
        created_at=result.created_at,
        updated_at=result.updated_at,
    )


@router.post("/{chat_id}/messages", status_code=status.HTTP_201_CREATED)
async def send_message(
    chat_id: UUID,
    body: SendChatMessageSchema,
    user_id: CurrentUserId,
    usecase: FromDishka[SendChatMessageUsecase],
) -> SentChatMessageSchema:
    result = await usecase.execute(
        SendChatMessageInput(
            chat_id=chat_id,
            sender_user_id=user_id.value,
            cipher_text=body.cipher_text,
        )
    )
    return SentChatMessageSchema(
        message_id=result.message_id,
        created_at=result.created_at,
    )


@router.delete("/{chat_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_chat(
    chat_id: UUID,
    user_id: CurrentUserId,
    usecase: FromDishka[DeleteChatUsecase],
) -> Response:
    await usecase.execute(DeleteChatInput(chat_id=chat_id, user_id=user_id.value))
    return Response(status_code=status.HTTP_204_NO_CONTENT)
