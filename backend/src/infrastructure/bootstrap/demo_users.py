from __future__ import annotations

import asyncio
import json
import logging
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import aiohttp
from botocore.exceptions import ClientError
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker
from uuid6 import uuid7

from src.application.interfaces.ml_service import MLService, MLUserRegistration
from src.application.interfaces.password_hasher import PasswordHasher
from src.domain.user.entities.user import User
from src.domain.user.enums import Gender
from src.domain.user.value_objects.user_id import UserId
from src.infrastructure.config.settings import Settings
from src.infrastructure.persistence.postgres.repositories.transaction import TransactionRepository
from src.infrastructure.persistence.postgres.repositories.user import SqlAlchemyUserRepository
from src.infrastructure.s3.engine import create_s3_client

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class SeedAvatar:
    id: str
    key: str
    url: str


@dataclass(frozen=True)
class SeedUserRecord:
    first_name: str
    second_name: str
    gender: Gender
    age: int
    city: str
    email: str
    description: str
    in_bank_id: str
    avatar_ids: list[str]


class DemoUsersSeeder:
    def __init__(
        self,
        *,
        settings: Settings,
        sessionmaker: async_sessionmaker[AsyncSession],
        password_hasher: PasswordHasher,
        ml_service: MLService,
    ) -> None:
        self._settings = settings
        self._sessionmaker = sessionmaker
        self._password_hasher = password_hasher
        self._ml_service = ml_service

    async def seed_if_needed(self) -> None:
        if not self._settings.SEED_DEMO_USERS_ON_STARTUP:
            return

        seed_payload = self._load_seed_payload(Path(__file__).parent / "demo_users_data.json")
        avatars = [SeedAvatar(**avatar) for avatar in seed_payload["avatars"]]
        user_records = [
            SeedUserRecord(
                first_name=item["first_name"],
                second_name=item["second_name"],
                gender=Gender[item["gender"]],
                age=item["age"],
                city=item["city"],
                email=item["email"],
                description=item["description"],
                in_bank_id=item["in_bank_id"],
                avatar_ids=list(item["avatar_ids"]),
            )
            for item in seed_payload["users"][: self._settings.SEED_DEMO_USERS_COUNT]
        ]

        avatars_by_id = {avatar.id: avatar for avatar in avatars}
        await self._ensure_avatars(avatars)
        users = await self._ensure_seed_users(user_records, avatars_by_id)

        if self._settings.SEED_DEMO_USERS_REGISTER_IN_ML:
            await self._register_users_in_ml(users)

        logger.info("Demo users sync complete: %s users ready", len(users))

    def _load_seed_payload(self, path: Path) -> dict[str, Any]:
        if not path.exists():
            msg = f"Seed data file not found: {path}"
            raise FileNotFoundError(msg)
        with path.open("r", encoding="utf-8") as file:
            return json.load(file)

    def _build_users(
        self,
        user_records: list[SeedUserRecord],
        avatars_by_id: dict[str, SeedAvatar],
    ) -> list[User]:
        password_hash = self._password_hasher.hash(
            self._settings.SEED_DEMO_USERS_PASSWORD.get_secret_value()
        )
        return [
            User(
                id=UserId(uuid7()),
                first_name=record.first_name,
                second_name=record.second_name,
                gender=record.gender,
                age=record.age,
                city=record.city,
                in_bank_id=record.in_bank_id,
                email=record.email,
                description=record.description,
                photo_file_keys=[avatars_by_id[avatar_id].key for avatar_id in record.avatar_ids],
                android_push_token=None,
                hashed_password=password_hash,
            )
            for record in user_records
        ]

    async def _ensure_seed_users(
        self,
        user_records: list[SeedUserRecord],
        avatars_by_id: dict[str, SeedAvatar],
    ) -> list[User]:
        seed_users = self._build_users(user_records, avatars_by_id)
        seed_emails = [user.email for user in seed_users]

        async with self._sessionmaker() as session:
            users_repo = SqlAlchemyUserRepository(session)
            existing_users = await users_repo.get_by_emails(seed_emails)
            existing_emails = {user.email for user in existing_users}
            missing_users = [user for user in seed_users if user.email not in existing_emails]

            if missing_users:
                await users_repo.add_many(missing_users)
                await session.commit()
                existing_users.extend(missing_users)

        return existing_users

    async def _ensure_avatars(self, avatars: list[SeedAvatar]) -> None:
        semaphore = asyncio.Semaphore(5)

        async with aiohttp.ClientSession() as http_session, await create_s3_client() as s3_client:
            await asyncio.gather(
                *[
                    self._ensure_single_avatar(
                        avatar=avatar,
                        semaphore=semaphore,
                        http_session=http_session,
                        s3_client=s3_client,
                    )
                    for avatar in avatars
                ]
            )

    async def _ensure_single_avatar(
        self,
        *,
        avatar: SeedAvatar,
        semaphore: asyncio.Semaphore,
        http_session: aiohttp.ClientSession,
        s3_client: Any,
    ) -> None:
        async with semaphore:
            if await self._avatar_exists(s3_client, avatar.key):
                return

            async with http_session.get(avatar.url) as response:
                response.raise_for_status()
                body = await response.read()
                content_type = response.headers.get("Content-Type", "image/jpeg")

            await s3_client.put_object(
                Bucket=self._settings.MINIO_BUCKET,
                Key=avatar.key,
                Body=body,
                ContentType=content_type,
            )

    async def _avatar_exists(self, s3_client: Any, key: str) -> bool:
        try:
            await s3_client.head_object(Bucket=self._settings.MINIO_BUCKET, Key=key)
        except ClientError as exc:
            error_code = exc.response.get("Error", {}).get("Code")
            if error_code in {"404", "NoSuchKey", "NotFound"}:
                return False
            raise
        return True

    async def _register_users_in_ml(self, users: list[User]) -> None:
        async with self._sessionmaker() as session:
            transaction_repo = TransactionRepository(session=session)
            transactions_by_bank_id = await transaction_repo.get_by_user_bank_ids(
                [user.in_bank_id for user in users]
            )

        registrations = [
            MLUserRegistration(
                user=user,
                transactions=transactions_by_bank_id.get(user.in_bank_id, []),
            )
            for user in users
        ]
        batch_size = self._settings.SEED_DEMO_USERS_ML_BATCH_SIZE
        batches = [
            registrations[index : index + batch_size]
            for index in range(0, len(registrations), batch_size)
        ]
        semaphore = asyncio.Semaphore(self._settings.SEED_DEMO_USERS_ML_CONCURRENCY)

        async def register_batch(batch: list[MLUserRegistration]) -> None:
            async with semaphore:
                await self._ml_service.register_users_batch(batch)

        await asyncio.gather(*(register_batch(batch) for batch in batches))
