from src.application.commands.user.update_profile.dto import UpdateProfileInput, UpdateProfileOutput
from src.application.interfaces.uow import UnitOfWork
from src.domain.user.exceptions import UserNotFoundError


class UpdateProfileUsecase:
    def __init__(self, uow: UnitOfWork) -> None:
        self._uow = uow

    async def execute(self, dto: UpdateProfileInput) -> UpdateProfileOutput:
        async with self._uow as uow:
            user = await uow.users.get_by_id(dto.user_id)
            if not user:
                msg = f"User with id {dto.user_id} not found"
                raise UserNotFoundError(msg)

            user.update_profile(
                description=dto.description,
                photo_file_keys=dto.photo_file_keys,
            )
            if dto.update_android_push_token:
                user.update_android_push_token(dto.android_push_token)

            await uow.users.update(user)
            await uow.commit()

        return UpdateProfileOutput(
            user_id=str(user.id.value),
            description=user.description,
            photo_file_keys=user.photo_file_keys,
        )
