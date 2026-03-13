from dataclasses import dataclass
from typing import TYPE_CHECKING
import re

from email_validator import EmailNotValidError, validate_email
from src.domain.common.base import BaseEntity
from src.domain.user.exceptions import InvalidUserDataError

if TYPE_CHECKING:
    from src.domain.common.value_objects.hashed_string import HashedString
    from src.domain.user.value_objects.user_id import UserId


@dataclass(kw_only=True)
class User(BaseEntity):
    id: "UserId"
    first_name: str
    second_name: str
    email: str
    avatar_file_key: str | None
    hashed_password: "HashedString"

    def __post_init__(self) -> None:
        self._validate_and_normalize_email()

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
        avatar_file_key: str | None = None,
    ) -> None:
        if first_name is not None:
            self.first_name = first_name
        if second_name is not None:
            self.second_name = second_name
        if email is not None:
            self.email = email
            self._validate_and_normalize_email()
        if avatar_file_key is not None:
            self.avatar_file_key = avatar_file_key

        self._touch()
