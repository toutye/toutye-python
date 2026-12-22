"""Models of the Toutye API, generated from its OpenAPI description (component schemas).

Each model is a TypedDict keyed by the API's own field names. Times are ISO 8601 strings.
Money is an integer count of micros (1,000,000 = 1 unit of the wallet currency).
"""

from typing import Any, Dict, List, Optional, Union

from typing_extensions import Literal, NotRequired, TypedDict

ErrorBodyDetail = TypedDict(
    'ErrorBodyDetail',
    {
        'code': str,
        'message': str,
        'field': NotRequired[str],
    },
)

# An error: a stable code and a plain message.
ErrorBody = TypedDict(
    'ErrorBody',
    {
        'error': "ErrorBodyDetail",
    },
)

# Why it failed, when it failed.
MessageError = TypedDict(
    'MessageError',
    {
        'code': str,
        'message': Optional[str],
    },
)

# A WhatsApp message, sent or received.
Message = TypedDict(
    'Message',
    {
        'id': str,
        'conversationId': Optional[str],
        'contactId': Optional[str],
        'from': str,
        'to': Optional[str],
        'direction': str,
        'type': str,
        'content': Optional[Dict[str, Any]],
        'status': str,
        'error': Optional["MessageError"],
        'category': Optional[str],
        'priceMicros': Optional[int],
        'source': str,
        'clientRef': Optional[str],
        'scheduledAt': Optional[str],
        'sentAt': Optional[str],
        'deliveredAt': Optional[str],
        'readAt': Optional[str],
        'failedAt': Optional[str],
        'erasedAt': Optional[str],
        'createdAt': str,
    },
)

# Messages, newest first.
MessageList = TypedDict(
    'MessageList',
    {
        'data': List["Message"],
        'hasMore': bool,
    },
)

BatchResultOk = TypedDict(
    'BatchResultOk',
    {
        'index': int,
        'ok': Literal[True],
        'message': "Message",
    },
)

BatchResultErrorError = TypedDict(
    'BatchResultErrorError',
    {
        'code': str,
        'message': str,
        'field': NotRequired[str],
    },
)

BatchResultError = TypedDict(
    'BatchResultError',
    {
        'index': int,
        'ok': Literal[False],
        'error': "BatchResultErrorError",
    },
)

# What happened to each message of a batch.
BatchAnswer = TypedDict(
    'BatchAnswer',
    {
        'accepted': int,
        'refused': int,
        'results': List["BatchResult"],
    },
)

# A person you message.
Contact = TypedDict(
    'Contact',
    {
        'id': str,
        'phone': Optional[str],
        'username': Optional[str],
        'name': Optional[str],
        'email': Optional[str],
        'language': Optional[str],
        'country': Optional[str],
        'fields': Dict[str, str],
        'tags': List[str],
        'consent': str,
        'optedOut': bool,
        'restricted': bool,
        'lastSeenAt': Optional[str],
        'erasedAt': Optional[str],
        'createdAt': str,
        'updatedAt': str,
    },
)

# Contacts, newest first.
ContactList = TypedDict(
    'ContactList',
    {
        'data': List["Contact"],
        'hasMore': bool,
    },
)

# An erase request, done within minutes.
ContactErase = TypedDict(
    'ContactErase',
    {
        'id': str,
        'erase': Literal['requested'],
        'requestId': str,
    },
)

# The person's phone (null when WhatsApp shares none), username and name.
ConversationContact = TypedDict(
    'ConversationContact',
    {
        'phone': Optional[str],
        'username': Optional[str],
        'name': Optional[str],
    },
)

# A conversation with one person on one of your numbers.
Conversation = TypedDict(
    'Conversation',
    {
        'id': str,
        'numberId': str,
        'contactId': str,
        'contact': "ConversationContact",
        'status': str,
        'handler': str,
        'assigneeId': Optional[str],
        'teamId': Optional[str],
        'priority': str,
        'tags': List[str],
        'lastInboundAt': Optional[str],
        'lastMessageAt': Optional[str],
        'closedAt': Optional[str],
        'createdAt': str,
    },
)

# Conversations, newest first.
ConversationList = TypedDict(
    'ConversationList',
    {
        'data': List["Conversation"],
        'hasMore': bool,
    },
)

# The person's phone (null when WhatsApp shares none), username and name.
ConversationWithMessagesContact = TypedDict(
    'ConversationWithMessagesContact',
    {
        'phone': Optional[str],
        'username': Optional[str],
        'name': Optional[str],
    },
)

