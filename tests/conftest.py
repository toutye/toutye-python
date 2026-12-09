import json
from typing import Any, Callable, Dict, List, Optional, Union

import httpx
import pytest

from toutye import AsyncToutye, Toutye

Answer = Union[httpx.Response, Exception, Callable[[httpx.Request], httpx.Response]]


class Fake:
    """A fake HTTP layer: answers in order, records each request and each wait."""

    def __init__(self, *answers: Answer) -> None:
        self.answers: List[Answer] = list(answers)
        self.calls: List[httpx.Request] = []
        self.waits: List[float] = []

    def handler(self, request: httpx.Request) -> httpx.Response:
        request.read()
        self.calls.append(request)
        if not self.answers:
            raise AssertionError("no more answers")
        a = self.answers.pop(0)
        if isinstance(a, Exception):
            raise a
        if callable(a):
            return a(request)
        return a

    def client(self) -> Toutye:
        c = Toutye("tk_test_123", base_url="https://api.example.test/", http_client=httpx.Client(transport=httpx.MockTransport(self.handler)))
        c._sleep = self.waits.append
        return c

    def async_client(self) -> AsyncToutye:
        async def handler(request: httpx.Request) -> httpx.Response:
            return self.handler(request)

        c = AsyncToutye("tk_test_123", base_url="https://api.example.test/", http_client=httpx.AsyncClient(transport=httpx.MockTransport(handler)))

        async def sleep(s: float) -> None:
            self.waits.append(s)

        c._sleep = sleep
        return c

    def body(self, i: int) -> Any:
        return json.loads(self.calls[i].content)


def res(status: int, body: Any = None, headers: Optional[Dict[str, str]] = None) -> httpx.Response:
    return httpx.Response(status, json=body if body is not None else {}, headers=headers)


def err(status: int, headers: Optional[Dict[str, str]] = None) -> httpx.Response:
    return res(status, {"error": {"code": "x", "message": "x"}}, headers)


def message(**over: Any) -> Dict[str, Any]:
    m = {
        "id": "msg_1", "conversationId": None, "contactId": None, "from": "num_1", "to": "+15550001111",
        "direction": "out", "type": "text", "content": {"body": "hi"}, "status": "queued", "error": None,
        "category": None, "priceMicros": None, "source": "api", "clientRef": None, "scheduledAt": None,
        "sentAt": None, "deliveredAt": None, "readAt": None, "failedAt": None, "erasedAt": None,
        "createdAt": "2026-12-09T10:00:00.000Z",
    }  # fmt: skip
    m.update(over)
    return m


@pytest.fixture
def connect_error() -> Exception:
    return httpx.ConnectError("connection refused")
