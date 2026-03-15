from uuid import uuid4

import pytest

from src.application.commands.chat.delete_chat.dto import DeleteChatInput
from src.application.commands.chat.delete_chat.handler import DeleteChatUsecase
from src.domain.chat.entities.chat import Chat
from src.domain.chat.exceptions import ChatAccessDeniedError, ChatNotFoundError
from tests.unit.application.fixtures import make_user, mock_uow

pytestmark = pytest.mark.asyncio


class TestDeleteChatUsecase:
    async def test_deletes_chat_for_participant(self) -> None:
        actor = make_user()
        counterpart = make_user(email="target@example.com")
        chat = Chat.create(first_user_id=actor.id, second_user_id=counterpart.id)
        uow = mock_uow()
        uow.chats.get_by_id.return_value = chat

        usecase = DeleteChatUsecase(uow=uow)
        await usecase.execute(
            DeleteChatInput(
                chat_id=uuid4() if chat.id is None else chat.id,
                user_id=actor.id.value,
            )
        )

        uow.chats.delete.assert_called_once()
        uow.commit.assert_called_once()

    async def test_rejects_missing_chat(self) -> None:
        actor = make_user()
        uow = mock_uow()
        uow.chats.get_by_id.return_value = None

        usecase = DeleteChatUsecase(uow=uow)
        with pytest.raises(ChatNotFoundError):
            await usecase.execute(DeleteChatInput(chat_id=uuid4(), user_id=actor.id.value))

    async def test_rejects_non_participant(self) -> None:
        actor = make_user()
        first = make_user(email="first@example.com")
        second = make_user(email="second@example.com")
        chat = Chat.create(first_user_id=first.id, second_user_id=second.id)
        uow = mock_uow()
        uow.chats.get_by_id.return_value = chat

        usecase = DeleteChatUsecase(uow=uow)
        with pytest.raises(ChatAccessDeniedError):
            await usecase.execute(
                DeleteChatInput(
                    chat_id=uuid4() if chat.id is None else chat.id,
                    user_id=actor.id.value,
                )
            )
