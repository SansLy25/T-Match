from src.application.commands.interaction.common import BaseActionUseCase
from src.application.commands.interaction.unblock_user.dto import UnblockUserInput
from src.domain.interaction.services import UnblockActionService
from src.domain.user.value_objects.user_id import UserId


class UnblockUserUsecase(BaseActionUseCase):
    def __init__(self, *, unblock_action_service: UnblockActionService, **kwargs) -> None:
        super().__init__(**kwargs)
        self._unblock_action_service = unblock_action_service

    async def execute(self, dto: UnblockUserInput) -> None:
        actor_user_id = UserId(dto.actor_user_id)
        target_user_id = UserId(dto.target_user_id)

        async with self._uow:
            await self._prepare_action_context(
                actor_user_id=actor_user_id,
                target_user_id=target_user_id,
            )
            changed = await self._unblock_action_service.execute(
                user_actions=self._uow.user_actions,
                chats=self._uow.chats,
                actor_user_id=actor_user_id,
                target_user_id=target_user_id,
            )
            if changed:
                await self._uow.commit()
