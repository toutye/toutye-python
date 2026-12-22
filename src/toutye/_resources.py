from typing import TYPE_CHECKING, Any, Dict, Iterator, List, Mapping, Optional, Sequence, Union, cast
from urllib.parse import quote

from . import types as t
from ._core import DateLike, Query, compact, iso, new_key
from typing_extensions import Literal

from .params import (
    CampaignAudience,
    Category,
    ConsentParams,
    LocationParams,
    MediaParams,
    MessageType,
    ReactionParams,
    SendMessageParams,
    TemplateParams,
    TextParams,
    WebhookEventType,
)

if TYPE_CHECKING:
    from ._client import Toutye

def _id(value: str) -> str:
    return quote(value, safe="")


def _dates(query: Query, *keys: str) -> Query:
    return {k: (iso(v) if k in keys and v is not None else v) for k, v in query.items()}


def auto_page(client: "Toutye", path: str, query: Query, cursor: Optional[str]) -> Iterator[Any]:
    """Every item of a list, page after page.

    Paged lists answer ``hasMore``; while it is true the next page is asked with ``before`` = the
    ``cursor`` field of the last item (createdAt; created for events) and ``beforeId`` = its id.
    Numbers and webhook endpoints are not paged (cursor None): one call.
    """
    q = dict(query)
    while True:
        page: Mapping[str, Any] = client._request("GET", path, query=q)
        items: List[Any] = page["data"]
        yield from items
        if not next_before(q, page, cursor):
            return


def next_before(q: Query, page: Mapping[str, Any], cursor: Optional[str]) -> bool:
    """Set before and beforeId in q for the next page; False when there is none."""
    items: List[Any] = page.get("data") or []
    if cursor is None or page.get("hasMore") is not True or not items:
        return False
    last = cast(Mapping[str, Any], items[-1])
    if not last.get(cursor):
        return False
    q["before"] = last[cursor]
    q["beforeId"] = last.get("id")
    return True


def send_body(
    *,
    type: MessageType,
    to: Optional[str],
    from_: Optional[str],
    conversation_id: Optional[str],
    text: Optional[TextParams],
    image: Optional[MediaParams],
    video: Optional[MediaParams],
    audio: Optional[MediaParams],
    document: Optional[MediaParams],
    sticker: Optional[MediaParams],
    location: Optional[LocationParams],
    contacts: Optional[List[Dict[str, Any]]],
    interactive: Optional[Dict[str, Any]],
    reaction: Optional[ReactionParams],
    template: Optional[TemplateParams],
    scheduled_at: Optional[DateLike],
    consent: Optional[ConsentParams],
    client_ref: Optional[str],
    idempotency_key: str,
) -> Dict[str, Any]:
    body = compact(
        to=to,
        conversationId=conversation_id,
        type=type,
        text=text,
        image=image,
        video=video,
        audio=audio,
        document=document,
        sticker=sticker,
        location=location,
        contacts=contacts,
        interactive=interactive,
        reaction=reaction,
        template=template,
        scheduledAt=iso(scheduled_at) if scheduled_at is not None else None,
        consent=consent,
        clientRef=client_ref,
        idempotencyKey=idempotency_key,
    )
    if from_ is not None:
        body["from"] = from_
    return body


def message_query(**kw: Any) -> Query:
    q = compact(
        limit=kw["limit"],
        before=kw["before"],
        beforeId=kw["before_id"],
        status=kw["status"],
        direction=kw["direction"],
        conversationId=kw["conversation_id"],
        contactId=kw["contact_id"],
        clientRef=kw["client_ref"],
        since=kw["since"],
    )
    if kw["from_"] is not None:
        q["from"] = kw["from_"]
    return _dates(q, "before", "since")


