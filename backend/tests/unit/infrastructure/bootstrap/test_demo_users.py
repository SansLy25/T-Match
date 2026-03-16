from types import SimpleNamespace
from typing import Any, cast
from unittest.mock import AsyncMock, MagicMock

import pytest

from src.application.interfaces.ml_service import MLUserRegistration
from src.infrastructure.bootstrap.demo_users import DemoUsersSeeder
from tests.unit.application.fixtures import make_user

pytestmark = pytest.mark.asyncio


class _TestDemoUsersSeeder(DemoUsersSeeder):
    async def register_users_in_ml_public(self, users: list[Any]) -> None:
        await self._register_users_in_ml(users)


async def test_register_users_in_ml_uses_batches_of_200(monkeypatch: pytest.MonkeyPatch) -> None:
    users = [make_user(in_bank_id=f"bank-{index}", email=f"user-{index}@example.com") for index in range(450)]
    transaction_repo = MagicMock()
    transaction_repo.get_by_user_bank_ids = AsyncMock(
        return_value={user.in_bank_id: [] for user in users}
    )
    session = object()
    sessionmaker = MagicMock()
    sessionmaker.return_value.__aenter__ = AsyncMock(return_value=session)
    sessionmaker.return_value.__aexit__ = AsyncMock(return_value=None)
    password_hasher = MagicMock()
    ml_service = MagicMock()
    ml_service.register_users_batch = AsyncMock()
    settings = cast(Any, SimpleNamespace(
        SEED_DEMO_USERS_ON_STARTUP=True,
        SEED_DEMO_USERS_COUNT=450,
        SEED_DEMO_USERS_PASSWORD=SimpleNamespace(get_secret_value=lambda: "Password123!"),
        SEED_DEMO_USERS_REGISTER_IN_ML=True,
        SEED_DEMO_USERS_ML_CONCURRENCY=20,
        SEED_DEMO_USERS_ML_BATCH_SIZE=200,
        MINIO_BUCKET="files",
    ))
    seeder = _TestDemoUsersSeeder(
        settings=settings,
        sessionmaker=sessionmaker,
        password_hasher=password_hasher,
        ml_service=ml_service,
    )

    def _transaction_repo_factory(session: object) -> MagicMock:
        _ = session
        return transaction_repo

    monkeypatch.setattr(
        "src.infrastructure.bootstrap.demo_users.TransactionRepository",
        _transaction_repo_factory,
    )

    await seeder.register_users_in_ml_public(users)

    assert ml_service.register_users_batch.await_count == 3
    batch_sizes = [len(call.args[0]) for call in ml_service.register_users_batch.await_args_list]
    assert batch_sizes == [200, 200, 50]
    first_batch = ml_service.register_users_batch.await_args_list[0].args[0]
    assert isinstance(first_batch[0], MLUserRegistration)
