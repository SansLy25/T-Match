from uuid6 import uuid7

from src.domain.interaction.entities.match import Match
from src.domain.user.value_objects.user_id import UserId
from src.infrastructure.persistence.postgres.models.match import MatchModel


def match_model_to_entity(model: MatchModel) -> Match:
    return Match(
        id=model.id,
        first_user_id=UserId(model.first_user_id),
        second_user_id=UserId(model.second_user_id),
        created_at=model.created_at,
        updated_at=model.updated_at,
    )


def match_entity_to_model(entity: Match) -> MatchModel:
    return MatchModel(
        id=entity.id or uuid7(),
        first_user_id=entity.first_user_id.value,
        second_user_id=entity.second_user_id.value,
        created_at=entity.created_at,
        updated_at=entity.updated_at,
    )