class Messages:
    def __init__(self, client: "Toutye") -> None:
        self._client = client

    def send(
        self,
        *,
        type: MessageType,
        to: Optional[str] = None,
        from_: Optional[str] = None,
        conversation_id: Optional[str] = None,
        text: Optional[TextParams] = None,
        image: Optional[MediaParams] = None,
        video: Optional[MediaParams] = None,
        audio: Optional[MediaParams] = None,
        document: Optional[MediaParams] = None,
        sticker: Optional[MediaParams] = None,
        location: Optional[LocationParams] = None,
        contacts: Optional[List[Dict[str, Any]]] = None,
        interactive: Optional[Dict[str, Any]] = None,
        reaction: Optional[ReactionParams] = None,
        template: Optional[TemplateParams] = None,
        scheduled_at: Optional[DateLike] = None,
        client_ref: Optional[str] = None,
        idempotency_key: Optional[str] = None,
        consent: Optional[ConsentParams] = None,
    ) -> t.Message:
        """Send a message. An idempotency key is added when you give none, so a retry never sends twice.

        ``from_`` is the id of your number that sends (``from`` on the wire).
        """
        key = idempotency_key or new_key()
        body = send_body(
            type=type, to=to, from_=from_, conversation_id=conversation_id, text=text, image=image, video=video,
            audio=audio, document=document, sticker=sticker, location=location, contacts=contacts,
            interactive=interactive, reaction=reaction, template=template, scheduled_at=scheduled_at,
            consent=consent, client_ref=client_ref, idempotency_key=key,
        )  # fmt: skip
        return cast(t.Message, self._client._request("POST", "/v1/messages", json=body, headers={"Idempotency-Key": key}))

    def send_batch(self, messages: Sequence[SendMessageParams], *, idempotency_key: Optional[str] = None) -> t.BatchAnswer:
        """Send many messages, each a dict with the API's field names.

        The call's key covers each of them by its place in the list, so the same list with the same key
        sends once. A message with its own ``idempotencyKey`` keeps it.
        """
        headers = {"Idempotency-Key": idempotency_key or new_key()}
        return cast(t.BatchAnswer, self._client._request("POST", "/v1/messages/batch", json={"messages": list(messages)}, headers=headers))

    def list(
        self,
        *,
        limit: Optional[int] = None,
        before: Optional[DateLike] = None,
        before_id: Optional[str] = None,
        status: Optional[str] = None,
        direction: Optional[str] = None,
        from_: Optional[str] = None,
        conversation_id: Optional[str] = None,
        contact_id: Optional[str] = None,
        client_ref: Optional[str] = None,
        since: Optional[DateLike] = None,
    ) -> t.MessageList:
        """One page of messages, newest first."""
        q = message_query(**locals_but_self(locals()))
        return cast(t.MessageList, self._client._request("GET", "/v1/messages", query=q))

    def list_auto_paging(
        self,
        *,
        limit: Optional[int] = None,
        before: Optional[DateLike] = None,
        before_id: Optional[str] = None,
        status: Optional[str] = None,
        direction: Optional[str] = None,
        from_: Optional[str] = None,
        conversation_id: Optional[str] = None,
        contact_id: Optional[str] = None,
        client_ref: Optional[str] = None,
        since: Optional[DateLike] = None,
    ) -> Iterator[t.Message]:
        """Every message, page after page."""
        q = message_query(**locals_but_self(locals()))
        return auto_page(self._client, "/v1/messages", q, "createdAt")

    def get(self, message_id: str) -> t.Message:
        return cast(t.Message, self._client._request("GET", f"/v1/messages/{_id(message_id)}"))

    def cancel(self, message_id: str) -> t.Message:
        """Cancel a scheduled message before it goes to WhatsApp."""
        return cast(t.Message, self._client._request("POST", f"/v1/messages/{_id(message_id)}/cancel"))

    def erase(self, message_id: str) -> t.Message:
        """Erase a message's content."""
        return cast(t.Message, self._client._request("DELETE", f"/v1/messages/{_id(message_id)}"))


def locals_but_self(values: Dict[str, Any]) -> Dict[str, Any]:
    return {k: v for k, v in values.items() if k != "self"}


