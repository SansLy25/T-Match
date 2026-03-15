from src.application.commands.chat.common import BaseChatActionUsecase
from src.application.commands.chat.delete_chat.dto import DeleteChatInput
from src.application.interfaces.uow import UnitOfWork
from src.domain.chat.exceptions import ChatAccessDeniedError, ChatNotFoundError
from src.domain.interaction.services import ReportSafetyService
from src.domain.user.value_objects.user_id import UserId


class DeleteChatUsecase(BaseChatActionUsecase):
    def __init__(
        self,
        *,
        uow: UnitOfWork,
        report_safety: ReportSafetyService,
        restriction_threshold: int,
        restriction_window_minutes: int,
    ) -> None:
        super().__init__(
            uow=uow,
            report_safety=report_safety,
            restriction_threshold=restriction_threshold,
            restriction_window_minutes=restriction_window_minutes,
        )

    async def execute(self, dto: DeleteChatInput) -> None:
        user_id = UserId(dto.user_id)

        async with self._uow as uow:
            await self._ensure_user_can_interact(user_id=user_id)

            chat = await uow.chats.get_by_id(dto.chat_id)
            if chat is None:
                raise ChatNotFoundError("Chat not found")
            if not chat.includes_participant(user_id):
                raise ChatAccessDeniedError("User is not a participant of this chat")

            await uow.chats.delete(dto.chat_id)
            await uow.commit()
