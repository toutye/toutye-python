import hashlib
import hmac
import json
import time

import pytest

import toutye
from toutye import SignatureError, Toutye, webhooks

SECRET = "whsec_test_secret"
BODY = json.dumps({"id": "evt_1", "type": "message.delivered", "created": "2026-12-09T10:00:00.000Z", "data": {"messageId": "msg_1", "conversationId": None, "to": "+1", "campaignId": None, "at": "2026-12-09T10:00:00.000Z"}})


def now() -> int:
    return int(time.time())


def mac(secret: str, ts: int, body: str) -> str:
    # Written out from the documented rule, not with the library's own sign().
    return hmac.new(secret.encode(), f"{ts}.{body}".encode(), hashlib.sha256).hexdigest()


def test_good_signature_returns_the_event() -> None:
    ts = now()
    event = webhooks.verify(BODY, {"Toutye-Timestamp": str(ts), "Toutye-Signature": f"v1={mac(SECRET, ts, BODY)}"}, SECRET)
    assert event["type"] == "message.delivered" and event["id"] == "evt_1"


def test_bytes_and_any_header_case() -> None:
    ts = now()
    headers = {"toutye-timestamp": str(ts), "TOUTYE-SIGNATURE": f"v1={mac(SECRET, ts, BODY)}"}
    assert Toutye.webhooks.verify(BODY.encode(), headers, SECRET)["id"] == "evt_1"
    assert toutye.webhooks.verify(bytearray(BODY.encode()), headers, SECRET)["id"] == "evt_1"


def test_bad_signature() -> None:
    ts = now()
    with pytest.raises(SignatureError):
        webhooks.verify(BODY, {"toutye-timestamp": str(ts), "toutye-signature": f"v1={mac('whsec_other', ts, BODY)}"}, SECRET)
    with pytest.raises(SignatureError):
        webhooks.verify(BODY + " ", {"toutye-timestamp": str(ts), "toutye-signature": f"v1={mac(SECRET, ts, BODY)}"}, SECRET)
    with pytest.raises(SignatureError):
        webhooks.verify(BODY, {"toutye-timestamp": str(ts), "toutye-signature": f"v0={mac(SECRET, ts, BODY)}"}, SECRET)
    with pytest.raises(SignatureError):
        webhooks.verify(BODY, {"toutye-timestamp": str(ts)}, SECRET)


def test_old_and_future_timestamps() -> None:
    old = now() - 301
    with pytest.raises(SignatureError, match="too far"):
        webhooks.verify(BODY, {"toutye-timestamp": str(old), "toutye-signature": f"v1={mac(SECRET, old, BODY)}"}, SECRET)
    later = now() + 400
    with pytest.raises(SignatureError):
        webhooks.verify(BODY, {"toutye-timestamp": str(later), "toutye-signature": f"v1={mac(SECRET, later, BODY)}"}, SECRET)
    ts = now() - 1000
    assert webhooks.verify(BODY, {"toutye-timestamp": str(ts), "toutye-signature": f"v1={mac(SECRET, ts, BODY)}"}, SECRET, tolerance=1200)["id"] == "evt_1"


def test_rotation_accepts_either_secret() -> None:
    ts = now()
    header = f"v1={mac('whsec_new', ts, BODY)},v1={mac('whsec_old', ts, BODY)}"
    for s in ("whsec_old", "whsec_new"):
        assert webhooks.verify(BODY, {"toutye-timestamp": str(ts), "toutye-signature": header}, s)["id"] == "evt_1"
    with pytest.raises(SignatureError):
        webhooks.verify(BODY, {"toutye-timestamp": str(ts), "toutye-signature": header}, "whsec_third")


def test_webhook_test_event() -> None:
    ts = now()
    raw = json.dumps({"id": "evt_t", "type": "webhook.test", "created": "2026-12-09T10:00:00.000Z", "data": {"message": "This is a test from Toutye."}})
    event = webhooks.verify(raw, {"toutye-timestamp": str(ts), "toutye-signature": f"v1={mac(SECRET, ts, raw)}"}, SECRET)
    assert event["type"] == "webhook.test" and event["data"]["message"] == "This is a test from Toutye."


def test_sign_matches_the_rule() -> None:
    assert webhooks.sign(BODY, SECRET, 1765274400) == mac(SECRET, 1765274400, BODY)