# A conversation with its newest messages.
ConversationWithMessages = TypedDict(
    'ConversationWithMessages',
    {
        'id': str,
        'numberId': str,
        'contactId': str,
        'contact': "ConversationWithMessagesContact",
        'status': str,
        'handler': str,
        'assigneeId': Optional[str],
        'teamId': Optional[str],
        'priority': str,
        'tags': List[str],
        'lastInboundAt': Optional[str],
        'lastMessageAt': Optional[str],
        'closedAt': Optional[str],
        'createdAt': str,
        'messages': List["Message"],
        'hasMore': bool,
    },
)

# A message template approved (or waiting) at Meta.
Template = TypedDict(
    'Template',
    {
        'id': str,
        'name': str,
        'language': str,
        'category': str,
        'components': List[Dict[str, Any]],
        'status': str,
        'rejectedReason': Optional[str],
        'quality': Optional[str],
        'createdAt': str,
        'updatedAt': str,
    },
)

# Templates, newest first.
TemplateList = TypedDict(
    'TemplateList',
    {
        'data': List["Template"],
        'hasMore': bool,
    },
)

# The item was deleted.
Deleted = TypedDict(
    'Deleted',
    {
        'id': str,
        'deleted': Literal[True],
    },
)

# The address was deleted.
WebhookEndpointDeleted = TypedDict(
    'WebhookEndpointDeleted',
    {
        'id': str,
        'deleted': Literal[True],
        'eventsNotSent': int,
    },
)

CampaignVersionsItem = TypedDict(
    'CampaignVersionsItem',
    {
        'key': str,
        'templateId': str,
        'variables': Dict[str, str],
        'share': float,
    },
)

# Who it goes to.
CampaignAudience = TypedDict(
    'CampaignAudience',
    {
        'groupIds': NotRequired[List[str]],
        'contactIds': NotRequired[List[str]],
        'importId': NotRequired[str],
    },
)

# A template sent to many contacts.
Campaign = TypedDict(
    'Campaign',
    {
        'id': str,
        'name': str,
        'numberId': str,
        'versions': List["CampaignVersionsItem"],
        'audience': "CampaignAudience",
        'status': str,
        'stopReason': Optional[str],
        'scheduledAt': Optional[str],
        'ratePerMinute': Optional[int],
        'totals': Dict[str, float],
        'costMicros': int,
        'startedAt': Optional[str],
        'endedAt': Optional[str],
        'createdAt': str,
    },
)

# Campaigns, newest first.
CampaignList = TypedDict(
    'CampaignList',
    {
        'data': List["Campaign"],
        'hasMore': bool,
    },
)

# A file uploaded for messages.
File = TypedDict(
    'File',
    {
        'id': str,
        'name': str,
        'mime': str,
        'size': int,
        'scan': str,
    },
)

# Your Toutye account.
Account = TypedDict(
    'Account',
    {
        'id': str,
        'name': str,
        'country': str,
        'offer': str,
        'status': str,
        'language': str,
        'timezone': str,
        'currency': str,
        'keyMode': Literal['test', 'live'],
        'createdAt': str,
    },
)

# The wallet balance.
Balance = TypedDict(
    'Balance',
    {
        'currency': str,
        'availableMicros': int,
        'heldMicros': int,
        'available': str,
    },
)

# A WhatsApp number of your account.
Number = TypedDict(
    'Number',
    {
        'id': str,
        'phone': str,
        'displayName': Optional[str],
        'kind': str,
        'status': str,
        'qualityRating': Optional[str],
        'messagingLimit': Optional[str],
        'newPeoplePerDay': Optional[int],
        'newPeopleLeft': Optional[int],
        'limitKnown': bool,
        'paused': bool,
    },
)

# Your numbers.
NumberList = TypedDict(
    'NumberList',
    {
        'data': List["Number"],
    },
)

# The wallet balance (older form of GET /v1/account/balance).
Wallet = TypedDict(
    'Wallet',
    {
        'currency': str,
        'availableMicros': int,
        'heldMicros': int,
    },
)

# The price of one message.
PriceQuote = TypedDict(
    'PriceQuote',
    {
        'currency': str,
        'country': Optional[str],
        'market': Optional[str],
        'category': str,
        'free': bool,
        'priceMicros': int,
    },
)

# An address of yours that receives events.
WebhookEndpoint = TypedDict(
    'WebhookEndpoint',
    {
        'id': str,
        'accountId': str,
        'url': str,
        'mode': Literal['live', 'test'],
        'events': List[str],
        'status': str,
        'previousValidUntil': Optional[str],
        'failingSince': Optional[str],
        'createdAt': str,
    },
)

