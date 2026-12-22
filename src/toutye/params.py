"""What the calls take, with the API's own field names (for nested values and send_batch)."""

from typing import Any, Dict, List

from typing_extensions import Literal, NotRequired, TypedDict

from ._core import DateLike

MessageType = Literal[
    "text", "image", "video", "audio", "document", "sticker", "location", "contacts", "interactive", "reaction", "template"
]

WebhookEventType = Literal[
    "message.received",
    "message.sent",
    "message.delivered",
    "message.read",
    "message.failed",
    "conversation.opened",
    "conversation.closed",
    "contact.opted_out",
    "contact.opted_in",
    "contact.erased",
    "contact.block_lifted",
    "template.status_changed",
    "campaign.finished",
    "number.status_changed",
    "number.quality_changed",
    "wallet.low_balance",
    "wallet.top_up_received",
]

Category = Literal["marketing", "utility", "authentication"]


class TextParams(TypedDict):
    body: str
    previewUrl: NotRequired[bool]


class MediaParams(TypedDict, total=False):
    #: The id of a file you uploaded with files.upload.
    fileId: str
    #: Or a public https link to the file.
    link: str
    caption: str
    filename: str


class LocationParams(TypedDict):
    latitude: float
    longitude: float
    name: NotRequired[str]
    address: NotRequired[str]


class ReactionParams(TypedDict):
    messageId: str
    emoji: str


class TemplateParams(TypedDict, total=False):
    """An approved template, by id or by name and language, with its blanks."""

    id: str
    name: str
    language: str
    parameters: List[str]
    components: List[Dict[str, Any]]


class ConsentParams(TypedDict):
    """States that this person agreed to marketing. Not with a test key."""

    #: How they agreed: where, and to what.
    note: str
    #: When they agreed; without it, now.
    at: NotRequired[DateLike]


class CampaignAudience(TypedDict, total=False):
    groupIds: List[str]
    contactIds: List[str]


# One message of messages.send_batch, with the API's field names.
SendMessageParams = TypedDict(
    "SendMessageParams",
    {
        "type": MessageType,
        "from": NotRequired[str],
        "to": NotRequired[str],
        "conversationId": NotRequired[str],
        "text": NotRequired[TextParams],
        "image": NotRequired[MediaParams],
        "video": NotRequired[MediaParams],
        "audio": NotRequired[MediaParams],
        "document": NotRequired[MediaParams],
        "sticker": NotRequired[MediaParams],
        "location": NotRequired[LocationParams],
        "contacts": NotRequired[List[Dict[str, Any]]],
        "interactive": NotRequired[Dict[str, Any]],
        "reaction": NotRequired[ReactionParams],
        "template": NotRequired[TemplateParams],
        "scheduledAt": NotRequired[DateLike],
        "consent": NotRequired[ConsentParams],
        "clientRef": NotRequired[str],
        "idempotencyKey": NotRequired[str],
    },
)

__all__ = [
    "MessageType",
    "WebhookEventType",
    "Category",
    "TextParams",
    "MediaParams",
    "LocationParams",
    "ReactionParams",
    "TemplateParams",
    "ConsentParams",
    "CampaignAudience",
    "SendMessageParams",
]
