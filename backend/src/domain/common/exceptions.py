class BaseDomainError(Exception):
    def __init__(self, message: str) -> None:
        self.message = message
        super().__init__(message)


class AlreadyExistsError(BaseDomainError):
    def __init__(self, message: str, value: str | None = None) -> None:
        super().__init__(message)
        self.value = value
