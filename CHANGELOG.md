# Changelog

## 1.1.0 — 2026-12-22

- New: `campaigns.cancel` stops a scheduled, running or paused campaign.
- New: `campaigns.list` and `templates.list` are paged (`limit`, `before`, `before_id`, `hasMore`), and their
  `list_auto_paging` walks every page.
- New: `contacts.list(erased=True)` lists the people whose data was erased; `erasedAt` on a contact says when.
- New: `consent` on a message, and `None` in `contacts.update(fields=...)` to remove a field.
- New events: `contact.erased` and `contact.block_lifted`. Every event carries `livemode`.
- New fields: `hasMore` on a conversation, `mode` on a webhook endpoint, `stopReason` on a campaign, `username` on a
  contact, `newPeoplePerDay`, `newPeopleLeft` and `limitKnown` on a number, and `numberId` and `clientRef` on message
  events. Deleting a webhook endpoint answers with `eventsNotSent`.
- Changed types: `phone` can be `None`, as the API already sends it for a person who shares no phone.
- Fixed: `messages.send_batch` with your own `idempotency_key` sent the messages again when called twice: the library
  gave each message a new random key. The call's key now covers every message without a key of its own.
- The webhook example answers the `endpoint.verification` challenge, so an address can be verified.
- Keys are shown as they are: `tt_live_` and `tt_test_`.
- The staging address is gone from the documentation: it does not exist.

## 1.0.0 — 2026-12-09

First release: every operation of the Toutye API (messages, contacts, conversations, templates,
campaigns, files, account, numbers, wallet, pricing, webhook endpoints, events), sync and async
clients, typed models, typed errors, retries with idempotency keys, auto-paging lists and webhook
signature checks.
