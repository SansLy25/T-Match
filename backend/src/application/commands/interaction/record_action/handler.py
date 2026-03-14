from datetime import UTC, datetime, timedelta

from src.application.commands.interaction.record_action.dto import RecordUserActionInput
from src.application.interfaces.uow import UnitOfWork
from src.domain.interaction.entities.user_action import UserAction
from src.domain.interaction.enums import UserActionType
from src.domain.interaction.services import InteractionPolicyService
from src.domain.user.exceptions import UserNotFoundError
from src.domain.user.value_objects.user_id import UserId


class RecordUserActionUsecase:
    def __init__(
        self,
        uow: UnitOfWork,
        interaction_policy: InteractionPolicyService,
        restriction_threshold: int,
        restriction_window_hours: int,
    ) -> None:
        self._uow = uow
        self._interaction_policy = interaction_policy
        self._restriction_threshold = restriction_threshold
        self._restriction_window_hours = restriction_window_hours

    async def execute(self, dto: RecordUserActionInput) -> None:
        actor_user_id = UserId(dto.actor_user_id)
        target_user_id = UserId(dto.target_user_id)

        async with self._uow as uow:
            actor = await uow.users.get_by_id(actor_user_id)
            if actor is None:
                msg = "User not found"
                raise UserNotFoundError(msg)

            target = await uow.users.get_by_id(target_user_id)
            if target is None:
                msg = "Target user not found"
                raise UserNotFoundError(msg)

            seen_in_bank_ids = await uow.viewed_profiles.get_viewed_in_bank_ids(actor_user_id)
            self._interaction_policy.ensure_target_was_seen(
                target_in_bank_id=target.in_bank_id,
                seen_in_bank_ids=seen_in_bank_ids,
            )

            reports_count = await uow.user_reports.count_distinct_reporters_for_target_since(
                target_user_id=actor_user_id,
                since=datetime.now(UTC) - timedelta(hours=self._restriction_window_hours),
            )
            self._interaction_policy.ensure_user_can_interact(
                unique_reporters_count=reports_count,
                threshold=self._restriction_threshold,
            )

            existing_action = await uow.user_actions.get_by_users(
                actor_user_id=actor_user_id,
                target_user_id=target_user_id,
            )
            requested_action_type = UserActionType(dto.action_type)
            if existing_action is not None and existing_action.action_type == requested_action_type:
                return

            action = UserAction.create(
                actor_user_id=actor_user_id,
                target_user_id=target_user_id,
                action_type=requested_action_type,
            )
            await uow.user_actions.upsert(action)
            await uow.commit()
