from src.application.interfaces.push_notification_service import PushNotificationService
from src.application.interfaces.uow import UnitOfWork
from src.domain.chat.entities.chat import Chat
from src.domain.chat.enums import ChatStatus
from src.domain.interaction.entities.match import Match
from src.domain.interaction.entities.user_action import UserAction
from src.domain.interaction.enums import UserActionType
from src.domain.interaction.services import InteractionPolicyService, ReportSafetyService
from src.domain.user.exceptions import UserNotFoundError
from src.domain.user.value_objects.user_id import UserId


class InteractionActionExecutor:
    def __init__(
        self,
        *,
        uow: UnitOfWork,
        interaction_policy: InteractionPolicyService,
        report_safety: ReportSafetyService,
        push_notification_service: PushNotificationService,
        restriction_threshold: int,
        restriction_window_minutes: int,
    ) -> None:
        self._uow = uow
        self._interaction_policy = interaction_policy
        self._report_safety = report_safety
        self._push_notification_service = push_notification_service
        self._restriction_threshold = restriction_threshold
        self._restriction_window_minutes = restriction_window_minutes

    async def execute(
        self,
        *,
        actor_user_id: UserId,
        target_user_id: UserId,
        action_type: UserActionType,
    ) -> tuple[Match | None, Chat | None]:
        created_match: Match | None = None
        chat: Chat | None = None
        actor = None
        target = None

        async with self._uow as uow:
            actor = await uow.users.get_by_id(actor_user_id)
            if actor is None:
                raise UserNotFoundError("User not found")

            target = await uow.users.get_by_id(target_user_id)
            if target is None:
                raise UserNotFoundError("Target user not found")

            seen_in_bank_ids = await uow.viewed_profiles.get_viewed_in_bank_ids(actor_user_id)
            self._interaction_policy.ensure_target_was_seen(
                target_in_bank_id=target.in_bank_id,
                seen_in_bank_ids=seen_in_bank_ids,
            )

            await self._report_safety.ensure_user_is_not_banned_by_reports(
                user_reports=uow.user_reports,
                target_user_id=actor_user_id,
                threshold=self._restriction_threshold,
                window_minutes=self._restriction_window_minutes,
            )

            existing_action = await uow.user_actions.get_by_users(
                actor_user_id=actor_user_id,
                target_user_id=target_user_id,
            )
            if existing_action is not None and existing_action.action_type == action_type:
                return None, None

            action = UserAction.create(
                actor_user_id=actor_user_id,
                target_user_id=target_user_id,
                action_type=action_type,
            )
            await uow.user_actions.upsert(action)

            if action_type == UserActionType.LIKE:
                reciprocal_action = await uow.user_actions.get_by_users(
                    actor_user_id=target_user_id,
                    target_user_id=actor_user_id,
                )
                if reciprocal_action is not None and reciprocal_action.action_type == UserActionType.LIKE:
                    existing_match = await uow.matches.get_by_users(
                        first_user_id=actor_user_id,
                        second_user_id=target_user_id,
                    )
                    if existing_match is None:
                        created_match = Match.create(
                            first_user_id=actor_user_id,
                            second_user_id=target_user_id,
                        )
                        await uow.matches.add(created_match)
                    chat = await uow.chats.get_by_users(
                        first_user_id=actor_user_id,
                        second_user_id=target_user_id,
                    )
                    if chat is None:
                        chat = Chat.create(
                            first_user_id=actor_user_id,
                            second_user_id=target_user_id,
                        )
                        await uow.chats.add(chat)
            elif action_type == UserActionType.BLOCK:
                chat = await uow.chats.get_by_users(
                    first_user_id=actor_user_id,
                    second_user_id=target_user_id,
                )
                if chat is not None and chat.status == ChatStatus.OPEN:
                    chat.block(actor_user_id)
                    await uow.chats.update(chat)

            await uow.commit()

        if created_match is not None and chat is not None and actor is not None and target is not None:
            await self._push_notification_service.send_chat_created_notification(
                recipient=actor,
                matched_user=target,
                chat_id=chat.id,
            )
            await self._push_notification_service.send_chat_created_notification(
                recipient=target,
                matched_user=actor,
                chat_id=chat.id,
            )

        return created_match, chat