class Contacts:
    def __init__(self, client: "Toutye") -> None:
        self._client = client

    def create(
        self,
        *,
        phone: str,
        name: Optional[str] = None,
        email: Optional[str] = None,
        language: Optional[str] = None,
        fields: Optional[Dict[str, str]] = None,
        tags: Optional[List[str]] = None,
    ) -> t.Contact:
        body = compact(phone=phone, name=name, email=email, language=language, fields=fields, tags=tags)
        return cast(t.Contact, self._client._request("POST", "/v1/contacts", json=body))

    def list(
        self,
        *,
        limit: Optional[int] = None,
        before: Optional[DateLike] = None,
        before_id: Optional[str] = None,
        search: Optional[str] = None,
        tag: Optional[str] = None,
        phone: Optional[str] = None,
        erased: Optional[bool] = None,
    ) -> t.ContactList:
        """One page of contacts, newest first. ``erased=True``: only the people whose data was erased."""
        q = _dates(compact(limit=limit, before=before, beforeId=before_id, search=search, tag=tag, phone=phone, erased=erased), "before")
        return cast(t.ContactList, self._client._request("GET", "/v1/contacts", query=q))

    def list_auto_paging(
        self,
        *,
        limit: Optional[int] = None,
        before: Optional[DateLike] = None,
        before_id: Optional[str] = None,
        search: Optional[str] = None,
        tag: Optional[str] = None,
        phone: Optional[str] = None,
        erased: Optional[bool] = None,
    ) -> Iterator[t.Contact]:
        q = _dates(compact(limit=limit, before=before, beforeId=before_id, search=search, tag=tag, phone=phone, erased=erased), "before")
        return auto_page(self._client, "/v1/contacts", q, "createdAt")

    def get(self, contact_id: str) -> t.Contact:
        return cast(t.Contact, self._client._request("GET", f"/v1/contacts/{_id(contact_id)}"))

    def update(
        self,
        contact_id: str,
        *,
        name: Optional[str] = None,
        email: Optional[str] = None,
        language: Optional[str] = None,
        fields: Optional[Mapping[str, Optional[str]]] = None,
        tags: Optional[List[str]] = None,
    ) -> t.Contact:
        """Change what you give. In ``fields``, None removes a field and the others stay as they are."""
        body = compact(name=name, email=email, language=language, fields=fields, tags=tags)
        return cast(t.Contact, self._client._request("PATCH", f"/v1/contacts/{_id(contact_id)}", json=body))

    def delete(self, contact_id: str) -> t.ContactErase:
        """Ask to erase a person's data. It is done within minutes: the event contact.erased says when."""
        return cast(t.ContactErase, self._client._request("DELETE", f"/v1/contacts/{_id(contact_id)}"))

    def set_consent(
        self,
        contact_id: str,
        *,
        consent: Optional[str] = None,
        opted_out: Optional[bool] = None,
        proof: Optional[Dict[str, Any]] = None,
    ) -> t.Contact:
        """Record consent (``granted`` or ``withdrawn``) or an opt-out."""
        body = compact(consent=consent, optedOut=opted_out, proof=proof)
        return cast(t.Contact, self._client._request("POST", f"/v1/contacts/{_id(contact_id)}/consent", json=body))


class Conversations:
    def __init__(self, client: "Toutye") -> None:
        self._client = client

    @staticmethod
    def _query(**kw: Any) -> Query:
        q = compact(
            limit=kw["limit"], before=kw["before"], beforeId=kw["before_id"], status=kw["status"], numberId=kw["number_id"],
            contactId=kw["contact_id"], handler=kw["handler"],
        )  # fmt: skip
        return _dates(q, "before")

    def list(
        self,
        *,
        limit: Optional[int] = None,
        before: Optional[DateLike] = None,
        before_id: Optional[str] = None,
        status: Optional[str] = None,
        number_id: Optional[str] = None,
        contact_id: Optional[str] = None,
        handler: Optional[str] = None,
    ) -> t.ConversationList:
        q = self._query(**locals_but_self(locals()))
        return cast(t.ConversationList, self._client._request("GET", "/v1/conversations", query=q))

    def list_auto_paging(
        self,
        *,
        limit: Optional[int] = None,
        before: Optional[DateLike] = None,
        before_id: Optional[str] = None,
        status: Optional[str] = None,
        number_id: Optional[str] = None,
        contact_id: Optional[str] = None,
        handler: Optional[str] = None,
    ) -> Iterator[t.Conversation]:
        q = self._query(**locals_but_self(locals()))
        return auto_page(self._client, "/v1/conversations", q, "createdAt")

    def get(self, conversation_id: str, *, limit: Optional[int] = None) -> t.ConversationWithMessages:
        """A conversation with its latest messages (``limit`` of them). ``hasMore`` says that there are older ones."""
        path = f"/v1/conversations/{_id(conversation_id)}"
        return cast(t.ConversationWithMessages, self._client._request("GET", path, query=compact(limit=limit)))

    def close(self, conversation_id: str) -> t.Conversation:
        return cast(t.Conversation, self._client._request("POST", f"/v1/conversations/{_id(conversation_id)}/close"))

    def handover(self, conversation_id: str, *, reason: Optional[str] = None) -> t.Conversation:
        """Hand the conversation over to a person."""
        path = f"/v1/conversations/{_id(conversation_id)}/handover"
        return cast(t.Conversation, self._client._request("POST", path, json=compact(reason=reason)))


