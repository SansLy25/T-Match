from dataclasses import dataclass, field
from typing import TYPE_CHECKING
from uuid import UUID

from src.domain.common.base import BaseEntity
from src.domain.interaction.exceptions import InvalidMatchError

if TYPE_CHECKING:
    from src.domain.user.value_objects.user_id import UserId


@dataclass(kw_only=True)
class Match(BaseEntity):
    id: UUID | None = field(default=None)
    first_user_id: "UserId"
    second_user_id: "UserId"

    def __post_init__(self) -> None:
        if self.first_user_id == self.second_user_id:
            msg = "Match requires two different users"
            raise InvalidMatchError(msg)

    @classmethod
    def create(cls, *, first_user_id: "UserId", second_user_id: "UserId") -> "Match":
        ordered_user_ids = sorted([first_user_id, second_user_id], key=lambda user_id: str(user_id.value))
        return cls(
            first_user_id=ordered_user_ids[0],
            second_user_id=ordered_user_ids[1],
        )
