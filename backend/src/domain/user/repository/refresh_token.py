from typing import Protocol

from src.domain.user.entities.refresh_token import RefreshToken


class RefreshTokenRepository(Protocol):
    async def add(self, token: RefreshToken) -> None:
        ...

    async def get_by_token_hash(self, token_hash: str) -> RefreshToken | None:
        ...

    async def update(self, token: RefreshToken) -> None:
        ...
