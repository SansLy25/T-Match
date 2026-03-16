import asyncio
import logging
from datetime import UTC, datetime
from typing import Any, override

import aiohttp

from src.application.interfaces.ml_service import (
    EventType,
    MLRecommendation,
    MLRecommendationResult,
    MLService,
    MLUserRegistration,
)
from src.domain.user.entities.transaction import Transaction
from src.domain.user.entities.user import User

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)


class AiohttpMLService(MLService):
    def __init__(
        self,
        *,
        base_url: str,
        session: aiohttp.ClientSession,
        register_user_path: str,
        register_users_batch_path: str,
        ingest_path: str,
        recommendations_path: str,
        events_path: str,
        request_timeout_seconds: float,
        photo_base_url: str,
    ) -> None:
        self._base_url = base_url.rstrip("/")
        self._session = session
        self._register_user_path = register_user_path
        self._register_users_batch_path = register_users_batch_path
        self._ingest_path = ingest_path
        self._recommendations_path = recommendations_path
        self._events_path = events_path
        self._timeout = aiohttp.ClientTimeout(total=request_timeout_seconds)
        self._photo_base_url = photo_base_url.rstrip("/")

    @override
    async def register_user(self, user: User, transactions: list[Transaction]) -> None:
        payload = self._build_register_user_payload(user, transactions)
        url = self._base_url + self._register_user_path
        logger.info(
            "Sending ML user registration: url=%s in_bank_id=%s transactions_count=%s",
            url,
            user.in_bank_id,
            len(transactions),
        )
        try:
            async with self._session.post(url, json=payload, timeout=self._timeout) as resp:
                if resp.status >= 400:  # noqa: PLR2004
                    text = await resp.text()
                    logger.warning("ML user registration failed: status=%s body=%s", resp.status, text)
                else:
                    logger.info(
                        "ML user registration succeeded: status=%s in_bank_id=%s",
                        resp.status,
                        user.in_bank_id,
                    )
        except (aiohttp.ClientError, asyncio.TimeoutError):
            logger.exception("ML user registration error for in_bank_id=%s", user.in_bank_id)

    @override
    async def register_users_batch(self, registrations: list[MLUserRegistration]) -> None:
        if not registrations:
            return

        payload = {
            "users": [
                self._build_register_user_payload(registration.user, registration.transactions)
                for registration in registrations
            ]
        }
        url = self._base_url + self._register_users_batch_path
        logger.info(
            "Sending ML batch user registration: url=%s users_count=%s",
            url,
            len(registrations),
        )
        try:
            async with self._session.post(url, json=payload, timeout=self._timeout) as resp:
                if resp.status >= 400:  # noqa: PLR2004
                    text = await resp.text()
                    logger.warning("ML batch user registration failed: status=%s body=%s", resp.status, text)
                else:
                    logger.info(
                        "ML batch user registration succeeded: status=%s users_count=%s",
                        resp.status,
                        len(registrations),
                    )
        except (aiohttp.ClientError, asyncio.TimeoutError):
            logger.exception("ML batch user registration error for users_count=%s", len(registrations))

    @override
    async def ingest_transactions(self, in_bank_id: str, transactions: list[Transaction]) -> None:
        payload = {
            "records": self._build_transaction_records(transactions),
            "enforce_chronological_order": False,
            "reject_older_than_reference": False,
        }
        url = self._base_url + self._ingest_path
        logger.info(
            "Sending ML transactions ingest: url=%s in_bank_id=%s records_count=%s",
            url,
            in_bank_id,
            len(transactions),
        )
        try:
            async with self._session.post(url, json=payload, timeout=self._timeout) as resp:
                if resp.status >= 400:  # noqa: PLR2004
                    text = await resp.text()
                    logger.warning("ML ingest failed: status=%s body=%s", resp.status, text)
                else:
                    logger.info(
                        "ML transactions ingest succeeded: status=%s in_bank_id=%s",
                        resp.status,
                        in_bank_id,
                    )
        except (aiohttp.ClientError, asyncio.TimeoutError):
            logger.exception("ML ingest request error for in_bank_id=%s", in_bank_id)

    @override
    async def get_recommendations(self, in_bank_id: str, top_k: int) -> MLRecommendationResult:
        url = self._base_url + self._recommendations_path
        logger.info(
            "Sending ML recommendations request: url=%s in_bank_id=%s top_k=%s",
            url,
            in_bank_id,
            top_k,
        )
        try:
            async with self._session.post(
                url,
                json={"user_id": in_bank_id, "top_k": top_k},
                timeout=self._timeout,
            ) as resp:
                if resp.status >= 400:  # noqa: PLR2004
                    text = await resp.text()
                    logger.warning("ML recommendations failed: status=%s body=%s", resp.status, text)
                    return MLRecommendationResult(used=False, recommendations=[])
                data = await resp.json()
                recommendations = self._extract_recommendations(data)
                logger.info(
                    "ML recommendations succeeded: status=%s in_bank_id=%s recommendations_count=%s",
                    resp.status,
                    in_bank_id,
                    len(recommendations),
                )
                return MLRecommendationResult(
                    used=True,
                    recommendations=recommendations,
                )
        except (aiohttp.ClientError, asyncio.TimeoutError):
            logger.exception("ML recommendations request error for in_bank_id=%s", in_bank_id)
            return MLRecommendationResult(used=False, recommendations=[])
        except ValueError:
            logger.exception("ML recommendations payload error for in_bank_id=%s", in_bank_id)
            return MLRecommendationResult(used=False, recommendations=[])

    @override
    async def send_event(
        self,
        event_type: EventType,
        from_user_in_bank_id: str,
        to_user_in_bank_id: str,
    ) -> None:
        payload = {
            "user_from_id": from_user_in_bank_id,
            "user_to_id": to_user_in_bank_id,
            "event_type": event_type.value,
            "date": datetime.now(UTC).isoformat(timespec="milliseconds").replace("+00:00", "Z"),
        }
        url = self._base_url + self._events_path
        logger.info(
            "Sending ML event: url=%s from=%s to=%s type=%s",
            url,
            from_user_in_bank_id,
            to_user_in_bank_id,
            event_type.value,
        )
        try:
            async with self._session.post(url, json=payload, timeout=self._timeout) as resp:
                if resp.status >= 400:  # noqa: PLR2004
                    logger.warning(
                        "ML event failed: status=%s from=%s to=%s type=%s",
                        resp.status,
                        from_user_in_bank_id,
                        to_user_in_bank_id,
                        event_type.value,
                    )
                else:
                    logger.info(
                        "ML event succeeded: status=%s from=%s to=%s type=%s",
                        resp.status,
                        from_user_in_bank_id,
                        to_user_in_bank_id,
                        event_type.value,
                    )
        except Exception:
            logger.exception(
                "ML event request error for from=%s to=%s type=%s",
                from_user_in_bank_id,
                to_user_in_bank_id,
                event_type.value,
            )

    def _extract_recommendations(self, data: dict[str, Any]) -> list[MLRecommendation]:
        cards = data.get("cards", [])
        recommendations: list[MLRecommendation] = []

        for card in cards:
            if isinstance(card, str):
                recommendations.append(
                    MLRecommendation(
                        in_bank_id=card,
                        explanation_preview=[],
                        candidate_user_tags=[],
                    )
                )
                continue

            candidate_id = card.get("candidate_id") or card.get("id") or card.get("user_id")
            if candidate_id is not None:
                recommendations.append(
                    MLRecommendation(
                        in_bank_id=str(candidate_id),
                        explanation_preview=list(card.get("explanation_preview", [])),
                        candidate_user_tags=list(card.get("candidate_user_tags", [])),
                    )
                )

        return recommendations

    def _build_register_user_payload(
        self,
        user: User,
        transactions: list[Transaction],
    ) -> dict[str, Any]:
        return {
            "user_id": user.in_bank_id,
            "display_name": f"{user.first_name} {user.second_name}",
            "age": user.age,
            "bio": user.description,
            "gender": str(user.gender).lower(),
            "photo_url": self._build_photo_url(user),
            "party_rk": user.in_bank_id,
            "initial_transactions": self._build_transaction_records(transactions),
        }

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
            return f"{self._photo_base_url}/{user.photo_file_keys[0]}"
        return f"{self._photo_base_url}/default-profile-photo"
