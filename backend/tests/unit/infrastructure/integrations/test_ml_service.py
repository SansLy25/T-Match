from unittest.mock import AsyncMock

import aiohttp
import pytest

from src.application.interfaces.ml_service import EventType, MLUserRegistration
from src.infrastructure.integrations.ml.service import AiohttpMLService
from tests.unit.application.fixtures import make_user

pytestmark = pytest.mark.asyncio


class _Response:
    def __init__(self, status: int) -> None:
        self.status = status

    async def __aenter__(self) -> "_Response":
        return self

    async def __aexit__(self, exc_type, exc, tb) -> None:
        _ = (exc_type, exc, tb)

    async def text(self) -> str:
        return ""


async def test_send_event_does_not_raise_on_http_error() -> None:
    session = AsyncMock(spec=aiohttp.ClientSession)
    session.post.return_value = _Response(status=500)
    service = AiohttpMLService(
        base_url="http://ml.local",
        session=session,
        register_user_path="/register",
        register_users_batch_path="/register/batch",
        ingest_path="/ingest",
        recommendations_path="/recommendations",
        events_path="/events",
        request_timeout_seconds=1,
        photo_base_url="http://files.local",
    )

    await service.send_event(EventType.LIKE, "from-id", "to-id")


async def test_send_event_does_not_raise_on_request_exception() -> None:
    session = AsyncMock(spec=aiohttp.ClientSession)
    session.post.side_effect = aiohttp.ClientError("boom")
    service = AiohttpMLService(
        base_url="http://ml.local",
        session=session,
        register_user_path="/register",
        register_users_batch_path="/register/batch",
        ingest_path="/ingest",
        recommendations_path="/recommendations",
        events_path="/events",
        request_timeout_seconds=1,
        photo_base_url="http://files.local",
    )

    await service.send_event(EventType.BLOCK, "from-id", "to-id")


async def test_register_users_batch_sends_users_payload() -> None:
    session = AsyncMock(spec=aiohttp.ClientSession)
    session.post.return_value = _Response(status=200)
    service = AiohttpMLService(
        base_url="http://ml.local",
        session=session,
        register_user_path="/register",
        register_users_batch_path="/register/batch",
        ingest_path="/ingest",
        recommendations_path="/recommendations",
        events_path="/events",
        request_timeout_seconds=1,
        photo_base_url="http://files.local",
    )
    first_user = make_user(first_name="Anna", second_name="Batch", in_bank_id="bank-1")
    second_user = make_user(first_name="Oleg", second_name="Batch", in_bank_id="bank-2")

    await service.register_users_batch(
        [
            MLUserRegistration(user=first_user, transactions=[]),
            MLUserRegistration(user=second_user, transactions=[]),
        ]
    )

    post_call = session.post.call_args
    assert post_call.args[0] == "http://ml.local/register/batch"
    assert post_call.kwargs["json"]["users"][0]["user_id"] == "bank-1"
    assert post_call.kwargs["json"]["users"][1]["user_id"] == "bank-2"
