from src.application.commands.interaction.common import BaseActionUseCase
from src.application.commands.interaction.like_user.dto import LikeUserInput, LikeUserOutput
from src.application.interfaces.ml_service import EventType, MLService
from src.application.interfaces.push_notification_service import PushNotificationService
from src.domain.interaction.services import AuditEventService, LikeActionService
from src.domain.user.entities.user import User
from src.domain.user.value_objects.user_id import UserId


class LikeUserUsecase(BaseActionUseCase):
    def __init__(
        self,
        *,
        audit_event_service: AuditEventService,
        like_action_service: LikeActionService,
        ml_service: MLService,
        push_notification_service: PushNotificationService,
        **kwargs,
    ) -> None:
        super().__init__(ml_service=ml_service, **kwargs)
        self._audit_event_service = audit_event_service
        self._like_action_service = like_action_service
        self._push_notification_service = push_notification_service

    async def execute(self, dto: LikeUserInput) -> LikeUserOutput:
        actor_user_id = UserId(dto.actor_user_id)
        target_user_id = UserId(dto.target_user_id)

        async with self._uow:
            context = await self._prepare_action_context(
                actor_user_id=actor_user_id,
                target_user_id=target_user_id,
            )
            result = await self._like_action_service.execute(
                user_actions=self._uow.user_actions,
                matches=self._uow.matches,
                chats=self._uow.chats,
                actor_user_id=actor_user_id,
                target_user_id=target_user_id,
            )
            actor_name = f"{context.actor.first_name} {context.actor.second_name}"
            target_name = f"{context.target.first_name} {context.target.second_name}"
            if result.created_match is not None:
                await self._uow.audit_events.add(
                    self._audit_event_service.build_match_event(
                        owner_user_id=actor_user_id,
                        other_user_name=target_name,
                    )
                )
                await self._uow.audit_events.add(
                    self._audit_event_service.build_match_event(
                        owner_user_id=target_user_id,
                        other_user_name=actor_name,
                    )
                )
            elif result.action_changed:
                await self._uow.audit_events.add(
                    self._audit_event_service.build_like_received_event(
                        owner_user_id=target_user_id,
                        actor_name=actor_name,
                    )
                )
            if result.action_changed:
                await self._uow.commit()

        actor: User = context.actor
        target: User = context.target

        if result.action_changed:
            await self._ml_service.send_event(
                EventType.LIKE,
                actor.in_bank_id,
                target.in_bank_id,
            )

        if result.created_match is not None and result.chat is not None:
            if result.chat.id is None:
                raise RuntimeError("Chat id was not assigned")

            await self._push_notification_service.send_match_notification(
                recipient=target,
                matched_user=actor,
                chat_id=result.chat.id,
                user_id=actor.id.value,
            )
        elif result.action_changed:
            await self._push_notification_service.send_like_notification(
                recipient=target,
                liked_by_user=actor,
                user_id=actor.id.value,
            )

        return LikeUserOutput(
            is_match=result.created_match is not None,
            match_id=getattr(result.created_match, "id", None),
            matched_user_id=dto.target_user_id if result.created_match is not None else None,
            chat_id=getattr(result.chat, "id", None) if result.created_match is not None else None,
        )
