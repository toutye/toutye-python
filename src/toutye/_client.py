import asyncio
import time
from typing import Any, Callable, Mapping, Optional

import httpx

from . import webhooks as _webhooks
from ._async_resources import (
    AsyncAccount,
    AsyncCampaigns,
    AsyncContacts,
    AsyncConversations,
    AsyncEvents,
    AsyncFiles,
    AsyncMessages,
    AsyncNumbers,
    AsyncPricing,
    AsyncTemplates,
    AsyncWallet,
    AsyncWebhookEndpoints,
)
from ._core import MAX_RETRY_AFTER, BaseClient, backoff, clean_query, parse_retry_after
from ._resources import (
    Account,
    Campaigns,
    Contacts,
    Conversations,
    Events,
    Files,
    Messages,
    Numbers,
    Pricing,
    Templates,
    Wallet,
    WebhookEndpoints,
)

__all__ = ["Toutye", "AsyncToutye"]


class Toutye(BaseClient):
    """The Toutye API client.

    >>> from toutye import Toutye
    >>> client = Toutye()  # reads TOUTYE_API_KEY
    >>> client.messages.send(to="+2250700000000", type="text", text={"body": "Hello"})
    """

    #: Check webhook deliveries: ``Toutye.webhooks.verify(raw_body, headers, secret)``.
    webhooks = _webhooks

    def __init__(
        self,
        api_key: Optional[str] = None,
        *,
        base_url: Optional[str] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        http_client: Optional[httpx.Client] = None,
    ) -> None:
        """
        :param api_key: your API key; defaults to the TOUTYE_API_KEY environment variable.
        :param base_url: defaults to https://api.toutye.com (staging: https://api.staging.toutye.com).
        :param timeout: seconds to wait for each attempt; default 30.
        :param max_retries: retries after a 429, a 5xx or a connection error; default 2.
        :param http_client: your own httpx.Client (proxies, transports, tests).
        """
        super().__init__(api_key, base_url, timeout, max_retries)
        self._http = http_client or httpx.Client()
        self._owns_http = http_client is None
        self._sleep: Callable[[float], None] = time.sleep
        self.messages = Messages(self)
        self.contacts = Contacts(self)
        self.conversations = Conversations(self)
        self.templates = Templates(self)
        self.campaigns = Campaigns(self)
        self.files = Files(self)
        self.account = Account(self)
        self.numbers = Numbers(self)
        self.wallet = Wallet(self)
        self.pricing = Pricing(self)
        self.webhook_endpoints = WebhookEndpoints(self)
        self.events = Events(self)

    def with_options(self, *, timeout: Optional[float] = None, max_retries: Optional[int] = None) -> "Toutye":
        """A copy of this client with other options, sharing its connection pool."""
        c = Toutye(
            self.api_key,
            base_url=self.base_url,
            timeout=self.timeout if timeout is None else timeout,
            max_retries=self.max_retries if max_retries is None else max_retries,
            http_client=self._http,
        )
        c._sleep = self._sleep
        return c

    def close(self) -> None:
        if self._owns_http:
            self._http.close()

    def __enter__(self) -> "Toutye":
        return self

    def __exit__(self, *exc: object) -> None:
        self.close()

    def _request(
        self,
        method: str,
        path: str,
        *,
        query: Optional[Mapping[str, Any]] = None,
        json: Any = None,
        content: Optional[bytes] = None,
        content_type: Optional[str] = None,
        headers: Optional[Mapping[str, str]] = None,
    ) -> Any:
        h = self._headers(headers)
        if content_type:
            h["Content-Type"] = content_type
        retryable = self._retryable(method, h)
        url = self.base_url + path
        params = clean_query(query or {})
        attempt = 0
        while True:
            can_retry = retryable and attempt < self.max_retries
            try:
                res = self._http.request(
                    method, url, params=params, json=json, content=content, headers=h, timeout=self.timeout
                )
            except httpx.TransportError as exc:
                if can_retry:
                    self._sleep(backoff(attempt))
                    attempt += 1
                    continue
                raise self._connection_error(exc) from exc
            if res.is_success:
                return self._body(res)
            if can_retry and (res.status_code == 429 or res.status_code >= 500):
                wait = parse_retry_after(res.headers.get("retry-after"))
                self._sleep(min(wait, MAX_RETRY_AFTER) if wait is not None else backoff(attempt))
                attempt += 1
                continue
            raise self._error(res)


class AsyncToutye(BaseClient):
    """The Toutye API client for asyncio: the same calls as Toutye, awaited.

    >>> from toutye import AsyncToutye
    >>> async with AsyncToutye() as client:
    ...     await client.messages.send(to="+2250700000000", type="text", text={"body": "Hello"})
    """

    webhooks = _webhooks

    def __init__(
        self,
        api_key: Optional[str] = None,
        *,
        base_url: Optional[str] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        http_client: Optional[httpx.AsyncClient] = None,
    ) -> None:
        super().__init__(api_key, base_url, timeout, max_retries)
        self._http = http_client or httpx.AsyncClient()
        self._owns_http = http_client is None
        self._sleep: Callable[[float], Any] = asyncio.sleep
        self.messages = AsyncMessages(self)
        self.contacts = AsyncContacts(self)
        self.conversations = AsyncConversations(self)
        self.templates = AsyncTemplates(self)
        self.campaigns = AsyncCampaigns(self)
        self.files = AsyncFiles(self)
        self.account = AsyncAccount(self)
        self.numbers = AsyncNumbers(self)
        self.wallet = AsyncWallet(self)
        self.pricing = AsyncPricing(self)
        self.webhook_endpoints = AsyncWebhookEndpoints(self)
        self.events = AsyncEvents(self)

    def with_options(self, *, timeout: Optional[float] = None, max_retries: Optional[int] = None) -> "AsyncToutye":
        """A copy of this client with other options, sharing its connection pool."""
        c = AsyncToutye(
            self.api_key,
            base_url=self.base_url,
            timeout=self.timeout if timeout is None else timeout,
            max_retries=self.max_retries if max_retries is None else max_retries,
            http_client=self._http,
        )
        c._sleep = self._sleep
        return c

    async def close(self) -> None:
        if self._owns_http:
            await self._http.aclose()

    async def __aenter__(self) -> "AsyncToutye":
        return self

    async def __aexit__(self, *exc: object) -> None:
        await self.close()

    async def _request(
        self,
        method: str,
        path: str,
        *,
        query: Optional[Mapping[str, Any]] = None,
        json: Any = None,
        content: Optional[bytes] = None,
        content_type: Optional[str] = None,
        headers: Optional[Mapping[str, str]] = None,
    ) -> Any:
        h = self._headers(headers)
        if content_type:
            h["Content-Type"] = content_type
        retryable = self._retryable(method, h)
        url = self.base_url + path
        params = clean_query(query or {})
        attempt = 0
        while True:
            can_retry = retryable and attempt < self.max_retries
            try:
                res = await self._http.request(
                    method, url, params=params, json=json, content=content, headers=h, timeout=self.timeout
                )
            except httpx.TransportError as exc:
                if can_retry:
                    await self._sleep(backoff(attempt))
                    attempt += 1
                    continue
                raise self._connection_error(exc) from exc
            if res.is_success:
                return self._body(res)
            if can_retry and (res.status_code == 429 or res.status_code >= 500):
                wait = parse_retry_after(res.headers.get("retry-after"))
                await self._sleep(min(wait, MAX_RETRY_AFTER) if wait is not None else backoff(attempt))
                attempt += 1
                continue
            raise self._error(res)
