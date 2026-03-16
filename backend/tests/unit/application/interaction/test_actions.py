from unittest.mock import AsyncMock
from uuid import uuid4

import pytest

from src.application.commands.interaction.block_user.dto import BlockUserInput
from src.application.commands.interaction.block_user.handler import BlockUserUsecase
from src.application.commands.interaction.dislike_user.dto import DislikeUserInput
from src.application.commands.interaction.dislike_user.handler import DislikeUserUsecase
from src.application.commands.interaction.like_user.dto import LikeUserInput
from src.application.commands.interaction.like_user.handler import LikeUserUsecase
from src.application.commands.interaction.unblock_user.dto import UnblockUserInput
from src.application.commands.interaction.unblock_user.handler import UnblockUserUsecase
from src.application.interfaces.ml_service import EventType, MLService
from src.application.interfaces.push_notification_service import PushNotificationService
from src.domain.chat.entities.chat import Chat
from src.domain.chat.enums import ChatStatus
from src.domain.user.exceptions import UserNotFoundError
from src.domain.interaction.entities.match import Match
from src.domain.interaction.enums import AuditEventType, UserActionType
from src.domain.interaction.exceptions import InvalidInteractionError, UserInteractionRestrictedError
from src.domain.interaction.services import (
    AuditEventService,
    BlockActionService,
    DislikeActionService,
    InteractionPolicyService,
    LikeActionService,
    ReportSafetyService,
    UnblockActionService,
)
from tests.unit.application.fixtures import make_user, mock_uow

pytestmark = pytest.mark.asyncio


