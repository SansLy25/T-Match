from src.domain.chat.enums import ChatStatus
from src.domain.chat.interfaces.chat_repository import ChatRepository
from src.domain.interaction.enums import UserActionType
from src.domain.interaction.interfaces.user_action_repository import UserActionRepository
from src.domain.user.value_objects.user_id import UserId


class UnblockActionService:
    async def execute(
        self,
        *,
        user_actions: UserActionRepository,
        chats: ChatRepository,
        actor_user_id: UserId,
        target_user_id: UserId,
    ) -> bool:
        existing_action = await user_actions.get_by_users(
            actor_user_id=actor_user_id,
            target_user_id=target_user_id,
        )
        if existing_action is None or existing_action.action_type != UserActionType.BLOCK:
            return False

        await user_actions.delete_by_users(
            actor_user_id=actor_user_id,
            target_user_id=target_user_id,
        )

        chat = await chats.get_by_users(
            first_user_id=actor_user_id,
            second_user_id=target_user_id,
        )
        if chat is None:
            return True

        reciprocal_block = await user_actions.get_by_users(
            actor_user_id=target_user_id,
            target_user_id=actor_user_id,
        )
        if (
            chat.status == ChatStatus.BLOCKED
            and chat.blocked_by_user_id == actor_user_id
            and (reciprocal_block is None or reciprocal_block.action_type != UserActionType.BLOCK)
        ):
            chat.unblock()
            await chats.update(chat)

        return True
