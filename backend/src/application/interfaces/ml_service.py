from dataclasses import dataclass
from typing import TYPE_CHECKING, Protocol
from enum import StrEnum

if TYPE_CHECKING:
    from src.domain.user.entities.transaction import Transaction
    from src.domain.user.entities.user import User


@dataclass(frozen=True)
class MLRecommendation:
    in_bank_id: str
    explanation_preview: list[str]
    candidate_user_tags: list[str]


@dataclass(frozen=True)
class MLUserRegistration:
    user: "User"
    transactions: list["Transaction"]


@dataclass(frozen=True)
class MLRecommendationResult:
    used: bool
    recommendations: list[MLRecommendation]


class EventType(StrEnum):
    LIKE = "like"
    DISLIKE = "dislike"
    REPORT = "report"
    UNBLOCK = "unblock"
    BLOCK = "block"
    MESSAGE = "message"



class MLService(Protocol):
    async def register_user(self, user: "User", transactions: list["Transaction"]) -> None: ...

    async def register_users_batch(self, registrations: list[MLUserRegistration]) -> None: ...

    async def ingest_transactions(self, in_bank_id: str, transactions: list["Transaction"]) -> None: ...

    async def get_recommendations(self, in_bank_id: str, top_k: int) -> MLRecommendationResult: ...

    async def send_event(self, event_type: EventType, from_user_in_bank_id: str, to_user_in_bank_id: str) -> None: ...