class TestInteractionUsecases:
    def _make_kwargs(self, uow) -> dict:
        push_service = AsyncMock(spec=PushNotificationService)
        push_service.send_like_notification = AsyncMock()
        push_service.send_match_notification = AsyncMock()
        push_service.send_message_received_notification = AsyncMock()
        ml_service = AsyncMock(spec=MLService)
        ml_service.send_event = AsyncMock()
        return {
            "uow": uow,
            "audit_event_service": AuditEventService(),
            "interaction_policy": InteractionPolicyService(),
            "report_safety": ReportSafetyService(),
            "like_action_service": LikeActionService(),
            "ml_service": ml_service,
            "push_notification_service": push_service,
            "restriction_threshold": 5,
            "restriction_window_minutes": 10,
        }

    def _make_base_kwargs(self, uow) -> dict:
        ml_service = AsyncMock(spec=MLService)
        ml_service.send_event = AsyncMock()
        return {
            "uow": uow,
            "interaction_policy": InteractionPolicyService(),
            "report_safety": ReportSafetyService(),
            "dislike_action_service": DislikeActionService(),
            "ml_service": ml_service,
            "restriction_threshold": 5,
            "restriction_window_minutes": 10,
        }

    def _make_block_kwargs(self, uow) -> dict:
        ml_service = AsyncMock(spec=MLService)
        ml_service.send_event = AsyncMock()
        return {
            "uow": uow,
            "audit_event_service": AuditEventService(),
            "interaction_policy": InteractionPolicyService(),
            "report_safety": ReportSafetyService(),
            "block_action_service": BlockActionService(),
            "ml_service": ml_service,
            "restriction_threshold": 5,
            "restriction_window_minutes": 10,
        }

    def _make_unblock_kwargs(self, uow) -> dict:
        ml_service = AsyncMock(spec=MLService)
        ml_service.send_event = AsyncMock()
        return {
            "uow": uow,
            "audit_event_service": AuditEventService(),
            "interaction_policy": InteractionPolicyService(),
            "report_safety": ReportSafetyService(),
            "unblock_action_service": UnblockActionService(),
            "ml_service": ml_service,
            "restriction_threshold": 5,
            "restriction_window_minutes": 10,
        }

    async def test_like_returns_match_payload_when_mutual_like(self) -> None:
        actor = make_user(first_name="Anna")
        target = make_user(first_name="Oleg", email="target@example.com", in_bank_id="999")
        uow = mock_uow()
        uow.users.get_by_id = AsyncMock(side_effect=[actor, target])
        uow.viewed_profiles.get_viewed_in_bank_ids.return_value = {target.in_bank_id}
        uow.user_actions.get_by_users = AsyncMock(
            side_effect=[
                None,
                type("ActionStub", (), {"action_type": UserActionType.LIKE})(),
            ]
        )

        kwargs = self._make_kwargs(uow)
        push_service = kwargs["push_notification_service"]
        ml_service = kwargs["ml_service"]
        usecase = LikeUserUsecase(**kwargs)
        result = await usecase.execute(
            LikeUserInput(actor_user_id=actor.id.value, target_user_id=target.id.value)
        )

        assert result.is_match is True
        uow.matches.add.assert_called_once()
        uow.chats.add.assert_called_once()
        assert isinstance(uow.matches.add.call_args[0][0], Match)
        assert isinstance(uow.chats.add.call_args[0][0], Chat)
        assert uow.audit_events.add.await_count == 2
        audit_events = [call.args[0] for call in uow.audit_events.add.await_args_list]
        assert {event.event_type for event in audit_events} == {AuditEventType.MATCH}
        assert {event.owner_user_id for event in audit_events} == {actor.id, target.id}
        created_chat = uow.chats.add.call_args[0][0]
        push_service.send_match_notification.assert_awaited_once_with(
            recipient=target,
            matched_user=actor,
            chat_id=created_chat.id,
            user_id=actor.id.value,
        )
        push_service.send_like_notification.assert_not_awaited()
        ml_service.send_event.assert_awaited_once_with(
            EventType.LIKE,
            actor.in_bank_id,
            target.in_bank_id,
        )

    async def test_like_sends_like_notification_when_match_not_created(self) -> None:
        actor = make_user(first_name="Anna")
        target = make_user(first_name="Oleg", email="target@example.com", in_bank_id="999")
        uow = mock_uow()
        uow.users.get_by_id = AsyncMock(side_effect=[actor, target])
        uow.viewed_profiles.get_viewed_in_bank_ids.return_value = {target.in_bank_id}
        uow.user_actions.get_by_users = AsyncMock(side_effect=[None, None])

        kwargs = self._make_kwargs(uow)
        push_service = kwargs["push_notification_service"]
        usecase = LikeUserUsecase(**kwargs)
        result = await usecase.execute(
            LikeUserInput(actor_user_id=actor.id.value, target_user_id=target.id.value)
        )

        assert result.is_match is False
        uow.audit_events.add.assert_awaited_once()
        saved_event = uow.audit_events.add.await_args.args[0]
        assert saved_event.event_type == AuditEventType.LIKE_RECEIVED
        assert saved_event.owner_user_id == target.id
        assert saved_event.description == f"Пользователь {actor.first_name} {actor.second_name} лайкнул вас."
        push_service.send_like_notification.assert_awaited_once_with(
            recipient=target,
            liked_by_user=actor,
            user_id=actor.id.value,
        )
        push_service.send_match_notification.assert_not_awaited()

    async def test_like_is_idempotent_for_same_action(self) -> None:
        actor = make_user()
        target = make_user(email="target@example.com", in_bank_id="999")
        existing_action = type("ActionStub", (), {"action_type": UserActionType.LIKE})()
        uow = mock_uow()
        uow.users.get_by_id = AsyncMock(side_effect=[actor, target])
        uow.viewed_profiles.get_viewed_in_bank_ids.return_value = {target.in_bank_id}
        uow.user_actions.get_by_users.return_value = existing_action

        kwargs = self._make_kwargs(uow)
        push_service = kwargs["push_notification_service"]
        ml_service = kwargs["ml_service"]
        usecase = LikeUserUsecase(**kwargs)
        result = await usecase.execute(
            LikeUserInput(actor_user_id=actor.id.value, target_user_id=target.id.value)
        )

        assert result.is_match is False
        uow.user_actions.upsert.assert_not_called()
        uow.commit.assert_not_called()
        push_service.send_like_notification.assert_not_called()
        push_service.send_match_notification.assert_not_called()
        ml_service.send_event.assert_not_called()

    async def test_dislike_updates_action(self) -> None:
        actor = make_user()
        target = make_user(email="target@example.com", in_bank_id="999")
        existing_action = type("ActionStub", (), {"action_type": UserActionType.LIKE})()
        uow = mock_uow()
        uow.users.get_by_id = AsyncMock(side_effect=[actor, target])
        uow.viewed_profiles.get_viewed_in_bank_ids.return_value = {target.in_bank_id}
        uow.user_actions.get_by_users.return_value = existing_action

        kwargs = self._make_base_kwargs(uow)
        ml_service = kwargs["ml_service"]
        usecase = DislikeUserUsecase(**kwargs)
        await usecase.execute(
            DislikeUserInput(actor_user_id=actor.id.value, target_user_id=target.id.value)
        )

        uow.user_actions.upsert.assert_called_once()
        saved_action = uow.user_actions.upsert.call_args[0][0]
        assert saved_action.action_type == UserActionType.DISLIKE
        ml_service.send_event.assert_awaited_once_with(
            EventType.DISLIKE,
            actor.in_bank_id,
            target.in_bank_id,
        )

    async def test_block_closes_existing_chat(self) -> None:
        actor = make_user()
        target = make_user(email="target@example.com", in_bank_id="999")
        existing_chat = Chat.create(first_user_id=actor.id, second_user_id=target.id)
        uow = mock_uow()
        uow.users.get_by_id = AsyncMock(side_effect=[actor, target])
        uow.viewed_profiles.get_viewed_in_bank_ids.return_value = {target.in_bank_id}
        uow.chats.get_by_users.return_value = existing_chat

        kwargs = self._make_block_kwargs(uow)
        ml_service = kwargs["ml_service"]
        usecase = BlockUserUsecase(**kwargs)
        await usecase.execute(
            BlockUserInput(actor_user_id=actor.id.value, target_user_id=target.id.value)
        )

        assert existing_chat.status == ChatStatus.BLOCKED
        uow.audit_events.add.assert_awaited_once()
        assert uow.audit_events.add.await_args.args[0].event_type == AuditEventType.BLOCK
        uow.chats.update.assert_called_once_with(existing_chat)
        ml_service.send_event.assert_awaited_once_with(
            EventType.BLOCK,
            actor.in_bank_id,
            target.in_bank_id,
        )

    async def test_unblock_removes_block_and_reopens_chat(self) -> None:
        actor = make_user()
        target = make_user(email="target@example.com", in_bank_id="999")
        existing_action = type("ActionStub", (), {"action_type": UserActionType.BLOCK})()
        existing_chat = Chat.create(first_user_id=actor.id, second_user_id=target.id)
        existing_chat.block(actor.id)
        uow = mock_uow()
        uow.users.get_by_id = AsyncMock(side_effect=[actor, target])
        uow.viewed_profiles.get_viewed_in_bank_ids.return_value = {target.in_bank_id}
        uow.user_actions.get_by_users = AsyncMock(side_effect=[existing_action, None])
        uow.chats.get_by_users.return_value = existing_chat

        kwargs = self._make_unblock_kwargs(uow)
        ml_service = kwargs["ml_service"]
        usecase = UnblockUserUsecase(**kwargs)
        await usecase.execute(
            UnblockUserInput(actor_user_id=actor.id.value, target_user_id=target.id.value)
        )

        uow.user_actions.delete_by_users.assert_called_once()
        assert existing_chat.status == ChatStatus.OPEN
        assert existing_chat.blocked_by_user_id is None
        uow.audit_events.add.assert_awaited_once()
        assert uow.audit_events.add.await_args.args[0].event_type == AuditEventType.UNBLOCK
        uow.chats.update.assert_called_once_with(existing_chat)
        uow.commit.assert_called_once()
        ml_service.send_event.assert_awaited_once_with(
            EventType.UNBLOCK,
            actor.in_bank_id,
            target.in_bank_id,
        )

    async def test_like_rejects_target_that_was_not_seen_in_feed(self) -> None:
        actor = make_user()
        target = make_user(email="target@example.com", in_bank_id="999")
        uow = mock_uow()
        uow.users.get_by_id = AsyncMock(side_effect=[actor, target])
        uow.viewed_profiles.get_viewed_in_bank_ids.return_value = set()

        usecase = LikeUserUsecase(**self._make_kwargs(uow))

        with pytest.raises(InvalidInteractionError):
            await usecase.execute(
                LikeUserInput(actor_user_id=actor.id.value, target_user_id=target.id.value)
            )

        uow.user_actions.upsert.assert_not_called()
        uow.commit.assert_not_called()

    async def test_block_is_idempotent_for_same_action(self) -> None:
        actor = make_user()
        target = make_user(email="target@example.com", in_bank_id="999")
        existing_action = type("ActionStub", (), {"action_type": UserActionType.BLOCK})()
        uow = mock_uow()
        uow.users.get_by_id = AsyncMock(side_effect=[actor, target])
        uow.viewed_profiles.get_viewed_in_bank_ids.return_value = {target.in_bank_id}
        uow.user_actions.get_by_users.return_value = existing_action

        usecase = BlockUserUsecase(**self._make_block_kwargs(uow))
        await usecase.execute(
            BlockUserInput(actor_user_id=actor.id.value, target_user_id=target.id.value)
        )

        uow.user_actions.upsert.assert_not_called()
        uow.chats.update.assert_not_called()
        uow.commit.assert_not_called()

    async def test_dislike_rejects_missing_target(self) -> None:
        actor = make_user()
        uow = mock_uow()
        uow.users.get_by_id = AsyncMock(side_effect=[actor, None])

        usecase = DislikeUserUsecase(**self._make_base_kwargs(uow))

        with pytest.raises(UserNotFoundError):
            await usecase.execute(
                DislikeUserInput(actor_user_id=actor.id.value, target_user_id=uuid4())
            )

        uow.user_actions.upsert.assert_not_called()
        uow.commit.assert_not_called()

    async def test_usecase_rejects_self_interaction(self) -> None:
        actor = make_user()
        uow = mock_uow()
        usecase = BlockUserUsecase(**self._make_block_kwargs(uow))

        with pytest.raises(InvalidInteractionError):
            await usecase.execute(
                BlockUserInput(actor_user_id=actor.id.value, target_user_id=actor.id.value)
            )

    async def test_usecase_rejects_restricted_actor(self) -> None:
        actor = make_user()
        target = make_user(email="target@example.com", in_bank_id="999")
        uow = mock_uow()
        uow.users.get_by_id = AsyncMock(side_effect=[actor, target])
        uow.viewed_profiles.get_viewed_in_bank_ids.return_value = {target.in_bank_id}
        uow.user_reports.count_distinct_reporters_for_target_since.return_value = 5

        usecase = DislikeUserUsecase(**self._make_base_kwargs(uow))
        with pytest.raises(UserInteractionRestrictedError):
            await usecase.execute(
                DislikeUserInput(actor_user_id=actor.id.value, target_user_id=target.id.value)
            )

    async def test_like_rejects_restricted_actor(self) -> None:
        actor = make_user()
        target = make_user(email="target@example.com", in_bank_id="999")
        uow = mock_uow()
        uow.users.get_by_id = AsyncMock(side_effect=[actor, target])
        uow.viewed_profiles.get_viewed_in_bank_ids.return_value = {target.in_bank_id}
        uow.user_reports.count_distinct_reporters_for_target_since.return_value = 5

        usecase = LikeUserUsecase(**self._make_kwargs(uow))

        with pytest.raises(UserInteractionRestrictedError):
            await usecase.execute(
                LikeUserInput(actor_user_id=actor.id.value, target_user_id=target.id.value)
            )

        uow.user_actions.upsert.assert_not_called()
        uow.commit.assert_not_called()

    async def test_block_rejects_restricted_actor(self) -> None:
        actor = make_user()
        target = make_user(email="target@example.com", in_bank_id="999")
        uow = mock_uow()
        uow.users.get_by_id = AsyncMock(side_effect=[actor, target])
        uow.viewed_profiles.get_viewed_in_bank_ids.return_value = {target.in_bank_id}
        uow.user_reports.count_distinct_reporters_for_target_since.return_value = 5

        usecase = BlockUserUsecase(**self._make_block_kwargs(uow))

        with pytest.raises(UserInteractionRestrictedError):
            await usecase.execute(
                BlockUserInput(actor_user_id=actor.id.value, target_user_id=target.id.value)
            )

        uow.user_actions.upsert.assert_not_called()
        uow.commit.assert_not_called()
