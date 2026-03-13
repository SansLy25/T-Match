from typing import Protocol

from src.application.queries.user.get_profile.dto import GetProfileInput, GetProfileOutput


class GetProfileQueryHandlerInterface(Protocol):
    async def execute(self, dto: GetProfileInput) -> GetProfileOutput:
        ...
