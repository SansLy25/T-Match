from dataclasses import dataclass
from typing import TYPE_CHECKING

from src.domain.common.base import BaseEntity

if TYPE_CHECKING:
    from src.domain.user.value_objects.user_id import UserId


@dataclass(kw_only=True)
class ViewedProfile(BaseEntity):
    user_id: "UserId"
    viewed_in_bank_id: str
