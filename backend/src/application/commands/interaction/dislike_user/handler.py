from src.application.commands.interaction.common import BaseActionUseCase
from src.application.commands.interaction.dislike_user.dto import DislikeUserInput
from src.application.interfaces.ml_service import EventType, MLService
from src.domain.interaction.services import DislikeActionService
from src.domain.user.value_objects.user_id import UserId


class DislikeUserUsecase(BaseActionUseCase):
    def __init__(self, *, dislike_action_service: DislikeActionService, ml_service: MLService, **kwargs) -> None:
        super().__init__(ml_service=ml_service, **kwargs)
        self._dislike_action_service = dislike_action_service

    async def execute(self, dto: DislikeUserInput) -> None:
        actor_user_id = UserId(dto.actor_user_id)
        target_user_id = UserId(dto.target_user_id)

        async with self._uow:
            context = await self._prepare_action_context(
                actor_user_id=actor_user_id,
                target_user_id=target_user_id,
            )
            changed = await self._dislike_action_service.execute(
                user_actions=self._uow.user_actions,
                actor_user_id=actor_user_id,
                target_user_id=target_user_id,
            )
            if changed:
                await self._uow.commit()
                await self._ml_service.send_event(
                    EventType.DISLIKE,
                    context.actor.in_bank_id,
                    context.target.in_bank_id,
                )
