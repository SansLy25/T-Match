from src.application.commands.interaction.common import InteractionActionExecutor
from src.application.commands.interaction.like_user.dto import LikeUserInput, LikeUserOutput
from src.domain.interaction.enums import UserActionType
from src.domain.user.value_objects.user_id import UserId


class LikeUserUsecase:
    def __init__(self, executor: InteractionActionExecutor) -> None:
        self._executor = executor

    async def execute(self, dto: LikeUserInput) -> LikeUserOutput:
        created_match, chat = await self._executor.execute(
            actor_user_id=UserId(dto.actor_user_id),
            target_user_id=UserId(dto.target_user_id),
            action_type=UserActionType.LIKE,
        )
        return LikeUserOutput(
            is_match=created_match is not None,
            match_id=getattr(created_match, "id", None),
            matched_user_id=dto.target_user_id if created_match is not None else None,
            chat_id=getattr(chat, "id", None) if created_match is not None else None,
        )
