from dataclasses import dataclass, field
from typing import TYPE_CHECKING
from uuid import UUID

from src.domain.chat.enums import ChatStatus
from src.domain.chat.exceptions import ChatAccessDeniedError, ChatClosedError
from src.domain.common.base import BaseEntity

if TYPE_CHECKING:
    from src.domain.user.value_objects.user_id import UserId


@dataclass(kw_only=True)
class Chat(BaseEntity):
    id: UUID | None = field(default=None)
    first_user_id: "UserId"
    second_user_id: "UserId"
    status: ChatStatus = field(default=ChatStatus.OPEN)
    blocked_by_user_id: "UserId | None" = field(default=None)

    @classmethod
    def create(cls, *, first_user_id: "UserId", second_user_id: "UserId") -> "Chat":
        ordered_user_ids = sorted([first_user_id, second_user_id], key=lambda user_id: str(user_id.value))
        return cls(
            first_user_id=ordered_user_ids[0],
            second_user_id=ordered_user_ids[1],
        )

    def includes_participant(self, user_id: "UserId") -> bool:
        return user_id in {self.first_user_id, self.second_user_id}

    def get_counterparty_id(self, user_id: "UserId") -> "UserId":
        if user_id == self.first_user_id:
            return self.second_user_id
        if user_id == self.second_user_id:
            return self.first_user_id
        msg = "User is not a participant of this chat"
        raise ChatAccessDeniedError(msg)

    def block(self, blocked_by_user_id: "UserId") -> None:
        self.status = ChatStatus.BLOCKED
        self.blocked_by_user_id = blocked_by_user_id
        self._touch()

    def unblock(self) -> None:
        self.status = ChatStatus.OPEN
        self.blocked_by_user_id = None
        self._touch()

    def ensure_writable(self) -> None:
        if self.status != ChatStatus.OPEN:
            msg = "Messages cannot be sent to a closed chat"
            raise ChatClosedError(msg)
