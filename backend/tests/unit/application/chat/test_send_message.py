from unittest.mock import AsyncMock
from uuid import uuid4

import pytest

from src.application.commands.chat.common import BaseChatActionUsecase
from src.application.commands.chat.send_message.dto import SendChatMessageInput
from src.application.commands.chat.send_message.handler import SendChatMessageUsecase
from src.application.interfaces.ml_service import EventType, MLService
from src.application.interfaces.push_notification_service import PushNotificationService
from src.domain.chat.entities.chat import Chat
from src.domain.chat.enums import ChatStatus
from src.domain.chat.exceptions import ChatAccessDeniedError, ChatClosedError, ChatNotFoundError
from src.domain.interaction.exceptions import UserInteractionRestrictedError
from src.domain.interaction.services import ReportSafetyService
from tests.unit.application.fixtures import make_user, mock_uow

pytestmark = pytest.mark.asyncio


class TestSendChatMessageUsecase:
    async def test_sends_message_to_open_chat(self) -> None:
        sender = make_user()
        counterpart = make_user(email="target@example.com")
        chat = Chat.create(first_user_id=sender.id, second_user_id=counterpart.id)
        uow = mock_uow()
        uow.chats.get_by_id.return_value = chat
        uow.users.get_by_id = AsyncMock(side_effect=[sender, counterpart])
        push_service = AsyncMock(spec=PushNotificationService)
        push_service.send_match_notification = AsyncMock()
        push_service.send_message_received_notification = AsyncMock()
        ml_service = AsyncMock(spec=MLService)
        ml_service.send_event = AsyncMock()

        usecase = SendChatMessageUsecase(
            uow=uow,
            report_safety=ReportSafetyService(),
            ml_service=ml_service,
            push_notification_service=push_service,
            restriction_threshold=5,
            restriction_window_minutes=10,
        )
        result = await usecase.execute(
            SendChatMessageInput(
                chat_id=uuid4() if chat.id is None else chat.id,
                sender_user_id=sender.id.value,
                text="message-text",
            )
        )

        assert result.message_id is not None
        uow.chat_messages.add.assert_called_once()
        uow.commit.assert_called_once()
        push_service.send_message_received_notification.assert_awaited_once()
        ml_service.send_event.assert_awaited_once_with(
            EventType.MESSAGE,
            sender.in_bank_id,
            counterpart.in_bank_id,
        )

    async def test_rejects_missing_chat(self) -> None:
        sender = make_user()
        uow = mock_uow()
        uow.chats.get_by_id.return_value = None
        push_service = AsyncMock(spec=PushNotificationService)
        push_service.send_match_notification = AsyncMock()
        push_service.send_message_received_notification = AsyncMock()
        ml_service = AsyncMock(spec=MLService)
        ml_service.send_event = AsyncMock()

        usecase = SendChatMessageUsecase(
            uow=uow,
            report_safety=ReportSafetyService(),
            ml_service=ml_service,
            push_notification_service=push_service,
            restriction_threshold=5,
            restriction_window_minutes=10,
        )
        with pytest.raises(ChatNotFoundError):
            await usecase.execute(
                SendChatMessageInput(
                    chat_id=uuid4(),
                    sender_user_id=sender.id.value,
                    text="message-text",
                )
            )
        push_service.send_message_received_notification.assert_not_called()
        ml_service.send_event.assert_not_called()

    async def test_rejects_non_participant(self) -> None:
        sender = make_user()
        chat = Chat.create(
            first_user_id=make_user(email="first@example.com").id,
            second_user_id=make_user(email="second@example.com").id,
        )
        uow = mock_uow()
        uow.chats.get_by_id.return_value = chat
        push_service = AsyncMock(spec=PushNotificationService)
        push_service.send_match_notification = AsyncMock()
        push_service.send_message_received_notification = AsyncMock()
        ml_service = AsyncMock(spec=MLService)
        ml_service.send_event = AsyncMock()

        usecase = SendChatMessageUsecase(
            uow=uow,
            report_safety=ReportSafetyService(),
            ml_service=ml_service,
            push_notification_service=push_service,
            restriction_threshold=5,
            restriction_window_minutes=10,
        )
        with pytest.raises(ChatAccessDeniedError):
            await usecase.execute(
                SendChatMessageInput(
                    chat_id=uuid4() if chat.id is None else chat.id,
                    sender_user_id=sender.id.value,
                    text="message-text",
                )
            )
        push_service.send_message_received_notification.assert_not_called()
        ml_service.send_event.assert_not_called()

    async def test_rejects_blocked_chat(self) -> None:
        sender = make_user()
        counterpart = make_user(email="target@example.com")
        chat = Chat.create(first_user_id=sender.id, second_user_id=counterpart.id)
        chat.status = ChatStatus.BLOCKED
        uow = mock_uow()
        uow.chats.get_by_id.return_value = chat
        push_service = AsyncMock(spec=PushNotificationService)
        push_service.send_match_notification = AsyncMock()
        push_service.send_message_received_notification = AsyncMock()
        ml_service = AsyncMock(spec=MLService)
        ml_service.send_event = AsyncMock()

        usecase = SendChatMessageUsecase(
            uow=uow,
            report_safety=ReportSafetyService(),
            ml_service=ml_service,
            push_notification_service=push_service,
            restriction_threshold=5,
            restriction_window_minutes=10,
        )
        with pytest.raises(ChatClosedError):
            await usecase.execute(
                SendChatMessageInput(
                    chat_id=uuid4() if chat.id is None else chat.id,
                    sender_user_id=sender.id.value,
                    text="message-text",
                )
            )
        uow.chat_messages.add.assert_not_called()
        uow.commit.assert_not_called()
        push_service.send_message_received_notification.assert_not_called()
        ml_service.send_event.assert_not_called()

    async def test_rejects_banned_sender(self) -> None:
        sender = make_user()
        counterpart = make_user(email="target@example.com")
        chat = Chat.create(first_user_id=sender.id, second_user_id=counterpart.id)
        uow = mock_uow()
        uow.chats.get_by_id.return_value = chat
        uow.user_reports.count_distinct_reporters_for_target_since.return_value = 5
        push_service = AsyncMock(spec=PushNotificationService)
        push_service.send_match_notification = AsyncMock()
        push_service.send_message_received_notification = AsyncMock()
        ml_service = AsyncMock(spec=MLService)
        ml_service.send_event = AsyncMock()

        usecase = SendChatMessageUsecase(
            uow=uow,
            report_safety=ReportSafetyService(),
            ml_service=ml_service,
            push_notification_service=push_service,
            restriction_threshold=5,
            restriction_window_minutes=10,
        )

        with pytest.raises(UserInteractionRestrictedError):
            await usecase.execute(
                SendChatMessageInput(
                    chat_id=uuid4() if chat.id is None else chat.id,
                    sender_user_id=sender.id.value,
                    text="message-text",
                )
            )

        uow.chats.get_by_id.assert_not_called()
        uow.chat_messages.add.assert_not_called()
        uow.commit.assert_not_called()
        push_service.send_message_received_notification.assert_not_called()
        ml_service.send_event.assert_not_called()
