from typing import TYPE_CHECKING, Protocol

if TYPE_CHECKING:
    from src.domain.recommendation.entities.viewed_profile import ViewedProfile
    from src.domain.user.value_objects.user_id import UserId


class ViewedProfileRepository(Protocol):
    async def add_many(self, profiles: list["ViewedProfile"]) -> None: ...

    async def get_viewed_in_bank_ids(self, user_id: "UserId") -> set[str]: ...
