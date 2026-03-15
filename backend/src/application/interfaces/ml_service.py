from dataclasses import dataclass
from typing import TYPE_CHECKING, Protocol

if TYPE_CHECKING:
    from src.domain.user.entities.transaction import Transaction
    from src.domain.user.entities.user import User


@dataclass(frozen=True)
class MLRecommendation:
    in_bank_id: str
    explanation_preview: list[str]


@dataclass(frozen=True)
class MLRecommendationResult:
    used: bool
    recommendations: list[MLRecommendation]


class MLService(Protocol):
    async def register_user(self, user: "User", transactions: list["Transaction"]) -> None: ...

    async def ingest_transactions(self, in_bank_id: str, transactions: list["Transaction"]) -> None: ...

    async def get_recommendations(self, in_bank_id: str, top_k: int) -> MLRecommendationResult: ...
