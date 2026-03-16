from src.application.commands.interaction.common import BaseActionUseCase
from src.application.commands.interaction.unblock_user.dto import UnblockUserInput
from src.application.interfaces.ml_service import EventType, MLService
from src.domain.interaction.services import AuditEventService, UnblockActionService
from src.domain.user.value_objects.user_id import UserId


class UnblockUserUsecase(BaseActionUseCase):
    def __init__(
        self,
        *,
        audit_event_service: AuditEventService,
        unblock_action_service: UnblockActionService,
        ml_service: MLService,
        **kwargs,
    ) -> None:
        super().__init__(ml_service=ml_service, **kwargs)
        self._audit_event_service = audit_event_service
        self._unblock_action_service = unblock_action_service

    async def execute(self, dto: UnblockUserInput) -> None:
        actor_user_id = UserId(dto.actor_user_id)
        target_user_id = UserId(dto.target_user_id)

        async with self._uow:
            context = await self._prepare_action_context(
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
                await self._uow.audit_events.add(
                    self._audit_event_service.build_unblock_event(
                        owner_user_id=actor_user_id,
                        target_name=f"{context.target.first_name} {context.target.second_name}",
                    )
                )
                await self._uow.commit()
                await self._ml_service.send_event(
                    EventType.UNBLOCK,
                    context.actor.in_bank_id,
                    context.target.in_bank_id,
                )
