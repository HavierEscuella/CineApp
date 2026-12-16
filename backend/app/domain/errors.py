"""Domain errors. The API layer maps each base category to an HTTP status code."""


class DomainError(Exception):
    """Base class for every expected business error."""

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


class BusinessRuleError(DomainError):
    """A business rule forbids the action (HTTP 400)."""


class AuthenticationError(DomainError):
    """Credentials are missing or wrong (HTTP 401)."""


class PermissionDeniedError(DomainError):
    """The user is known but not allowed to do this (HTTP 403)."""


class NotFoundError(DomainError):
    """The entity does not exist or belongs to another user (HTTP 404)."""

    def __init__(self, entity: str, entity_id: int | str) -> None:
        super().__init__(f"{entity} {entity_id} not found")


class ConflictError(DomainError):
    """The action conflicts with existing data (HTTP 409)."""


class ValidationError(DomainError):
    """Input is well-formed but violates a domain constraint (HTTP 422)."""


class EmailAlreadyRegisteredError(ConflictError):
    def __init__(self, email: str) -> None:
        super().__init__(f"Email {email} is already registered")


class InvalidCredentialsError(AuthenticationError):
    def __init__(self) -> None:
        super().__init__("Invalid email or password")


class PremiumRequiredError(PermissionDeniedError):
    def __init__(self, title: str) -> None:
        super().__init__(f"«{title}» is available with a Premium subscription")


class PaymentFailedError(BusinessRuleError):
    def __init__(self, reason: str) -> None:
        super().__init__(f"Payment failed: {reason}")


class AlreadySubscribedError(ConflictError):
    def __init__(self) -> None:
        super().__init__("You already have an active Premium subscription")


class NoSubscriptionError(BusinessRuleError):
    def __init__(self) -> None:
        super().__init__("You have no active Premium subscription")


class DuplicateNameError(ConflictError):
    def __init__(self, entity: str, name: str) -> None:
        super().__init__(f"{entity} «{name}» already exists")


class EntityInUseError(ConflictError):
    def __init__(self, entity: str) -> None:
        super().__init__(f"{entity} is in use and cannot be deleted")
