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
        gender=model.gender,
        in_bank_id=model.in_bank_id,
        email=model.email,
        public_key=model.public_key,
        age=model.age,
        city=model.city,
        description=model.description,
        photo_file_keys=model.photo_file_keys,
        android_push_token=model.android_push_token,
        hashed_password=HashedString(value=model.password_hash),
        created_at=model.created_at,
        updated_at=model.updated_at,
    )


def user_entity_to_model(entity: User) -> UserModel:
    user_id = entity.id.value if entity.id else uuid7()
    return UserModel(
        id=user_id,
        first_name=entity.first_name,
        second_name=entity.second_name,
        gender=entity.gender,
        in_bank_id=entity.in_bank_id,
        email=entity.email,
        public_key=entity.public_key,
        age=entity.age,
        city=entity.city,
        description=entity.description,
        photo_file_keys=entity.photo_file_keys,
        android_push_token=entity.android_push_token,
        password_hash=entity.hashed_password.value,
        created_at=entity.created_at,
        updated_at=entity.updated_at,
    )
