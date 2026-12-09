"""Check Toutye webhook deliveries.

``Toutye-Timestamp`` is Unix seconds; ``Toutye-Signature`` is ``v1=<hex>``, or several separated
by commas while a secret change overlaps; hex is HMAC-SHA256 of ``<timestamp>.<raw body>`` with
the endpoint's signing secret.
"""

import hashlib
import hmac
import json
import re
import time
from typing import Any, Mapping, Union, cast

from ._errors import SignatureError
from .types import WebhookEvent

__all__ = ["verify", "sign"]

Payload = Union[str, bytes, bytearray, memoryview]


def _bytes(payload: Payload) -> bytes:
    return payload.encode("utf-8") if isinstance(payload, str) else bytes(payload)


def _header(headers: Mapping[str, Any], name: str) -> str:
    lower = name.lower()
    for k, v in headers.items():
        if str(k).lower() == lower:
            return ",".join(str(x) for x in v) if isinstance(v, (list, tuple)) else str(v)
    return ""


def sign(payload: Payload, secret: str, timestamp: int) -> str:
    """The hex signature Toutye puts after ``v1=``."""
    return hmac.new(secret.encode("utf-8"), f"{timestamp}.".encode() + _bytes(payload), hashlib.sha256).hexdigest()


def verify(payload: Payload, headers: Mapping[str, Any], secret: str, tolerance: int = 300) -> WebhookEvent:
    """Check a delivery and return its event.

    ``payload`` is the raw body exactly as received (str or bytes); ``headers`` any mapping of the
    request headers (any case). Raises SignatureError when no ``v1=`` signature matches, or the
    timestamp is more than ``tolerance`` seconds from now.
    """
    ts_header = _header(headers, "Toutye-Timestamp").strip()
    sig_header = _header(headers, "Toutye-Signature")
    if not ts_header or not sig_header:
        raise SignatureError("The Toutye-Timestamp or Toutye-Signature header is missing.")
    if not re.fullmatch(r"\d+", ts_header):
        raise SignatureError("The Toutye-Timestamp header is not a Unix time.")
    timestamp = int(ts_header)
    if abs(int(time.time()) - timestamp) > tolerance:
        raise SignatureError("The timestamp is too far from now: refuse it (a replay, or a wrong clock).")
    expected = sign(payload, secret, timestamp)
    candidates = [p.strip()[3:] for p in sig_header.split(",") if p.strip().startswith("v1=")]
    # Compare each candidate in constant time; check them all.
    ok = False
    for c in candidates:
        ok = hmac.compare_digest(c.encode("utf-8"), expected.encode("utf-8")) or ok
    if not ok:
        raise SignatureError("No signature matches: check the signing secret, and pass the raw body.")
    try:
        return cast(WebhookEvent, json.loads(_bytes(payload)))
    except ValueError as exc:
        raise SignatureError("The body is not JSON.") from exc
