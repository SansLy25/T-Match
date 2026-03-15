from datetime import UTC, datetime
from unittest.mock import AsyncMock
from uuid import uuid4

import pytest

from src.application.queries.interaction.list_incoming_likes.dto import (
    IncomingLikeOutput,
    ListIncomingLikesInput,
)
from src.application.queries.interaction.list_incoming_likes.handler import (
    ListIncomingLikesUsecase,
)
from tests.unit.application.fixtures import mock_uow

pytestmark = pytest.mark.asyncio


async def test_marks_incoming_likes_as_viewed() -> None:
    user_id = uuid4()
    incoming_likes = [
        IncomingLikeOutput(
            liked_by_user_id=uuid4(),
            liked_by_user_in_bank_id="bank-1",
            first_name="Anna",
            second_name="Test",
            age=28,
            city="Moscow",
            description="bio",
            photo_file_keys=["anna-photo"],
            created_at=datetime.now(UTC),
        ),
        IncomingLikeOutput(
            liked_by_user_id=uuid4(),
            liked_by_user_in_bank_id="bank-2",
            first_name="Maria",
            second_name="Test",
            age=29,
            city="Moscow",
            description="bio",
            photo_file_keys=["maria-photo"],
            created_at=datetime.now(UTC),
        ),
    ]
    query_handler = AsyncMock()
    query_handler.execute = AsyncMock(return_value=incoming_likes)
    uow = mock_uow()
    uow.viewed_profiles.get_viewed_in_bank_ids.return_value = {"bank-1"}

    usecase = ListIncomingLikesUsecase(uow=uow, query_handler=query_handler)

    result = await usecase.execute(ListIncomingLikesInput(user_id=user_id))

    assert result == incoming_likes
    uow.viewed_profiles.add_many.assert_awaited_once()
    added_profiles = uow.viewed_profiles.add_many.call_args.args[0]
    assert [profile.viewed_in_bank_id for profile in added_profiles] == ["bank-2"]
    uow.commit.assert_awaited_once()
