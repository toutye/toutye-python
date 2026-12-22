# Toutye for Python

The official library for the [Toutye API](https://api.toutye.com/openapi.json): send and receive
WhatsApp messages, manage contacts, templates and campaigns, and check webhooks. Python 3.10 or
later, fully typed, sync and async.

## Install

```sh
pip install toutye
```

## Send a text

```python
from toutye import Toutye

client = Toutye()  # reads TOUTYE_API_KEY; or Toutye("your key")

message = client.messages.send(
    from_="num_...",  # the id of your number (client.numbers.list()); "from" on the wire
    to="+2250700000000",
    type="text",
    text={"body": "Your order is ready."},
)
print(message["id"], message["status"])  # msg_... queued

later = client.messages.get(message["id"])  # sent, delivered, read or failed
```

WhatsApp lets you send free text only within 24 hours of the person's last message. Outside that
window, send an approved template.

Call arguments are snake_case (`conversation_id`, `scheduled_at`, `client_ref`); the library sends
them under the API's names (`conversationId` ...). Answers are typed dicts (`toutye.types`) with
the API's own field names, and nested values you pass (`text`, `template` ...) use those names
too.

## Send a template

```python
client.messages.send(
    from_="num_...",
    to="+2250700000000",
    type="template",
    template={"name": "order_ready", "language": "fr", "parameters": ["Awa", "A-1042"]},
)
```

## Async

```python
from toutye import AsyncToutye

async with AsyncToutye() as client:
    await client.messages.send(to="+2250700000000", type="text", text={"body": "Hello"})
    async for m in client.messages.list_auto_paging(direction="in"):
        print(m["id"])
```

## Lists

A list call returns one page, newest first: `{"data": [...], "hasMore": ...}`. While `hasMore` is
true, ask for the next page with `before` (the `createdAt` of the last item you have) and
`before_id` (its `id`); events use their `created` time. `list_auto_paging` walks every page for
you:

```python
page = client.messages.list(limit=50, direction="in")

for m in client.messages.list_auto_paging(direction="in"):
    print(m["id"], m["status"])
```

Numbers and webhook endpoints are not paged: their `list_auto_paging` makes one call. A conversation
from `conversations.get` holds its latest messages; when its `hasMore` is true, ask for the older
ones with `messages.list(conversation_id=..., before=..., before_id=...)`, from the first message
you have.

## Check a webhook

Toutye signs each delivery. Pass the raw body, exactly as received, with the headers and your
endpoint's signing secret. You get the typed event, or a `SignatureError`.

```python
from flask import Flask, request
from toutye import SignatureError, webhooks

app = Flask(__name__)

@app.post("/toutye")
def toutye_webhook():
    try:
        event = webhooks.verify(request.get_data(), request.headers, os.environ["TOUTYE_WEBHOOK_SECRET"])
    except SignatureError:
        return "", 400
    if event["type"] == "endpoint.verification":
        return {"challenge": event["data"]["challenge"]}
    if event["type"] == "message.delivered":
        print(event["data"]["messageId"])
    return "", 200
```

When you add the address or press Verify, Toutye posts `endpoint.verification`: answer 200 with its
`challenge`, as above, or the address stays unverified and gets no events.

The check: `Toutye-Timestamp` is Unix seconds; `Toutye-Signature` is `v1=<hex>`, or several
separated by commas while a secret change overlaps; hex is HMAC-SHA256 of
`<timestamp>.<raw body>` with the secret. A timestamp more than `tolerance` seconds (default 300)
from now is refused. Event ids repeat when a delivery is retried: skip ids you have seen. An event
of a type this version does not know is returned as it came. On `contact.erased`, erase your own
copy of that person too.

## Errors

Every error is a `ToutyeError` with `status`, `code` (stable, build on it), `message` (the API's
own words), `field` and `request_id` (the answer's `X-Request-Id`: quote it to Toutye support).

| Status | Class |
| --- | --- |
| 400, 422 | `ValidationError` |
| 401 | `AuthenticationError` |
| 403 | `PermissionError` |
| 404 | `NotFoundError` |
| 409 | `ConflictError` |
| 429 | `RateLimitError` (with `retry_after`, seconds) |
| 5xx | `ServerError` |
| no answer | `ConnectionError` |
| other (402 wallet empty, 413 file too big) | `ToutyeError` |

`PermissionError` and `ConnectionError` are Toutye's own classes: import them from `toutye`.

```python
import toutye

try:
    client.messages.get("msg_missing")
except toutye.NotFoundError:
    print("no such message")
except toutye.ToutyeError as e:
    print(e.status, e.code, e.message)
```

## Retries and sending once

The library retries a 429 (after its `Retry-After`), a 5xx and a connection error, waiting 0.5 s,
then 1 s, 2 s ... (at most 8 s), up to `max_retries` times. It retries only calls that cannot act
twice: GET, DELETE, and POSTs that carry an `Idempotency-Key`. `messages.send` and
`messages.send_batch` add a random key when you give none, so a retry never sends twice. A batch's
key covers each message by its place in the list; a message may also carry its own
`idempotencyKey`. Give your own key to make your retries safe too:

```python
client.messages.send(to=to, type="text", text={"body": "Hi"}, idempotency_key="order-1042")
```

## Options

```python
client = Toutye(
    "your key",                          # default: os.environ["TOUTYE_API_KEY"]
    base_url="https://api.toutye.com",   # the default
    timeout=30.0,                        # seconds per attempt
    max_retries=2,
    http_client=httpx.Client(...),       # your own httpx client
)
quick = client.with_options(timeout=5, max_retries=0)
```

A `tt_live_` key sends real messages; a `tt_test_` key only reaches your test phones.

Money is an integer count of micros (1,000,000 micros = 1 unit of your wallet currency). Times
are ISO 8601 strings; where you pass a time you may also pass a `datetime` (naive means UTC).

## Files

```python
from pathlib import Path

f = client.files.upload(Path("menu.pdf").read_bytes(), name="menu.pdf")
client.messages.send(to=to, type="document", document={"fileId": f["id"], "filename": "menu.pdf"})
```

The bytes are the request body, with the file's type as `Content-Type` (from `content_type`, or
guessed from the name).

## Example

`examples/send.py` sends a real text and waits for it to be delivered:

```sh
TOUTYE_API_KEY=... TOUTYE_TO=+15550001111 python examples/send.py
```

## Licence

MIT
