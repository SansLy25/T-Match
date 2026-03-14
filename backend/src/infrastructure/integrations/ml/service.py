import logging
from typing import Any
from typing import override

import aiohttp

from src.domain.recommendation.interfaces.ml_service import MLRecommendation, MLService
from src.domain.user.entities.transaction import Transaction
from src.domain.user.entities.user import User

logger = logging.getLogger(__name__)

_REGISTER_USER_PATH = "/v2/users/register"
_INGEST_PATH = "/v2/ingest/transactions/batch"
_RECOMMENDATIONS_PATH = "/recommendations/{user_id}"
_TOP_K_BUFFER = 50  # how many candidates to request from ML


class AiohttpMLService(MLService):
    def __init__(self, base_url: str, session: aiohttp.ClientSession) -> None:
        self._base_url = base_url.rstrip("/")
        self._session = session

    @override
    async def register_user(self, user: User, transactions: list[Transaction]) -> None:
        payload = {
            "user_id": user.in_bank_id,
            "display_name": f"{user.first_name} {user.second_name}",
            "age": user.age,
            "bio": user.description,
            "photo_url": self._build_photo_url(user),
            "party_rk": user.in_bank_id,
            "lifestyle_tags": [],
            "initial_transactions": self._build_transaction_records(transactions),
        }
        url = self._base_url + _REGISTER_USER_PATH
        try:
            async with self._session.post(url, json=payload) as resp:
                if resp.status >= 400:  # noqa: PLR2004
                    text = await resp.text()
                    logger.warning("ML user registration failed: status=%s body=%s", resp.status, text)
        except aiohttp.ClientError:
            logger.exception("ML user registration error for in_bank_id=%s", user.in_bank_id)

    @override
    async def ingest_transactions(self, in_bank_id: str, transactions: list[Transaction]) -> None:
        payload = {
            "records": self._build_transaction_records(transactions),
            "enforce_chronological_order": False,
            "reject_older_than_reference": False,
        }
        url = self._base_url + _INGEST_PATH
        try:
            async with self._session.post(url, json=payload) as resp:
                if resp.status >= 400:  # noqa: PLR2004
                    text = await resp.text()
                    print(text)
                    logger.warning("ML ingest failed: status=%s body=%s", resp.status, text)
        except aiohttp.ClientError:
            logger.exception("ML ingest request error for in_bank_id=%s", in_bank_id)

    @override
    async def get_recommendations(self, in_bank_id: str, top_k: int = _TOP_K_BUFFER) -> list[MLRecommendation]:
        url = self._base_url + _RECOMMENDATIONS_PATH.format(user_id=in_bank_id)
        try:
            async with self._session.get(url, params={"limit": top_k}) as resp:
                if resp.status >= 400:  # noqa: PLR2004
                    text = await resp.text()
                    logger.warning("ML recommendations failed: status=%s body=%s", resp.status, text)
                    return []
                data = await resp.json()
                return self._extract_recommendations(data)
        except aiohttp.ClientError:
            logger.exception("ML recommendations request error for in_bank_id=%s", in_bank_id)
            return []

    def _extract_recommendations(self, data: dict[str, Any]) -> list[MLRecommendation]:
        cards = data.get("cards", [])
        recommendations: list[MLRecommendation] = []

        for card in cards:
            if isinstance(card, str):
                recommendations.append(
                    MLRecommendation(
                        in_bank_id=card,
                        explanation_preview=[],
                    )
                )
                continue

            candidate_id = card.get("candidate_id") or card.get("id") or card.get("user_id")
            if candidate_id is not None:
                recommendations.append(
                    MLRecommendation(
                        in_bank_id=str(candidate_id),
                        explanation_preview=list(card.get("explanation_preview", [])),
                    )
                )

        return recommendations

    def _build_transaction_records(self, transactions: list[Transaction]) -> list[dict[str, str]]:
        ordered_transactions = sorted(
            transactions,
            key=lambda transaction: (transaction.date, transaction.id),
        )
        return [
            {
                "real_transaction_dttm": transaction.date.isoformat(),
                "party_rk": transaction.user_bank_id,
                "transaction_rk": transaction.id,
                "merchant_type_code": transaction.merchant_type_code,
                "merchant_nm": transaction.merchant_name,
                "category_nm": transaction.category_name,
            }
            for transaction in ordered_transactions
        ]

    def _build_photo_url(self, user: User) -> str:
        if user.photo_file_keys:
            return f"https://files.local/{user.photo_file_keys[0]}"
        return "https://files.local/default-profile-photo"
