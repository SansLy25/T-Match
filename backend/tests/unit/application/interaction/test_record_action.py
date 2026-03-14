from unittest.mock import AsyncMock

import pytest

from src.application.commands.interaction.record_action.dto import RecordUserActionInput
from src.application.commands.interaction.record_action.handler import RecordUserActionUsecase
from src.domain.interaction.enums import UserActionType
from src.domain.interaction.exceptions import InvalidInteractionError, UserInteractionRestrictedError
from src.domain.interaction.services import InteractionPolicyService, ReportSafetyService
from tests.unit.application.fixtures import make_user, mock_uow

pytestmark = pytest.mark.asyncio


class TestRecordUserActionUsecase:
    async def test_upserts_action_for_existing_users(self) -> None:
        actor = make_user()
        target = make_user(email="target@example.com", in_bank_id="999")
        uow = mock_uow()
        uow.users.get_by_id = AsyncMock(side_effect=[actor, target])
        uow.viewed_profiles.get_viewed_in_bank_ids.return_value = {target.in_bank_id}

        usecase = RecordUserActionUsecase(
            uow=uow,
            interaction_policy=InteractionPolicyService(),
            report_safety=ReportSafetyService(),
            restriction_threshold=5,
            restriction_window_minutes=10,
        )

        await usecase.execute(
            RecordUserActionInput(
                actor_user_id=actor.id.value,
                target_user_id=target.id.value,
                action_type=UserActionType.LIKE,
            )
        )

        uow.user_reports.count_distinct_reporters_for_target_since.assert_called_once()
        uow.user_actions.get_by_users.assert_called_once()
        uow.user_actions.upsert.assert_called_once()
        uow.commit.assert_called_once()

    async def test_rejects_self_interaction(self) -> None:
        actor = make_user()
        uow = mock_uow()
        usecase = RecordUserActionUsecase(
            uow=uow,
            interaction_policy=InteractionPolicyService(),
            report_safety=ReportSafetyService(),
            restriction_threshold=5,
            restriction_window_minutes=10,
        )

        with pytest.raises(InvalidInteractionError):
            await usecase.execute(
                RecordUserActionInput(
                    actor_user_id=actor.id.value,
                    target_user_id=actor.id.value,
                    action_type=UserActionType.BLOCK,
                )
            )

        uow.user_actions.upsert.assert_not_called()

    async def test_is_idempotent_for_same_action(self) -> None:
        actor = make_user()
        target = make_user(email="target@example.com", in_bank_id="999")
        existing_action = type("ActionStub", (), {"action_type": UserActionType.LIKE})()
        uow = mock_uow()
        uow.users.get_by_id = AsyncMock(side_effect=[actor, target])
        uow.viewed_profiles.get_viewed_in_bank_ids.return_value = {target.in_bank_id}
        uow.user_actions.get_by_users.return_value = existing_action

        usecase = RecordUserActionUsecase(
            uow=uow,
            interaction_policy=InteractionPolicyService(),
            report_safety=ReportSafetyService(),
            restriction_threshold=5,
            restriction_window_minutes=10,
        )

        await usecase.execute(
            RecordUserActionInput(
                actor_user_id=actor.id.value,
                target_user_id=target.id.value,
                action_type=UserActionType.LIKE,
            )
        )

        uow.user_actions.upsert.assert_not_called()
        uow.commit.assert_not_called()

    @pytest.mark.parametrize(
        ("action_type",),
        [
            (UserActionType.LIKE,),
            (UserActionType.DISLIKE,),
            (UserActionType.BLOCK,),
        ],
    )
    async def test_is_idempotent_for_each_same_action_type(
        self,
        action_type: UserActionType,
    ) -> None:
        actor = make_user()
        target = make_user(email="target@example.com", in_bank_id="999")
        existing_action = type("ActionStub", (), {"action_type": action_type})()
        uow = mock_uow()
        uow.users.get_by_id = AsyncMock(side_effect=[actor, target])
        uow.viewed_profiles.get_viewed_in_bank_ids.return_value = {target.in_bank_id}
        uow.user_actions.get_by_users.return_value = existing_action

        usecase = RecordUserActionUsecase(
            uow=uow,
            interaction_policy=InteractionPolicyService(),
            report_safety=ReportSafetyService(),
            restriction_threshold=5,
            restriction_window_minutes=10,
        )

        await usecase.execute(
            RecordUserActionInput(
                actor_user_id=actor.id.value,
                target_user_id=target.id.value,
                action_type=action_type,
            )
        )

        uow.user_actions.upsert.assert_not_called()
        uow.commit.assert_not_called()

    async def test_updates_when_action_type_changes(self) -> None:
        actor = make_user()
        target = make_user(email="target@example.com", in_bank_id="999")
        existing_action = type("ActionStub", (), {"action_type": UserActionType.LIKE})()
        uow = mock_uow()
        uow.users.get_by_id = AsyncMock(side_effect=[actor, target])
        uow.viewed_profiles.get_viewed_in_bank_ids.return_value = {target.in_bank_id}
        uow.user_actions.get_by_users.return_value = existing_action

        usecase = RecordUserActionUsecase(
            uow=uow,
            interaction_policy=InteractionPolicyService(),
            report_safety=ReportSafetyService(),
            restriction_threshold=5,
            restriction_window_minutes=10,
        )

        await usecase.execute(
            RecordUserActionInput(
                actor_user_id=actor.id.value,
                target_user_id=target.id.value,
                action_type=UserActionType.DISLIKE,
            )
        )

        uow.user_actions.upsert.assert_called_once()
        saved_action = uow.user_actions.upsert.call_args[0][0]
        assert saved_action.action_type == UserActionType.DISLIKE
        uow.commit.assert_called_once()

    async def test_rejects_restricted_actor(self) -> None:
        actor = make_user()
        target = make_user(email="target@example.com", in_bank_id="999")
        uow = mock_uow()
        uow.users.get_by_id = AsyncMock(side_effect=[actor, target])
        uow.viewed_profiles.get_viewed_in_bank_ids.return_value = {target.in_bank_id}
        uow.user_reports.count_distinct_reporters_for_target_since.return_value = 5

        usecase = RecordUserActionUsecase(
            uow=uow,
            interaction_policy=InteractionPolicyService(),
            report_safety=ReportSafetyService(),
            restriction_threshold=5,
            restriction_window_minutes=10,
        )

        with pytest.raises(UserInteractionRestrictedError):
            await usecase.execute(
                RecordUserActionInput(
                    actor_user_id=actor.id.value,
                    target_user_id=target.id.value,
                    action_type=UserActionType.DISLIKE,
                )
            )

        uow.user_actions.upsert.assert_not_called()

    async def test_rejects_action_for_unseen_target(self) -> None:
        actor = make_user()
        target = make_user(email="target@example.com", in_bank_id="999")
        uow = mock_uow()
        uow.users.get_by_id = AsyncMock(side_effect=[actor, target])
        uow.viewed_profiles.get_viewed_in_bank_ids.return_value = set()

        usecase = RecordUserActionUsecase(
            uow=uow,
            interaction_policy=InteractionPolicyService(),
            report_safety=ReportSafetyService(),
            restriction_threshold=5,
            restriction_window_minutes=10,
        )

        with pytest.raises(InvalidInteractionError):
            await usecase.execute(
                RecordUserActionInput(
                    actor_user_id=actor.id.value,
                    target_user_id=target.id.value,
                    action_type=UserActionType.LIKE,
                )
            )

        uow.user_actions.upsert.assert_not_called()
