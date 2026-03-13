from src.domain.common.exceptions import AlreadyExistsError, BaseDomainError


class InvalidUserDataError(BaseDomainError):
    pass


class UserAlreadyExistsError(AlreadyExistsError):
    pass


class UserEmailAlreadyExistsError(UserAlreadyExistsError):
    pass


class UserNameAlreadyExistsError(UserAlreadyExistsError):
    pass


class InvalidCredentialsError(BaseDomainError):
    pass


class UserNotFoundError(BaseDomainError):
    pass


class InvalidRefreshTokenError(BaseDomainError):
    pass


class RefreshTokenAlreadyExistsError(AlreadyExistsError):
    pass
