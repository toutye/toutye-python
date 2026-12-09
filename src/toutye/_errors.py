from typing import Any, Mapping, Optional

__all__ = [
    "ToutyeError",
    "ValidationError",
    "AuthenticationError",
    "PermissionError",
    "NotFoundError",
    "ConflictError",
    "RateLimitError",
    "ServerError",
    "ConnectionError",
    "SignatureError",
]


class ToutyeError(Exception):
    """Every error the library raises is a ToutyeError."""

    def __init__(
        self,
        message: str,
        *,
        status: Optional[int] = None,
        code: Optional[str] = None,
        field: Optional[str] = None,
        request_id: Optional[str] = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        #: The HTTP status, or None when no answer came back.
        self.status = status
        #: The API's stable error code, like ``to_missing`` or ``rate_limited``.
        self.code = code
        #: The request field at fault, when there is one.
        self.field = field
        #: The request id, when the API sends one (``X-Request-Id``).
        self.request_id = request_id

    def __str__(self) -> str:
        return self.message


class ValidationError(ToutyeError):
    """400 or 422: the request is not valid, or was refused after checking."""


class AuthenticationError(ToutyeError):
    """401: no API key, or a key that is not valid."""


class PermissionError(ToutyeError):  # noqa: A001 - the name the API design uses
    """403: the key may not do this."""


class NotFoundError(ToutyeError):
    """404: not found in your account."""


class ConflictError(ToutyeError):
    """409: the item is not in a state that allows this."""


class RateLimitError(ToutyeError):
    """429: too many requests; wait ``retry_after`` seconds."""

    def __init__(self, message: str, *, retry_after: Optional[float] = None, **kw: Any) -> None:
        super().__init__(message, **kw)
        #: Seconds to wait, from the Retry-After header, when sent.
        self.retry_after = retry_after


class ServerError(ToutyeError):
    """5xx: Toutye could not answer."""


class ConnectionError(ToutyeError):  # noqa: A001 - the name the API design uses
    """The API could not be reached, or did not answer in time."""


class SignatureError(ToutyeError):
    """A webhook delivery whose signature or timestamp does not check out."""


def error_for(status: int, body: Any, headers: Mapping[str, str], retry_after: Optional[float]) -> ToutyeError:
    """The error for an HTTP answer that is not 2xx."""
    err = body.get("error") if isinstance(body, dict) else None
    err = err if isinstance(err, dict) else {}
    message = err.get("message")
    if not isinstance(message, str):
        message = body if isinstance(body, str) and body else f"HTTP {status}"
    code = err.get("code")
    field = err.get("field")
    kw: Any = {
        "status": status,
        "code": code if isinstance(code, str) else None,
        "field": field if isinstance(field, str) else None,
        "request_id": headers.get("x-request-id"),
    }
    if status in (400, 422):
        return ValidationError(message, **kw)
    if status == 401:
        return AuthenticationError(message, **kw)
    if status == 403:
        return PermissionError(message, **kw)
    if status == 404:
        return NotFoundError(message, **kw)
    if status == 409:
        return ConflictError(message, **kw)
    if status == 429:
        return RateLimitError(message, retry_after=retry_after, **kw)
    if status >= 500:
        return ServerError(message, **kw)
    return ToutyeError(message, **kw)