class Templates:
    def __init__(self, client: "Toutye") -> None:
        self._client = client

    def create(
        self, *, number_id: str, name: str, language: str, category: Category, components: List[Dict[str, Any]]
    ) -> t.Template:
        body = {"numberId": number_id, "name": name, "language": language, "category": category, "components": components}
        return cast(t.Template, self._client._request("POST", "/v1/templates", json=body))

    def list(
        self,
        *,
        status: Optional[str] = None,
        language: Optional[str] = None,
        name: Optional[str] = None,
        limit: Optional[int] = None,
        before: Optional[DateLike] = None,
        before_id: Optional[str] = None,
    ) -> t.TemplateList:
        q = _dates(compact(status=status, language=language, name=name, limit=limit, before=before, beforeId=before_id), "before")
        return cast(t.TemplateList, self._client._request("GET", "/v1/templates", query=q))

    def list_auto_paging(
        self,
        *,
        status: Optional[str] = None,
        language: Optional[str] = None,
        name: Optional[str] = None,
        limit: Optional[int] = None,
        before: Optional[DateLike] = None,
        before_id: Optional[str] = None,
    ) -> Iterator[t.Template]:
        q = _dates(compact(status=status, language=language, name=name, limit=limit, before=before, beforeId=before_id), "before")
        return auto_page(self._client, "/v1/templates", q, "createdAt")

    def get(self, template_id: str) -> t.Template:
        return cast(t.Template, self._client._request("GET", f"/v1/templates/{_id(template_id)}"))

    def delete(self, template_id: str) -> t.Deleted:
        return cast(t.Deleted, self._client._request("DELETE", f"/v1/templates/{_id(template_id)}"))


class Campaigns:
    def __init__(self, client: "Toutye") -> None:
        self._client = client

    def create(
        self,
        *,
        name: str,
        number_id: str,
        template_id: str,
        audience: CampaignAudience,
        variables: Optional[Dict[str, str]] = None,
        scheduled_at: Optional[DateLike] = None,
        rate_per_minute: Optional[int] = None,
    ) -> t.Campaign:
        body = compact(
            name=name, numberId=number_id, templateId=template_id, variables=variables, audience=audience,
            scheduledAt=iso(scheduled_at) if scheduled_at is not None else None, ratePerMinute=rate_per_minute,
        )  # fmt: skip
        return cast(t.Campaign, self._client._request("POST", "/v1/campaigns", json=body))

    def list(
        self,
        *,
        status: Optional[str] = None,
        limit: Optional[int] = None,
        before: Optional[DateLike] = None,
        before_id: Optional[str] = None,
    ) -> t.CampaignList:
        q = _dates(compact(status=status, limit=limit, before=before, beforeId=before_id), "before")
        return cast(t.CampaignList, self._client._request("GET", "/v1/campaigns", query=q))

    def list_auto_paging(
        self,
        *,
        status: Optional[str] = None,
        limit: Optional[int] = None,
        before: Optional[DateLike] = None,
        before_id: Optional[str] = None,
    ) -> Iterator[t.Campaign]:
        q = _dates(compact(status=status, limit=limit, before=before, beforeId=before_id), "before")
        return auto_page(self._client, "/v1/campaigns", q, "createdAt")

    def get(self, campaign_id: str) -> t.Campaign:
        return cast(t.Campaign, self._client._request("GET", f"/v1/campaigns/{_id(campaign_id)}"))

    def launch(self, campaign_id: str) -> t.Campaign:
        return cast(t.Campaign, self._client._request("POST", f"/v1/campaigns/{_id(campaign_id)}/launch"))

    def pause(self, campaign_id: str) -> t.Campaign:
        return cast(t.Campaign, self._client._request("POST", f"/v1/campaigns/{_id(campaign_id)}/pause"))

    def cancel(self, campaign_id: str) -> t.Campaign:
        """Stop a scheduled, running or paused campaign for good."""
        return cast(t.Campaign, self._client._request("POST", f"/v1/campaigns/{_id(campaign_id)}/cancel"))


_TYPES = {
    "jpg": "image/jpeg",
    "jpeg": "image/jpeg",
    "png": "image/png",
    "webp": "image/webp",
    "gif": "image/gif",
    "mp4": "video/mp4",
    "3gp": "video/3gpp",
    "mp3": "audio/mpeg",
    "ogg": "audio/ogg",
    "opus": "audio/ogg",
    "aac": "audio/aac",
    "amr": "audio/amr",
    "m4a": "audio/mp4",
    "pdf": "application/pdf",
}


