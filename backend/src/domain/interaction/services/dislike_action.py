from src.domain.interaction.entities.user_action import UserAction
from src.domain.interaction.enums import UserActionType
from src.domain.interaction.interfaces.user_action_repository import UserActionRepository
from src.domain.user.value_objects.user_id import UserId


class DislikeActionService:
    async def execute(
        self,
        *,
        user_actions: UserActionRepository,
        actor_user_id: UserId,
        target_user_id: UserId,
    ) -> bool:
        existing_action = await user_actions.get_by_users(
            actor_user_id=actor_user_id,
            target_user_id=target_user_id,
        )
        if existing_action is not None and existing_action.action_type == UserActionType.DISLIKE:
            return False

        await user_actions.upsert(
            UserAction.create(
                actor_user_id=actor_user_id,
                target_user_id=target_user_id,
                action_type=UserActionType.DISLIKE,
            )
        )
        return True
