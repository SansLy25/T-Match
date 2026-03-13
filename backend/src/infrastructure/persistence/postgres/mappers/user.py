from uuid6 import uuid7

from src.domain.common.value_objects.hashed_string import HashedString
from src.domain.user.entities.user import User
from src.domain.user.value_objects.user_id import UserId
from src.infrastructure.persistence.postgres.models.user import UserModel


def user_model_to_entity(model: UserModel) -> User:
    return User(
        id=UserId(value=model.id),
        first_name=model.first_name,
        second_name=model.second_name,
        email=model.email,
        avatar_file_key=model.avatar_file_key,
        hashed_password=HashedString(value=model.password_hash),
        created_at=model.created_at,
        updated_at=model.updated_at,
    )


def user_entity_to_model(entity: User) -> UserModel:
    user_id = entity.id.value if entity.id else uuid7()
    model = UserModel(
        id=user_id,
        first_name=entity.first_name,
        second_name=entity.second_name,
        email=entity.email,
        avatar_file_key=entity.avatar_file_key,
        password_hash=entity.hashed_password.value,
        created_at=entity.created_at,
        updated_at=entity.updated_at,
    )
    return model
