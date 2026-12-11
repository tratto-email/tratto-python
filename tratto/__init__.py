from .client import Tratto
from .types import (
    UNSET,
    Attachment,
    AudienceRule,
    BatchEmailError,
    BatchEmailResult,
    BouncedEventData,
    CreateAudienceOptions,
    CreateCampaignOptions,
    CreateContactOptions,
    CreateTemplateOptions,
    CreateWebhookOptions,
    EmailAttachment,
    FailedEventData,
    SendBatchResult,
    SendEmailOptions,
    TrattoError,
    UpdateCampaignOptions,
    UpdateContactOptions,
    UpdateTemplateOptions,
)
from .webhook import verify_webhook

__all__ = [
    "Tratto",
    "TrattoError",
    # Emails
    "SendEmailOptions",
    "SendBatchResult",
    "BatchEmailResult",
    "BatchEmailError",
    "EmailAttachment",
    # Attachments
    "Attachment",
    # Contacts
    "CreateContactOptions",
    "UpdateContactOptions",
    # Audiences
    "AudienceRule",
    "CreateAudienceOptions",
    # Templates
    "CreateTemplateOptions",
    "UpdateTemplateOptions",
    # Campaigns
    "CreateCampaignOptions",
    "UpdateCampaignOptions",
    "UNSET",
    # Webhooks
    "CreateWebhookOptions",
    "BouncedEventData",
    "FailedEventData",
    "verify_webhook",
]

from ._http import _SDK_VERSION

__version__ = _SDK_VERSION
