from enum import StrEnum


class UserActionType(StrEnum):
    LIKE = "LIKE"
    DISLIKE = "DISLIKE"
    BLOCK = "BLOCK"


class AuditEventType(StrEnum):
    LIKE_RECEIVED = "LIKE_RECEIVED"
    MATCH = "MATCH"
    BLOCK = "BLOCK"
    UNBLOCK = "UNBLOCK"
    REPORT = "REPORT"


class ReportReason(StrEnum):
    SPAM = "SPAM"
    INAPPROPRIATE_CONTENT = "INAPPROPRIATE_CONTENT"
    HARASSMENT = "HARASSMENT"
    FAKE_PROFILE = "FAKE_PROFILE"
    OTHER = "OTHER"
