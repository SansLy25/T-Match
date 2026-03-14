from typing import Protocol

from src.domain.user.entities.user import User
from src.domain.user.value_objects.user_id import UserId


class UserRepository(Protocol):
    async def add(self, user: User) -> None:
        pass

    async def get_by_id(self, user_id: UserId) -> User | None:
        pass

    async def get_by_email(self, email: str) -> User | None:
        pass

    async def update(self, user: User) -> None:
        pass

    async def get_by_in_bank_ids(self, in_bank_ids: list[str]) -> list["User"]:
        ...
