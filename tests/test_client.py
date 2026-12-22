import re
from datetime import datetime, timedelta, timezone
from typing import List, Type

import httpx
import pytest

from conftest import Fake, err, message, res
from toutye import (
    AuthenticationError,
    ConflictError,
    ConnectionError,
    NotFoundError,
    PermissionError,
    RateLimitError,
    ServerError,
    Toutye,
    ToutyeError,
    ValidationError,
    __version__,
)

UUID = re.compile(r"^[0-9a-f-]{36}$")


def test_key_from_env(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("TOUTYE_API_KEY", "tt_env")
    c = Toutye()
    assert c.api_key == "tt_env"
    assert c.base_url == "https://api.toutye.com"
    assert c.timeout == 30.0 and c.max_retries == 2
    monkeypatch.delenv("TOUTYE_API_KEY")
    with pytest.raises(ToutyeError):
        Toutye()


def test_send_builds_the_request() -> None:
    f = Fake(res(202, message()))
    m = f.client().messages.send(from_="num_1", to="+15550001111", type="text", text={"body": "hi"}, client_ref="o-1")
    assert m["id"] == "msg_1"
    r = f.calls[0]
    assert r.method == "POST"
    assert str(r.url) == "https://api.example.test/v1/messages"
    assert r.headers["authorization"] == "Bearer tt_test_123"
    assert r.headers["user-agent"] == f"toutye-python/{__version__}"
    assert r.headers["content-type"] == "application/json"
    key = r.headers["idempotency-key"]
    assert UUID.match(key)
    assert f.body(0) == {"from": "num_1", "to": "+15550001111", "type": "text", "text": {"body": "hi"}, "clientRef": "o-1", "idempotencyKey": key}


def test_send_keeps_the_callers_key() -> None:
    f = Fake(res(202, message()))
    f.client().messages.send(to="+1", type="text", text={"body": "a"}, idempotency_key="order-42")
    assert f.calls[0].headers["idempotency-key"] == "order-42"
    assert f.body(0)["idempotencyKey"] == "order-42"


def test_one_key_covers_a_batch() -> None:
    answer = {"accepted": 2, "refused": 0, "results": []}
    f = Fake(res(200, answer), res(200, answer))
    c = f.client()
    c.messages.send_batch([{"to": "+1", "type": "text", "text": {"body": "a"}}, {"to": "+2", "type": "text", "text": {"body": "b"}, "idempotencyKey": "mine"}])
    c.messages.send_batch([{"to": "+1", "type": "text", "text": {"body": "a"}}], idempotency_key="monday")
    assert UUID.match(f.calls[0].headers["idempotency-key"])
    assert f.body(0)["messages"] == [
        {"to": "+1", "type": "text", "text": {"body": "a"}},
        {"to": "+2", "type": "text", "text": {"body": "b"}, "idempotencyKey": "mine"},
    ]
    assert f.calls[1].headers["idempotency-key"] == "monday"
    assert f.body(1) == {"messages": [{"to": "+1", "type": "text", "text": {"body": "a"}}]}


def test_times_inside_a_message() -> None:
    f = Fake(res(200, {}), res(200, {}))
    c = f.client()
    at = datetime(2026, 12, 9, 12, 0, tzinfo=timezone(timedelta(hours=2)))
    c.messages.send(type="text", consent={"note": "at the counter", "at": at})
    c.messages.send_batch([{"type": "text", "scheduledAt": at, "consent": {"note": "n", "at": at}}])
    assert f.body(0)["consent"] == {"note": "at the counter", "at": "2026-12-09T10:00:00.000Z"}
    assert f.body(1)["messages"] == [
        {"type": "text", "scheduledAt": "2026-12-09T10:00:00.000Z", "consent": {"note": "n", "at": "2026-12-09T10:00:00.000Z"}}
    ]


def test_queries_paths_and_dates() -> None:
    f = Fake(res(200, {"data": []}), res(200, {}), res(200, message()))
    c = f.client()
    c.messages.list(limit=5, before=datetime(2026, 12, 1, tzinfo=timezone.utc), conversation_id="cnv_1", from_="num_1")
    c.pricing.quote(to="+15550001111", category="service", in_service_window=True)
    c.messages.get("msg/1")
    assert dict(f.calls[0].url.params) == {"limit": "5", "before": "2026-12-01T00:00:00.000Z", "conversationId": "cnv_1", "from": "num_1"}
    assert dict(f.calls[1].url.params) == {"to": "+15550001111", "category": "service", "inServiceWindow": "true"}
    assert f.calls[2].url.raw_path == b"/v1/messages/msg%2F1"


def test_every_operation_method_and_path() -> None:
    f = Fake(*[res(200, {}) for _ in range(34)])
    c = f.client()
    c.messages.cancel("m")
    c.messages.erase("m")
    c.contacts.create(phone="+1", tags=["vip"])
    c.contacts.list(tag="vip", erased=True)
    c.contacts.get("c")
    c.contacts.update("c", name="Awa", fields={"shoe": None})
    c.contacts.delete("c")
    c.contacts.set_consent("c", consent="granted", opted_out=False)
    c.conversations.list(status="open", number_id="n")
    c.conversations.get("v", limit=3)
    c.conversations.close("v")
    c.conversations.handover("v", reason="asks for a person")
    c.templates.create(number_id="n", name="hello", language="en", category="utility", components=[])
    c.templates.list(status="approved")
    c.templates.get("t")
    c.templates.delete("t")
    c.campaigns.create(name="x", number_id="n", template_id="t", audience={"contactIds": ["c"]}, rate_per_minute=10)
    c.campaigns.list()
    c.campaigns.get("k")
    c.campaigns.launch("k")
    c.campaigns.pause("k")
    c.campaigns.cancel("k")
    c.files.upload(b"\x01\x02", name="menu.pdf")
    c.account.get()
    c.account.balance()
    c.numbers.list()
    c.wallet.get()
    c.webhook_endpoints.create(url="https://example.test/hook", events=["*"])
    c.webhook_endpoints.list()
    c.webhook_endpoints.verify("w")
    c.webhook_endpoints.delete("w")
    c.events.list(type="message.delivered")
    c.messages.list()
    c.pricing.quote(to="+1", category="marketing")
    got = [f"{r.method} {r.url.raw_path.decode()}" for r in f.calls]
    assert got == [
        "POST /v1/messages/m/cancel",
        "DELETE /v1/messages/m",
        "POST /v1/contacts",
        "GET /v1/contacts?tag=vip&erased=true",
        "GET /v1/contacts/c",
        "PATCH /v1/contacts/c",
        "DELETE /v1/contacts/c",
        "POST /v1/contacts/c/consent",
        "GET /v1/conversations?status=open&numberId=n",
        "GET /v1/conversations/v?limit=3",
        "POST /v1/conversations/v/close",
        "POST /v1/conversations/v/handover",
        "POST /v1/templates",
        "GET /v1/templates?status=approved",
        "GET /v1/templates/t",
        "DELETE /v1/templates/t",
        "POST /v1/campaigns",
        "GET /v1/campaigns",
        "GET /v1/campaigns/k",
        "POST /v1/campaigns/k/launch",
        "POST /v1/campaigns/k/pause",
        "POST /v1/campaigns/k/cancel",
        "POST /v1/files?name=menu.pdf",
        "GET /v1/account",
        "GET /v1/account/balance",
        "GET /v1/numbers",
        "GET /v1/wallet",
        "POST /v1/webhook-endpoints",
        "GET /v1/webhook-endpoints",
        "POST /v1/webhook-endpoints/w/verify",
        "DELETE /v1/webhook-endpoints/w",
        "GET /v1/events?type=message.delivered",
        "GET /v1/messages",
        "GET /v1/pricing/quote?to=%2B1&category=marketing",
    ]
    assert f.body(2) == {"phone": "+1", "tags": ["vip"]}
    assert f.body(5) == {"name": "Awa", "fields": {"shoe": None}}
    assert f.body(7) == {"consent": "granted", "optedOut": False}
    assert f.body(12) == {"numberId": "n", "name": "hello", "language": "en", "category": "utility", "components": []}
    assert f.body(16) == {"name": "x", "numberId": "n", "templateId": "t", "audience": {"contactIds": ["c"]}, "ratePerMinute": 10}


def test_upload_sends_raw_bytes_with_the_type() -> None:
    f = Fake(res(201, {"id": "fil_1"}), res(201, {"id": "fil_2"}), res(201, {"id": "fil_3"}))
    c = f.client()
    c.files.upload(b"\xff\xd8", name="photo.JPG")
    c.files.upload(b"x", name="note")
    c.files.upload(b"x", name="data.bin", content_type="application/pdf")
    assert f.calls[0].headers["content-type"] == "image/jpeg"
    assert f.calls[0].content == b"\xff\xd8"
    assert f.calls[1].headers["content-type"] == "application/octet-stream"
    assert f.calls[2].headers["content-type"] == "application/pdf"


@pytest.mark.parametrize(
    "status,kind",
    [(400, ValidationError), (422, ValidationError), (401, AuthenticationError), (403, PermissionError), (404, NotFoundError), (409, ConflictError), (402, ToutyeError)],
)
def test_error_mapping(status: int, kind: Type[ToutyeError]) -> None:
    f = Fake(res(status, {"error": {"code": "some_code", "message": "Plain words.", "field": "to"}}, {"x-request-id": "req_9"}))
    with pytest.raises(kind) as e:
        f.client().contacts.create(phone="+1")
    assert isinstance(e.value, ToutyeError)
    assert (e.value.status, e.value.code, e.value.message, e.value.field, e.value.request_id) == (status, "some_code", "Plain words.", "to", "req_9")
    assert str(e.value) == "Plain words."


def test_rate_limit_and_server_errors() -> None:
    f = Fake(res(429, {"error": {"code": "rate_limited", "message": "Too many."}}, {"retry-after": "7"}), res(503, {"error": {"code": "sending_stopped", "message": "Paused."}}))
    c = f.client()
    with pytest.raises(RateLimitError) as e:
        c.contacts.create(phone="+1")
    assert e.value.retry_after == 7
    with pytest.raises(ServerError, match="Paused."):
        c.contacts.create(phone="+1")


def test_body_that_is_not_json() -> None:
    f = Fake(httpx.Response(502, text="Bad Gateway"))
    with pytest.raises(ServerError) as e:
        f.client().contacts.create(phone="+1")
    assert e.value.message == "Bad Gateway" and e.value.code is None


def test_network_failure(connect_error: Exception) -> None:
    f = Fake(connect_error)
    with pytest.raises(ConnectionError) as e:
        f.client().contacts.create(phone="+1")
    assert e.value.status is None


def test_retries_a_get_on_5xx_and_connection_errors(connect_error: Exception) -> None:
    f = Fake(err(500), connect_error, res(200, {"data": []}))
    f.client().numbers.list()
    assert len(f.calls) == 3
    assert 0.375 <= f.waits[0] <= 0.5 and 0.75 <= f.waits[1] <= 1.0


def test_honours_retry_after() -> None:
    f = Fake(err(429, {"retry-after": "3"}), res(200, {}))
    f.client().account.get()
    assert f.waits == [3.0]


def test_gives_up_after_max_retries() -> None:
    f = Fake(err(502), err(503), err(504))
    with pytest.raises(ServerError):
        f.client().account.get()
    assert len(f.calls) == 3


def test_with_options_max_retries() -> None:
    f = Fake(err(500))
    with pytest.raises(ServerError):
        f.client().with_options(max_retries=0).account.get()
    assert len(f.calls) == 1


def test_retries_a_send_with_the_same_key(connect_error: Exception) -> None:
    f = Fake(err(503), connect_error, res(202, message()))
    f.client().messages.send(to="+1", type="text", text={"body": "once"})
    keys = {r.headers["idempotency-key"] for r in f.calls}
    assert len(f.calls) == 3 and len(keys) == 1
    assert {f.body(i)["idempotencyKey"] for i in range(3)} == keys


def test_no_retry_for_a_post_without_key(connect_error: Exception) -> None:
    f = Fake(err(500))
    with pytest.raises(ServerError):
        f.client().contacts.create(phone="+1")
    g = Fake(connect_error)
    with pytest.raises(ConnectionError):
        g.client().campaigns.launch("k")
    assert len(f.calls) == 1 and len(g.calls) == 1


def test_no_retry_for_4xx() -> None:
    f = Fake(err(404))
    with pytest.raises(NotFoundError):
        f.client().messages.get("nope")
    assert len(f.calls) == 1


def test_paging_follows_has_more() -> None:
    p1 = {"data": [message(id="a", createdAt="2026-12-09T10:00:03.000Z"), message(id="b", createdAt="2026-12-09T10:00:02.000Z")], "hasMore": True}
    p2 = {"data": [message(id="c", createdAt="2026-12-09T10:00:01.000Z")], "hasMore": False}
    f = Fake(res(200, p1), res(200, p2))
    ids = [m["id"] for m in f.client().messages.list_auto_paging(direction="out")]
    assert ids == ["a", "b", "c"]
    assert [(r.url.params.get("before"), r.url.params.get("beforeId")) for r in f.calls] == [(None, None), ("2026-12-09T10:00:02.000Z", "b")]
    assert all(r.url.params["direction"] == "out" for r in f.calls)


def test_paging_continues_after_a_short_page_while_has_more() -> None:
    f = Fake(res(200, {"data": [message(id="a")], "hasMore": True}), res(200, {"data": [message(id="b", createdAt="2026-12-09T09:00:00.000Z")], "hasMore": False}))
    assert [m["id"] for m in f.client().messages.list_auto_paging(limit=5)] == ["a", "b"]
    assert len(f.calls) == 2 and f.calls[1].url.params["beforeId"] == "a"


def test_paging_stops_on_has_more_false_with_a_limit_above_the_server_max() -> None:
    f = Fake(res(200, {"data": [message(id="a"), message(id="b")], "hasMore": False}))
    assert [m["id"] for m in f.client().messages.list_auto_paging(limit=1000)] == ["a", "b"]
    assert len(f.calls) == 1


def test_paging_events_by_created_and_id() -> None:
    f = Fake(res(200, {"data": [{"id": "e1", "type": "message.sent", "created": "2026-12-09T10:00:00.000Z", "data": {}}], "hasMore": True}), res(200, {"data": [], "hasMore": False}))
    assert [e["id"] for e in f.client().events.list_auto_paging()] == ["e1"]
    assert f.calls[1].url.params["before"] == "2026-12-09T10:00:00.000Z"
    assert f.calls[1].url.params["beforeId"] == "e1"


def test_paging_through_items_made_in_the_same_instant() -> None:
    at = "2026-12-09T10:00:00.000Z"
    f = Fake(res(200, {"data": [message(id="m3", createdAt=at), message(id="m2", createdAt=at)], "hasMore": True}), res(200, {"data": [message(id="m1", createdAt=at)], "hasMore": False}))
    assert [m["id"] for m in f.client().messages.list_auto_paging()] == ["m3", "m2", "m1"]
    assert [(r.url.params.get("before"), r.url.params.get("beforeId")) for r in f.calls] == [(None, None), (at, "m2")]


def test_before_id_is_sent() -> None:
    f = Fake(res(200, {"data": []}))
    f.client().contacts.list(before="2026-12-09T10:00:00.000Z", before_id="con_1")
    assert dict(f.calls[0].url.params) == {"before": "2026-12-09T10:00:00.000Z", "beforeId": "con_1"}


def test_unpaged_list_is_one_call() -> None:
    f = Fake(res(200, {"data": [{"id": "n1"}, {"id": "n2"}]}))
    ids: List[str] = [n["id"] for n in f.client().numbers.list_auto_paging()]
    assert ids == ["n1", "n2"] and len(f.calls) == 1


def test_templates_and_campaigns_are_paged() -> None:
    at = "2026-12-09T10:00:00.000Z"
    pages = [{"data": [{"id": "a", "createdAt": at}], "hasMore": True}, {"data": [{"id": "b", "createdAt": at}], "hasMore": False}]
    f = Fake(*[res(200, p) for p in pages + pages])
    assert [t["id"] for t in f.client().templates.list_auto_paging(status="approved")] == ["a", "b"]
    assert [c["id"] for c in f.client().campaigns.list_auto_paging()] == ["a", "b"]
    assert dict(f.calls[1].url.params) == {"status": "approved", "before": at, "beforeId": "a"}
    assert dict(f.calls[3].url.params) == {"before": at, "beforeId": "a"}


def test_paging_is_lazy() -> None:
    f = Fake(res(200, {"data": [message(id="a"), message(id="b")]}))
    it = f.client().messages.list_auto_paging()
    assert f.calls == []
    assert next(it)["id"] == "a"
    assert len(f.calls) == 1