def guess_type(name: str) -> str:
    """A file's type from its name, else application/octet-stream."""
    ext = name.rsplit(".", 1)[-1].lower() if "." in name else ""
    return _TYPES.get(ext, "application/octet-stream")


class Files:
    def __init__(self, client: "Toutye") -> None:
        self._client = client

    def upload(self, file: Union[bytes, bytearray, memoryview], *, name: str, content_type: Optional[str] = None) -> t.File:
        """Upload a file: its bytes are the body, with its type as Content-Type. Use the id as fileId."""
        return cast(
            t.File,
            self._client._request(
                "POST", "/v1/files", query={"name": name}, content=bytes(file), content_type=content_type or guess_type(name)
            ),
        )


class Account:
    def __init__(self, client: "Toutye") -> None:
        self._client = client

    def get(self) -> t.Account:
        return cast(t.Account, self._client._request("GET", "/v1/account"))

    def balance(self) -> t.Balance:
        return cast(t.Balance, self._client._request("GET", "/v1/account/balance"))


class Numbers:
    def __init__(self, client: "Toutye") -> None:
        self._client = client

    def list(self) -> t.NumberList:
        return cast(t.NumberList, self._client._request("GET", "/v1/numbers"))

    def list_auto_paging(self) -> Iterator[t.Number]:
        """All numbers (this list is not paged: one call)."""
        return auto_page(self._client, "/v1/numbers", {}, None)


class Wallet:
    def __init__(self, client: "Toutye") -> None:
        self._client = client

    def get(self) -> t.Wallet:
        return cast(t.Wallet, self._client._request("GET", "/v1/wallet"))


class Pricing:
    def __init__(self, client: "Toutye") -> None:
        self._client = client

    def quote(
        self, *, to: str, category: str, in_service_window: Optional[bool] = None, number_id: Optional[str] = None
    ) -> t.PriceQuote:
        """The price of one message to this phone, in micros."""
        q = compact(to=to, category=category, inServiceWindow=in_service_window, numberId=number_id)
        return cast(t.PriceQuote, self._client._request("GET", "/v1/pricing/quote", query=q))


class WebhookEndpoints:
    def __init__(self, client: "Toutye") -> None:
        self._client = client

    def create(self, *, url: str, events: Sequence[Union[WebhookEventType, Literal["*"]]]) -> t.WebhookEndpointCreated:
        """Add an address. The answer carries its signing secret, once."""
        body = {"url": url, "events": list(events)}
        return cast(t.WebhookEndpointCreated, self._client._request("POST", "/v1/webhook-endpoints", json=body))

    def list(self) -> t.WebhookEndpointList:
        return cast(t.WebhookEndpointList, self._client._request("GET", "/v1/webhook-endpoints"))

    def list_auto_paging(self) -> Iterator[t.WebhookEndpoint]:
        """All addresses (this list is not paged: one call)."""
        return auto_page(self._client, "/v1/webhook-endpoints", {}, None)

    def verify(self, endpoint_id: str) -> t.WebhookEndpoint:
        """Prove ownership again: Toutye posts a challenge that your address echoes."""
        return cast(t.WebhookEndpoint, self._client._request("POST", f"/v1/webhook-endpoints/{_id(endpoint_id)}/verify"))

    def delete(self, endpoint_id: str) -> t.WebhookEndpointDeleted:
        """Remove an address. The answer says how many waiting events it will not get."""
        return cast(t.WebhookEndpointDeleted, self._client._request("DELETE", f"/v1/webhook-endpoints/{_id(endpoint_id)}"))


class Events:
    def __init__(self, client: "Toutye") -> None:
        self._client = client

    def list(
        self, *, limit: Optional[int] = None, before: Optional[DateLike] = None, before_id: Optional[str] = None, type: Optional[WebhookEventType] = None
    ) -> t.EventList:
        q = _dates(compact(limit=limit, before=before, beforeId=before_id, type=type), "before")
        return cast(t.EventList, self._client._request("GET", "/v1/events", query=q))

    def list_auto_paging(
        self, *, limit: Optional[int] = None, before: Optional[DateLike] = None, before_id: Optional[str] = None, type: Optional[WebhookEventType] = None
    ) -> Iterator[t.Event]:
        """Every event, paged on its ``created`` time and id."""
        q = _dates(compact(limit=limit, before=before, beforeId=before_id, type=type), "before")
        return auto_page(self._client, "/v1/events", q, "created")