# A new webhook address, with its signing secret.
WebhookEndpointCreated = TypedDict(
    'WebhookEndpointCreated',
    {
        'id': str,
        'accountId': str,
        'url': str,
        'mode': Literal['live', 'test'],
        'events': List[str],
        'status': str,
        'previousValidUntil': Optional[str],
        'failingSince': Optional[str],
        'createdAt': str,
        'secret': str,
        'verified': bool,
        'problem': NotRequired[str],
    },
)

# Your webhook addresses.
WebhookEndpointList = TypedDict(
    'WebhookEndpointList',
    {
        'data': List["WebhookEndpoint"],
    },
)

# An event, as sent to your webhook addresses.
Event = TypedDict(
    'Event',
    {
        'id': str,
        'type': str,
        'created': str,
        'livemode': bool,
        'data': Dict[str, Any],
    },
)

# Events, newest first.
EventList = TypedDict(
    'EventList',
    {
        'data': List["Event"],
        'hasMore': bool,
    },
)

MessageReceivedData = TypedDict(
    'MessageReceivedData',
    {
        'messageId': str,
        'conversationId': str,
        'numberId': str,
        'name': Optional[str],
        'from': Optional[str],
        'userId': Optional[str],
        'username': Optional[str],
        'type': str,
        'content': Dict[str, Any],
        'at': str,
    },
)

MessageReceivedEvent = TypedDict(
    'MessageReceivedEvent',
    {
        'id': str,
        'type': Literal['message.received'],
        'created': str,
        'livemode': bool,
        'data': "MessageReceivedData",
    },
)

MessageSentData = TypedDict(
    'MessageSentData',
    {
        'messageId': str,
        'conversationId': Optional[str],
        'to': Optional[str],
        'campaignId': Optional[str],
        'numberId': str,
        'clientRef': Optional[str],
        'at': str,
    },
)

MessageSentEvent = TypedDict(
    'MessageSentEvent',
    {
        'id': str,
        'type': Literal['message.sent'],
        'created': str,
        'livemode': bool,
        'data': "MessageSentData",
    },
)

MessageDeliveredData = TypedDict(
    'MessageDeliveredData',
    {
        'messageId': str,
        'conversationId': Optional[str],
        'to': Optional[str],
        'campaignId': Optional[str],
        'numberId': str,
        'clientRef': Optional[str],
        'at': str,
    },
)

MessageDeliveredEvent = TypedDict(
    'MessageDeliveredEvent',
    {
        'id': str,
        'type': Literal['message.delivered'],
        'created': str,
        'livemode': bool,
        'data': "MessageDeliveredData",
    },
)

MessageReadData = TypedDict(
    'MessageReadData',
    {
        'messageId': str,
        'conversationId': Optional[str],
        'to': Optional[str],
        'campaignId': Optional[str],
        'numberId': str,
        'clientRef': Optional[str],
        'at': str,
    },
)

MessageReadEvent = TypedDict(
    'MessageReadEvent',
    {
        'id': str,
        'type': Literal['message.read'],
        'created': str,
        'livemode': bool,
        'data': "MessageReadData",
    },
)

MessageFailedDataError = TypedDict(
    'MessageFailedDataError',
    {
        'code': Optional[str],
        'message': Optional[str],
    },
)

MessageFailedData = TypedDict(
    'MessageFailedData',
    {
        'messageId': str,
        'conversationId': Optional[str],
        'to': Optional[str],
        'campaignId': Optional[str],
        'numberId': str,
        'clientRef': Optional[str],
        'at': str,
        'error': "MessageFailedDataError",
    },
)

MessageFailedEvent = TypedDict(
    'MessageFailedEvent',
    {
        'id': str,
        'type': Literal['message.failed'],
        'created': str,
        'livemode': bool,
        'data': "MessageFailedData",
    },
)

ConversationOpenedData = TypedDict(
    'ConversationOpenedData',
    {
        'conversationId': str,
        'numberId': str,
        'contactId': str,
        'by': Optional[str],
    },
)

ConversationOpenedEvent = TypedDict(
    'ConversationOpenedEvent',
    {
        'id': str,
        'type': Literal['conversation.opened'],
        'created': str,
        'livemode': bool,
        'data': "ConversationOpenedData",
    },
)

