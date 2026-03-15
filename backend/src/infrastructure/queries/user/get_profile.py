from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.queries.user.get_profile.dto import GetProfileInput, GetProfileOutput
from typing import override

from src.application.queries.user.get_profile.interface import GetProfileQueryHandlerInterface
from src.domain.user.exceptions import UserNotFoundError
from src.infrastructure.persistence.postgres.models.user import UserModel


class SqlAlchemyGetProfileQueryHandler(GetProfileQueryHandlerInterface):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    @override
    async def execute(self, dto: GetProfileInput) -> GetProfileOutput:
        stmt = select(UserModel).where(UserModel.id == dto.user_id.value)
        user_model = await self._session.scalar(stmt)

        if user_model is None:
            msg = "User not found"
            raise UserNotFoundError(msg)

        return GetProfileOutput(
            city=user_model.city,
            age=user_model.age,
            user_id=user_model.id,
            first_name=user_model.first_name,
            second_name=user_model.second_name,
            email=user_model.email,
            public_key=user_model.public_key,
            description=user_model.description,
            photo_file_keys=user_model.photo_file_keys,
            ready_to_give=bool(user_model.description and user_model.photo_file_keys),
        )
