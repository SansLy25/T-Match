from dataclasses import dataclass
from typing import TYPE_CHECKING

from email_validator import EmailNotValidError, validate_email

from src.domain.common.base import BaseEntity
from src.domain.user.enums import Gender
from src.domain.user.exceptions import InvalidUserDataError

if TYPE_CHECKING:
    from src.domain.common.value_objects.hashed_string import HashedString
    from src.domain.user.value_objects.user_id import UserId


@dataclass(kw_only=True)
class User(BaseEntity):
    id: "UserId"
    first_name: str
    second_name: str
    gender: Gender
    age: int
    city: str
    in_bank_id: str
    email: str
    public_key: str
    description: str | None
    photo_file_keys: list[str] | None
    android_push_token: str | None
    hashed_password: "HashedString"

    def __post_init__(self) -> None:
        self._validate_and_normalize_email()
        if not self.public_key.strip():
            raise InvalidUserDataError("Public key cannot be empty")
        if not (14 < self.age < 100):
            raise InvalidUserDataError("Age must be between 14 and 100")

    @property
    def ready_to_give(self) -> bool:
        return bool(self.description and self.photo_file_keys)

    def _validate_and_normalize_email(self) -> None:
        try:
            email_info = validate_email(self.email, check_deliverability=False)
            self.email = email_info.normalized.lower()
        except EmailNotValidError as e:
            raise InvalidUserDataError(str(e)) from None

    def update_profile(
        self,
        *,
        first_name: str | None = None,
        second_name: str | None = None,
        email: str | None = None,
        description: str | None = None,
        photo_file_keys: list[str] | None = None,
    ) -> None:
        if first_name is not None:
            self.first_name = first_name
        if second_name is not None:
            self.second_name = second_name
        if email is not None:
            self.email = email
            self._validate_and_normalize_email()
        if description is not None:
            self.description = description
        if photo_file_keys is not None:
            self.photo_file_keys = photo_file_keys

        self._touch()

    def update_android_push_token(self, android_push_token: str | None) -> None:
        self.android_push_token = android_push_token
        self._touch()