ConversationClosedData = TypedDict(
    'ConversationClosedData',
    {
        'conversationId': str,
        'numberId': str,
        'contactId': str,
        'by': Optional[str],
    },
)

ConversationClosedEvent = TypedDict(
    'ConversationClosedEvent',
    {
        'id': str,
        'type': Literal['conversation.closed'],
        'created': str,
        'livemode': bool,
        'data': "ConversationClosedData",
    },
)

ContactOptedOutData = TypedDict(
    'ContactOptedOutData',
    {
        'contactId': str,
        'phone': Optional[str],
        'source': str,
        'cancelledMessageIds': NotRequired[List[str]],
        'linkId': NotRequired[str],
    },
)

ContactOptedOutEvent = TypedDict(
    'ContactOptedOutEvent',
    {
        'id': str,
        'type': Literal['contact.opted_out'],
        'created': str,
        'livemode': bool,
        'data': "ContactOptedOutData",
    },
)

ContactOptedInData = TypedDict(
    'ContactOptedInData',
    {
        'contactId': str,
        'phone': Optional[str],
        'source': str,
        'cancelledMessageIds': NotRequired[List[str]],
        'linkId': NotRequired[str],
    },
)

ContactOptedInEvent = TypedDict(
    'ContactOptedInEvent',
    {
        'id': str,
        'type': Literal['contact.opted_in'],
        'created': str,
        'livemode': bool,
        'data': "ContactOptedInData",
    },
)

ContactErasedData = TypedDict(
    'ContactErasedData',
    {
        'contactId': str,
    },
)

ContactErasedEvent = TypedDict(
    'ContactErasedEvent',
    {
        'id': str,
        'type': Literal['contact.erased'],
        'created': str,
        'livemode': bool,
        'data': "ContactErasedData",
    },
)

ContactBlockLiftedData = TypedDict(
    'ContactBlockLiftedData',
    {
        'contactId': str,
        'phone': Optional[str],
        'source': str,
        'consent': Literal['granted', 'unknown'],
    },
)

ContactBlockLiftedEvent = TypedDict(
    'ContactBlockLiftedEvent',
    {
        'id': str,
        'type': Literal['contact.block_lifted'],
        'created': str,
        'livemode': bool,
        'data': "ContactBlockLiftedData",
    },
)

TemplateStatusChangedData = TypedDict(
    'TemplateStatusChangedData',
    {
        'templateId': str,
        'name': str,
        'language': str,
        'status': str,
        'previousStatus': str,
        'category': str,
        'quality': Optional[str],
        'reason': Optional[str],
    },
)

TemplateStatusChangedEvent = TypedDict(
    'TemplateStatusChangedEvent',
    {
        'id': str,
        'type': Literal['template.status_changed'],
        'created': str,
        'livemode': bool,
        'data': "TemplateStatusChangedData",
    },
)

CampaignFinishedData = TypedDict(
    'CampaignFinishedData',
    {
        'campaignId': str,
        'name': str,
        'totals': Dict[str, float],
        'costMicros': int,
    },
)

CampaignFinishedEvent = TypedDict(
    'CampaignFinishedEvent',
    {
        'id': str,
        'type': Literal['campaign.finished'],
        'created': str,
        'livemode': bool,
        'data': "CampaignFinishedData",
    },
)

NumberStatusChangedData = TypedDict(
    'NumberStatusChangedData',
    {
        'numberId': str,
        'phone': str,
        'status': str,
        'event': NotRequired[Optional[str]],
        'name': NotRequired[Optional[str]],
    },
)

NumberStatusChangedEvent = TypedDict(
    'NumberStatusChangedEvent',
    {
        'id': str,
        'type': Literal['number.status_changed'],
        'created': str,
        'livemode': bool,
        'data': "NumberStatusChangedData",
    },
)

NumberQualityChangedData = TypedDict(
    'NumberQualityChangedData',
    {
        'numberId': str,
        'phone': str,
        'quality': Optional[str],
        'previous': NotRequired[Optional[str]],
        'messagingLimit': Optional[str],
        'event': NotRequired[Optional[str]],
    },
)

NumberQualityChangedEvent = TypedDict(
    'NumberQualityChangedEvent',
    {
        'id': str,
        'type': Literal['number.quality_changed'],
        'created': str,
        'livemode': bool,
        'data': "NumberQualityChangedData",
    },
)

WalletLowBalanceData = TypedDict(
    'WalletLowBalanceData',
    {
        'balanceMicros': int,
        'thresholdMicros': int,
        'currency': str,
    },
)

