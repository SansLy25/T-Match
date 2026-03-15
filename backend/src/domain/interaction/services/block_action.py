from src.domain.chat.enums import ChatStatus
from src.domain.chat.interfaces.chat_repository import ChatRepository
from src.domain.interaction.entities.user_action import UserAction
from src.domain.interaction.enums import UserActionType
from src.domain.interaction.interfaces.user_action_repository import UserActionRepository
from src.domain.user.value_objects.user_id import UserId


class BlockActionService:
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
        if existing_action is not None and existing_action.action_type == UserActionType.BLOCK:
            return False

        await user_actions.upsert(
            UserAction.create(
                actor_user_id=actor_user_id,
                target_user_id=target_user_id,
                action_type=UserActionType.BLOCK,
            )
        )

        chat = await chats.get_by_users(
            first_user_id=actor_user_id,
            second_user_id=target_user_id,
        )
        if chat is not None and chat.status == ChatStatus.OPEN:
            chat.block(actor_user_id)
            await chats.update(chat)
        return True
