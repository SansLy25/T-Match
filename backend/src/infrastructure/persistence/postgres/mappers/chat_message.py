from uuid6 import uuid7

from src.domain.chat.entities.message import ChatMessage
from src.domain.user.value_objects.user_id import UserId
from src.infrastructure.persistence.postgres.models.chat_message import ChatMessageModel


def chat_message_model_to_entity(model: ChatMessageModel) -> ChatMessage:
    return ChatMessage(
        id=model.id,
        chat_id=model.chat_id,
        sender_user_id=UserId(model.sender_user_id),
        cipher_text=model.cipher_text,
        created_at=model.created_at,
        updated_at=model.updated_at,
    )


def chat_message_entity_to_model(entity: ChatMessage) -> ChatMessageModel:
    return ChatMessageModel(
        id=entity.id or uuid7(),
        chat_id=entity.chat_id,
        sender_user_id=entity.sender_user_id.value,
        cipher_text=entity.cipher_text,
        created_at=entity.created_at,
        updated_at=entity.updated_at,
    )
