from src.domain.common.exceptions import BaseDomainError


class ChatNotFoundError(BaseDomainError):
    pass


class ChatAccessDeniedError(BaseDomainError):
    pass


class ChatClosedError(BaseDomainError):
    pass


class ChatMessageValidationError(BaseDomainError):
    pass
