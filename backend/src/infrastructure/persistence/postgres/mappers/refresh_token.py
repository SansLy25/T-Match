from uuid6 import uuid7

from src.domain.user.entities.refresh_token import RefreshToken
from src.domain.user.value_objects.user_id import UserId
from src.infrastructure.persistence.postgres.models.refresh_token import RefreshTokenModel


def refresh_token_model_to_entity(model: RefreshTokenModel) -> RefreshToken:
    return RefreshToken(
        id=model.id,
        user_id=UserId(value=model.user_id),
        token_hash=model.token_hash,
        expires_at=model.expires_at,
        is_revoked=model.is_revoked,
        created_at=model.created_at,
        updated_at=model.updated_at,
    )


def refresh_token_entity_to_model(entity: RefreshToken) -> RefreshTokenModel:
    token_id = uuid7() if entity.id is None else entity.id
    return RefreshTokenModel(
        id=token_id,
        user_id=entity.user_id.value,
        token_hash=entity.token_hash,
        expires_at=entity.expires_at,
        is_revoked=entity.is_revoked,
        created_at=entity.created_at,
        updated_at=entity.updated_at,
    )
