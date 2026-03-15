from src.application.commands.interaction.common import InteractionActionExecutor
from src.application.commands.interaction.dislike_user.dto import DislikeUserInput
from src.domain.interaction.enums import UserActionType
from src.domain.user.value_objects.user_id import UserId


class DislikeUserUsecase:
    def __init__(self, executor: InteractionActionExecutor) -> None:
        self._executor = executor

    async def execute(self, dto: DislikeUserInput) -> None:
        await self._executor.execute(
            actor_user_id=UserId(dto.actor_user_id),
            target_user_id=UserId(dto.target_user_id),
            action_type=UserActionType.DISLIKE,
        )
