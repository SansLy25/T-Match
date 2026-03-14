from enum import StrEnum


class UserActionType(StrEnum):
    LIKE = "LIKE"
    DISLIKE = "DISLIKE"
    BLOCK = "BLOCK"


class ReportReason(StrEnum):
    SPAM = "SPAM"
    INAPPROPRIATE_CONTENT = "INAPPROPRIATE_CONTENT"
    HARASSMENT = "HARASSMENT"
    FAKE_PROFILE = "FAKE_PROFILE"
    OTHER = "OTHER"
