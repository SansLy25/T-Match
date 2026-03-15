from uuid import uuid4

import pytest

from src.application.commands.chat.send_message.dto import SendChatMessageInput
from src.application.commands.chat.send_message.handler import SendChatMessageUsecase
from src.domain.chat.entities.chat import Chat
from src.domain.chat.enums import ChatStatus
from src.domain.chat.exceptions import ChatAccessDeniedError, ChatClosedError, ChatNotFoundError
from tests.unit.application.fixtures import make_user, mock_uow

pytestmark = pytest.mark.asyncio


class TestSendChatMessageUsecase:
    async def test_sends_message_to_open_chat(self) -> None:
        sender = make_user()
        counterpart = make_user(email="target@example.com")
        chat = Chat.create(first_user_id=sender.id, second_user_id=counterpart.id)
        uow = mock_uow()
        uow.chats.get_by_id.return_value = chat

        usecase = SendChatMessageUsecase(uow=uow)
        result = await usecase.execute(
            SendChatMessageInput(
                chat_id=uuid4() if chat.id is None else chat.id,
                sender_user_id=sender.id.value,
                cipher_text="cipher-text",
            )
        )

        assert result.message_id is not None
        uow.chat_messages.add.assert_called_once()
        uow.commit.assert_called_once()

    async def test_rejects_missing_chat(self) -> None:
        sender = make_user()
        uow = mock_uow()
        uow.chats.get_by_id.return_value = None

        usecase = SendChatMessageUsecase(uow=uow)
        with pytest.raises(ChatNotFoundError):
            await usecase.execute(
                SendChatMessageInput(
                    chat_id=uuid4(),
                    sender_user_id=sender.id.value,
                    cipher_text="cipher-text",
                )
            )

    async def test_rejects_non_participant(self) -> None:
        sender = make_user()
        chat = Chat.create(
            first_user_id=make_user(email="first@example.com").id,
            second_user_id=make_user(email="second@example.com").id,
        )
        uow = mock_uow()
        uow.chats.get_by_id.return_value = chat

        usecase = SendChatMessageUsecase(uow=uow)
        with pytest.raises(ChatAccessDeniedError):
            await usecase.execute(
                SendChatMessageInput(
                    chat_id=uuid4() if chat.id is None else chat.id,
                    sender_user_id=sender.id.value,
                    cipher_text="cipher-text",
                )
            )

    async def test_rejects_blocked_chat(self) -> None:
        sender = make_user()
        counterpart = make_user(email="target@example.com")
        chat = Chat.create(first_user_id=sender.id, second_user_id=counterpart.id)
        chat.status = ChatStatus.BLOCKED
        uow = mock_uow()
        uow.chats.get_by_id.return_value = chat

        usecase = SendChatMessageUsecase(uow=uow)
        with pytest.raises(ChatClosedError):
            await usecase.execute(
                SendChatMessageInput(
                    chat_id=uuid4() if chat.id is None else chat.id,
                    sender_user_id=sender.id.value,
                    cipher_text="cipher-text",
                )
            )
