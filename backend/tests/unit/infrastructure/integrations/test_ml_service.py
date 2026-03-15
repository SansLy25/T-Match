from unittest.mock import AsyncMock

import aiohttp
import pytest

from src.application.interfaces.ml_service import EventType
from src.infrastructure.integrations.ml.service import AiohttpMLService

pytestmark = pytest.mark.asyncio


class _Response:
    def __init__(self, status: int) -> None:
        self.status = status

    async def __aenter__(self) -> "_Response":
        return self

    async def __aexit__(self, exc_type, exc, tb) -> None:
        _ = (exc_type, exc, tb)


async def test_send_event_does_not_raise_on_http_error() -> None:
    session = AsyncMock(spec=aiohttp.ClientSession)
    session.post.return_value = _Response(status=500)
    service = AiohttpMLService(
        base_url="http://ml.local",
        session=session,
        register_user_path="/register",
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
        ingest_path="/ingest",
        recommendations_path="/recommendations",
        events_path="/events",
        request_timeout_seconds=1,
        photo_base_url="http://files.local",
    )

    await service.send_event(EventType.BLOCK, "from-id", "to-id")
