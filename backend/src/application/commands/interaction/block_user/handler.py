from src.application.commands.interaction.block_user.dto import BlockUserInput
from src.application.commands.interaction.common import BaseActionUseCase
from src.domain.interaction.services import BlockActionService
from src.domain.user.value_objects.user_id import UserId


class BlockUserUsecase(BaseActionUseCase):
    def __init__(self, *, block_action_service: BlockActionService, **kwargs) -> None:
        super().__init__(**kwargs)
        self._block_action_service = block_action_service

    async def execute(self, dto: BlockUserInput) -> None:
        actor_user_id = UserId(dto.actor_user_id)
        target_user_id = UserId(dto.target_user_id)

        async with self._uow:
            await self._prepare_action_context(
                actor_user_id=actor_user_id,
                target_user_id=target_user_id,
            )
            changed = await self._block_action_service.execute(
                user_actions=self._uow.user_actions,
                chats=self._uow.chats,
                actor_user_id=actor_user_id,
                target_user_id=target_user_id,
            )
            if changed:
                await self._uow.commit()
