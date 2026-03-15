from src.domain.common.exceptions import BaseDomainError


class InvalidInteractionError(BaseDomainError):
    pass


class UserInteractionRestrictedError(BaseDomainError):
    pass


class InvalidMatchError(BaseDomainError):
    pass
