from dataclasses import dataclass

from src.application.interfaces.ml_service import MLService
from src.application.interfaces.uow import UnitOfWork
from src.domain.interaction.entities.user_action import UserAction
from src.domain.interaction.exceptions import InvalidInteractionError
from src.domain.interaction.services import InteractionPolicyService, ReportSafetyService
from src.domain.user.entities.user import User
from src.domain.user.exceptions import UserNotFoundError
from src.domain.user.value_objects.user_id import UserId


@dataclass(frozen=True)
class ActionContext:
    actor: User
    target: User
    actor_user_id: UserId
    target_user_id: UserId


class BaseActionUseCase:
    def __init__(
        self,
        *,
        uow: UnitOfWork,
        interaction_policy: InteractionPolicyService,
        ml_service: MLService,
        report_safety: ReportSafetyService,
        restriction_threshold: int,
        restriction_window_minutes: int,
    ) -> None:
        self._uow = uow
        self._interaction_policy = interaction_policy
        self._ml_service = ml_service
        self._report_safety = report_safety
        self._restriction_threshold = restriction_threshold
        self._restriction_window_minutes = restriction_window_minutes

    async def _prepare_action_context(
        self,
        *,
        actor_user_id: UserId,
        target_user_id: UserId,
    ) -> ActionContext:
        if actor_user_id == target_user_id:
            raise InvalidInteractionError("User cannot interact with themselves")

        actor = await self._uow.users.get_by_id(actor_user_id)
        if actor is None:
            raise UserNotFoundError("User not found")

        target = await self._uow.users.get_by_id(target_user_id)
        if target is None:
            raise UserNotFoundError("Target user not found")

        seen_in_bank_ids = await self._uow.viewed_profiles.get_viewed_in_bank_ids(actor_user_id)
        self._interaction_policy.ensure_target_was_seen(
            target_in_bank_id=target.in_bank_id,
            seen_in_bank_ids=seen_in_bank_ids,
        )

        await self._report_safety.ensure_user_is_not_banned_by_reports(
            user_reports=self._uow.user_reports,
            target_user_id=actor_user_id,
            threshold=self._restriction_threshold,
            window_minutes=self._restriction_window_minutes,
        )

        return ActionContext(
            actor=actor,
            target=target,
            actor_user_id=actor_user_id,
            target_user_id=target_user_id,
        )

    async def _get_existing_action(
        self,
        *,
        actor_user_id: UserId,
        target_user_id: UserId,
    ) -> UserAction | None:
        return await self._uow.user_actions.get_by_users(
            actor_user_id=actor_user_id,
            target_user_id=target_user_id,
        )

    async def _upsert_action(self, action: UserAction) -> None:
        await self._uow.user_actions.upsert(action)
