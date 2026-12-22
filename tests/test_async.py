import asyncio
import re
from typing import List

import httpx
import pytest

from conftest import Fake, err, message, res
from toutye import ConnectionError, NotFoundError, ServerError, __version__

UUID = re.compile(r"^[0-9a-f-]{36}$")


def test_async_send_and_get() -> None:
    async def run() -> None:
        f = Fake(res(202, message()), res(200, message(status="delivered")))
        async with f.async_client() as c:
            m = await c.messages.send(to="+1", type="text", text={"body": "hi"})
            got = await c.messages.get(m["id"])
        assert got["status"] == "delivered"
        assert UUID.match(f.calls[0].headers["idempotency-key"])
        assert f.calls[0].headers["user-agent"] == f"toutye-python/{__version__}"
        assert f.calls[1].url.path == "/v1/messages/msg_1"

    asyncio.run(run())


def test_async_retries_send_with_same_key() -> None:
    async def run() -> None:
        f = Fake(err(503), httpx.ConnectError("refused"), res(202, message()))
        await f.async_client().messages.send(to="+1", type="text", text={"body": "once"})
        assert len(f.calls) == 3 and len({r.headers["idempotency-key"] for r in f.calls}) == 1
        assert len(f.waits) == 2

    asyncio.run(run())


def test_async_errors() -> None:
    async def run() -> None:
        f = Fake(err(404), err(500), httpx.ConnectError("refused"))
        c = f.async_client()
        with pytest.raises(NotFoundError):
            await c.messages.get("nope")
        with pytest.raises(ServerError):
            await c.contacts.create(phone="+1")
        with pytest.raises(ConnectionError):
            await c.campaigns.launch("k")
        assert len(f.calls) == 3

    asyncio.run(run())


def test_async_paging() -> None:
    async def run() -> None:
        f = Fake(
            res(200, {"data": [message(id="a", createdAt="2026-12-09T10:00:02.000Z")], "hasMore": True}),
            res(200, {"data": [message(id="b", createdAt="2026-12-09T10:00:01.000Z")], "hasMore": True}),
            res(200, {"data": [], "hasMore": False}),
        )
        ids: List[str] = [m["id"] async for m in f.async_client().messages.list_auto_paging()]
        assert ids == ["a", "b"]
        assert f.calls[2].url.params["before"] == "2026-12-09T10:00:01.000Z"
        assert f.calls[2].url.params["beforeId"] == "b"

    asyncio.run(run())
