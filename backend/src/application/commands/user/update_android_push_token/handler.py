from src.application.commands.user.update_android_push_token.dto import UpdateAndroidPushTokenInput
from src.application.interfaces.uow import UnitOfWork
from src.domain.user.exceptions import UserNotFoundError
from src.domain.user.value_objects.user_id import UserId


class UpdateAndroidPushTokenUsecase:
    def __init__(self, uow: UnitOfWork) -> None:
        self._uow = uow

    async def execute(self, dto: UpdateAndroidPushTokenInput) -> None:
        async with self._uow as uow:
            user = await uow.users.get_by_id(UserId(dto.user_id))
            if user is None:
                msg = f"User with id {dto.user_id} not found"
                raise UserNotFoundError(msg)

            user.update_android_push_token(dto.android_push_token)
            await uow.users.update(user)
            await uow.commit()