WalletLowBalanceEvent = TypedDict(
    'WalletLowBalanceEvent',
    {
        'id': str,
        'type': Literal['wallet.low_balance'],
        'created': str,
        'livemode': bool,
        'data': "WalletLowBalanceData",
    },
)

WalletTopUpReceivedData = TypedDict(
    'WalletTopUpReceivedData',
    {
        'paymentId': str,
        'amountMicros': int,
        'currency': str,
        'automatic': bool,
    },
)

WalletTopUpReceivedEvent = TypedDict(
    'WalletTopUpReceivedEvent',
    {
        'id': str,
        'type': Literal['wallet.top_up_received'],
        'created': str,
        'livemode': bool,
        'data': "WalletTopUpReceivedData",
    },
)

EndpointVerificationData = TypedDict(
    'EndpointVerificationData',
    {
        'challenge': str,
    },
)

EndpointVerificationEvent = TypedDict(
    'EndpointVerificationEvent',
    {
        'id': str,
        'type': Literal['endpoint.verification'],
        'created': str,
        'livemode': bool,
        'data': "EndpointVerificationData",
    },
)

WebhookTestData = TypedDict(
    'WebhookTestData',
    {
        'message': str,
    },
)

WebhookTestEvent = TypedDict(
    'WebhookTestEvent',
    {
        'id': str,
        'type': Literal['webhook.test'],
        'created': str,
        'livemode': bool,
        'data': "WebhookTestData",
    },
)

# One message of a batch: the message admitted, or why it was refused.
BatchResult = Union[BatchResultOk, BatchResultError]

# The JSON body Toutye POSTs to your webhook address.
WebhookEvent = Union[MessageReceivedEvent, MessageSentEvent, MessageDeliveredEvent, MessageReadEvent, MessageFailedEvent, ConversationOpenedEvent, ConversationClosedEvent, ContactOptedOutEvent, ContactOptedInEvent, ContactErasedEvent, ContactBlockLiftedEvent, TemplateStatusChangedEvent, CampaignFinishedEvent, NumberStatusChangedEvent, NumberQualityChangedEvent, WalletLowBalanceEvent, WalletTopUpReceivedEvent, EndpointVerificationEvent, WebhookTestEvent]

__all__ = [
    'ErrorBodyDetail',
    'ErrorBody',
    'MessageError',
    'Message',
    'MessageList',
    'BatchResultOk',
    'BatchResultErrorError',
    'BatchResultError',
    'BatchAnswer',
    'Contact',
    'ContactList',
    'ContactErase',
    'ConversationContact',
    'Conversation',
    'ConversationList',
    'ConversationWithMessagesContact',
    'ConversationWithMessages',
    'Template',
    'TemplateList',
    'Deleted',
    'WebhookEndpointDeleted',
    'CampaignVersionsItem',
    'CampaignAudience',
    'Campaign',
    'CampaignList',
    'File',
    'Account',
    'Balance',
    'Number',
    'NumberList',
    'Wallet',
    'PriceQuote',
    'WebhookEndpoint',
    'WebhookEndpointCreated',
    'WebhookEndpointList',
    'Event',
    'EventList',
    'MessageReceivedData',
    'MessageReceivedEvent',
    'MessageSentData',
    'MessageSentEvent',
    'MessageDeliveredData',
    'MessageDeliveredEvent',
    'MessageReadData',
    'MessageReadEvent',
    'MessageFailedDataError',
    'MessageFailedData',
    'MessageFailedEvent',
    'ConversationOpenedData',
    'ConversationOpenedEvent',
    'ConversationClosedData',
    'ConversationClosedEvent',
    'ContactOptedOutData',
    'ContactOptedOutEvent',
    'ContactOptedInData',
    'ContactOptedInEvent',
    'ContactErasedData',
    'ContactErasedEvent',
    'ContactBlockLiftedData',
    'ContactBlockLiftedEvent',
    'TemplateStatusChangedData',
    'TemplateStatusChangedEvent',
    'CampaignFinishedData',
    'CampaignFinishedEvent',
    'NumberStatusChangedData',
    'NumberStatusChangedEvent',
    'NumberQualityChangedData',
    'NumberQualityChangedEvent',
    'WalletLowBalanceData',
    'WalletLowBalanceEvent',
    'WalletTopUpReceivedData',
    'WalletTopUpReceivedEvent',
    'EndpointVerificationData',
    'EndpointVerificationEvent',
    'WebhookTestData',
    'WebhookTestEvent',
    'BatchResult',
    'WebhookEvent',
]
