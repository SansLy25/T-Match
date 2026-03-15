from dataclasses import dataclass

from src.domain.chat.entities.chat import Chat
from src.domain.chat.interfaces.chat_repository import ChatRepository
from src.domain.interaction.entities.match import Match
from src.domain.interaction.entities.user_action import UserAction
from src.domain.interaction.enums import UserActionType
from src.domain.interaction.interfaces.match_repository import MatchRepository
from src.domain.interaction.interfaces.user_action_repository import UserActionRepository
from src.domain.user.value_objects.user_id import UserId


@dataclass(frozen=True)
class LikeActionResult:
    action_changed: bool
    created_match: Match | None
    chat: Chat | None


class LikeActionService:
    async def execute(
        self,
        *,
        user_actions: UserActionRepository,
        matches: MatchRepository,
        chats: ChatRepository,
        actor_user_id: UserId,
        target_user_id: UserId,
    ) -> LikeActionResult:
        existing_action = await user_actions.get_by_users(
            actor_user_id=actor_user_id,
            target_user_id=target_user_id,
        )
        if existing_action is not None and existing_action.action_type == UserActionType.LIKE:
            return LikeActionResult(
                action_changed=False,
                created_match=None,
                chat=None,
            )

        await user_actions.upsert(
            UserAction.create(
                actor_user_id=actor_user_id,
                target_user_id=target_user_id,
                action_type=UserActionType.LIKE,
            )
        )

        created_match: Match | None = None
        chat: Chat | None = None
        reciprocal_action = await user_actions.get_by_users(
            actor_user_id=target_user_id,
            target_user_id=actor_user_id,
        )
        if reciprocal_action is None or reciprocal_action.action_type != UserActionType.LIKE:
            return LikeActionResult(action_changed=True, created_match=None, chat=None)

        existing_match = await matches.get_by_users(
            first_user_id=actor_user_id,
            second_user_id=target_user_id,
        )
        if existing_match is None:
            created_match = Match.create(
                first_user_id=actor_user_id,
                second_user_id=target_user_id,
            )
            await matches.add(created_match)

        chat = await chats.get_by_users(
            first_user_id=actor_user_id,
            second_user_id=target_user_id,
        )
        if chat is None:
            chat = Chat.create(
                first_user_id=actor_user_id,
                second_user_id=target_user_id,
            )
            await chats.add(chat)

        return LikeActionResult(
            action_changed=True,
            created_match=created_match,
            chat=chat,
        )
