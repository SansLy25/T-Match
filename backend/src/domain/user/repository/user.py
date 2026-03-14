from typing import Protocol
from uuid import UUID

from src.domain.user.entities.user import User
from src.domain.user.value_objects.user_id import UserId


class UserRepository(Protocol):
    async def add(self, user: User) -> None:
        pass

    async def get_by_id(self, user_id: UserId) -> User | None:
        pass

    async def get_by_ids(self, user_ids: list[UUID]) -> list[User]:
        ...

    async def get_by_email(self, email: str) -> User | None:
        pass

    async def get_by_emails(self, emails: list[str]) -> list[User]:
        ...

    async def update(self, user: User) -> None:
        pass

    async def add_many(self, users: list[User]) -> None:
        ...

    async def get_by_in_bank_ids(self, in_bank_ids: list[str]) -> list["User"]:
        ...

    async def get_recommendation_fallback_candidates(
        self,
        *,
        current_user_id: UserId,
        viewed_in_bank_ids: set[str],
    ) -> list[User]:
        ...

    async def count(self) -> int:
        ...
