import email.utils
import json
import os
import random
import time
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, Mapping, Optional, Union

import httpx

from ._errors import ToutyeError, error_for
from ._version import VERSION

DEFAULT_BASE_URL = "https://api.toutye.com"
DEFAULT_TIMEOUT = 30.0
DEFAULT_MAX_RETRIES = 2
MAX_RETRY_AFTER = 60.0

Query = Dict[str, Any]
DateLike = Union[str, datetime]


def new_key() -> str:
    return str(uuid.uuid4())


def iso(value: DateLike) -> str:
    """A time as the API takes it: ISO 8601 in UTC with a Z. A naive datetime is taken as UTC."""
    if isinstance(value, str):
        return value
    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z"


def wire(value: Any) -> Any:
    """A request body with its times as the API takes them."""
    if isinstance(value, datetime):
        return iso(value)
    if isinstance(value, Mapping):
        return {k: wire(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [wire(v) for v in value]
    return value


def clean_query(query: Mapping[str, Any]) -> Dict[str, str]:
    out: Dict[str, str] = {}
    for k, v in query.items():
        if v is None:
            continue
        if isinstance(v, bool):
            out[k] = "true" if v else "false"
        elif isinstance(v, datetime):
            out[k] = iso(v)
        else:
            out[k] = str(v)
    return out


def compact(**fields: Any) -> Dict[str, Any]:
    """The fields that were given (not None)."""
    return {k: v for k, v in fields.items() if v is not None}


def parse_retry_after(value: Optional[str]) -> Optional[float]:
    """Seconds from a Retry-After header (seconds or an HTTP date), or None."""
    if not value:
        return None
    try:
        return max(0.0, float(value))
    except ValueError:
        pass
    try:
        at = email.utils.parsedate_to_datetime(value)
    except (TypeError, ValueError):
        return None
    return max(0.0, float(at.timestamp()) - time.time())


def backoff(attempt: int) -> float:
    """Wait before retry n (0-based): 0.5 s, 1 s, 2 s ... at most 8 s, less up to a quarter at random."""
    return min(0.5 * float(2**attempt), 8.0) * (1 - random.random() * 0.25)


class BaseClient:
    def __init__(
        self,
        api_key: Optional[str],
        base_url: Optional[str],
        timeout: Optional[float],
        max_retries: Optional[int],
    ) -> None:
        key = api_key if api_key is not None else os.environ.get("TOUTYE_API_KEY")
        if not key:
            raise ToutyeError("Give an API key, or set TOUTYE_API_KEY.")
        self.api_key: str = key
        self.base_url: str = (base_url or DEFAULT_BASE_URL).rstrip("/")
        self.timeout: float = DEFAULT_TIMEOUT if timeout is None else timeout
        self.max_retries: int = DEFAULT_MAX_RETRIES if max_retries is None else max_retries

    def _headers(self, extra: Optional[Mapping[str, str]]) -> Dict[str, str]:
        h = {
            "Authorization": f"Bearer {self.api_key}",
            "User-Agent": f"toutye-python/{VERSION}",
            "Accept": "application/json",
        }
        h.update(extra or {})
        return h

    @staticmethod
    def _retryable(method: str, headers: Mapping[str, str]) -> bool:
        # A retry must never do a thing twice: only reads, deletes and keyed POSTs are retried.
        return method in ("GET", "DELETE") or any(k.lower() == "idempotency-key" for k in headers)

    @staticmethod
    def _body(res: httpx.Response) -> Any:
        if not res.content:
            return None
        try:
            return res.json()
        except (json.JSONDecodeError, UnicodeDecodeError):
            return res.text

    def _connection_error(self, exc: Exception) -> ToutyeError:
        from ._errors import ConnectionError

        if isinstance(exc, httpx.TimeoutException):
            return ConnectionError(f"No answer within {self.timeout} s.")
        return ConnectionError(f"Could not reach {self.base_url}: {exc}")

    def _error(self, res: httpx.Response) -> ToutyeError:
        return error_for(res.status_code, self._body(res), res.headers, parse_retry_after(res.headers.get("retry-after")))
