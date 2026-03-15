from uuid6 import uuid7

from src.domain.chat.entities.chat import Chat
from src.domain.user.value_objects.user_id import UserId
from src.infrastructure.persistence.postgres.models.chat import ChatModel


def chat_model_to_entity(model: ChatModel) -> Chat:
    return Chat(
        id=model.id,
        first_user_id=UserId(model.first_user_id),
        second_user_id=UserId(model.second_user_id),
        status=model.status,
        blocked_by_user_id=UserId(model.blocked_by_user_id) if model.blocked_by_user_id else None,
        created_at=model.created_at,
        updated_at=model.updated_at,
    )


def chat_entity_to_model(entity: Chat) -> ChatModel:
    return ChatModel(
        id=entity.id or uuid7(),
        first_user_id=entity.first_user_id.value,
        second_user_id=entity.second_user_id.value,
        status=entity.status,
        blocked_by_user_id=entity.blocked_by_user_id.value if entity.blocked_by_user_id else None,
        created_at=entity.created_at,
        updated_at=entity.updated_at,
    )
