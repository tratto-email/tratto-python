from dataclasses import dataclass, field
from enum import Enum
from typing import Final, Literal, TypedDict


class _Unset(Enum):
    UNSET = "UNSET"


UNSET: Final = _Unset.UNSET
"""Default of nullable update fields: "not passed", as opposed to ``None``,
which clears the value."""

# ── Errors ────────────────────────────────────────────────────────────────────

class TrattoError(Exception):
    """Raised when the Tratto API returns an error response.

    Attributes:
        code: Machine-readable error code (e.g. ``"NOT_FOUND"``).
        status_code: HTTP status code (e.g. ``404``).
        suggestion: What to do about it, in the API's own words, when it sends
            one: ``None`` when the error carries no suggestion. Useful where
            several situations share one *code* and only this text tells them
            apart, e.g. the 409 on ``campaigns.send`` / ``campaigns.unschedule``.
        docs: Link to the error documentation, when the API sends one, else
            ``None``.
        details: Per-field problems on a 422 ``VALIDATION_ERROR``, as sent by
            the API (e.g. ``[{"path": "/emails/3/to", ...}]``), else ``None``.
    """

    def __init__(
        self,
        message: str,
        code: str,
        status_code: int,
        *,
        suggestion: str | None = None,
        docs: str | None = None,
        details: list[dict] | None = None,
    ) -> None:
        super().__init__(message)
        self.code = code
        self.status_code = status_code
        self.suggestion = suggestion
        self.docs = docs
        self.details = details


# ── Email types ───────────────────────────────────────────────────────────────

@dataclass(kw_only=True)
class SendEmailOptions:
    """Options for sending a transactional email.

    At least one of *html*, *text*, or *template_id* is required.

    Build it with keyword arguments: positional construction raises
    ``TypeError`` (since 2.0.0).
    """

    from_: str | None = None
    """Sender address. Must use a verified domain.

    Accepts either ``'user@domain.com'`` or ``'Display Name <user@domain.com>'``.

    Omit it to use the workspace's transactional sender
    (``senders.transactional``), or the workspace-wide default sender when no
    transactional sender is set. With neither configured the API answers 422
    ``VALIDATION_ERROR``.
    """

    to: str | list[str]
    """Recipient address(es)."""

    subject: str
    """Email subject line (max 998 characters)."""

    html: str | None = None
    """HTML body."""

    markdown: str | None = None
    """emailmd markdown body, rendered server-side into responsive email
    HTML (plus a text part). Mutually exclusive with *html* — the API
    rejects requests carrying both."""

    text: str | None = None
    """Plain-text body."""

    reply_to: str | None = None
    """Reply-to address."""

    cc: str | list[str] | None = None
    bcc: str | list[str] | None = None
    headers: dict[str, str] | None = None
    """Custom email headers."""

    tags: list[str] | None = None
    """Free-form tags for filtering and analytics."""

    template_id: str | None = None
    """ID of a saved template to render."""

    variables: dict[str, object] | None = None
    """Template variables (used with *template_id*)."""

    attachments: list[dict[str, str]] | None = None
    """Files uploaded with ``attachments.upload``, by id, each at most once:
    ``[{"id": "att_…"}]``. Content plus attachments must fit the size limit
    (422). Not available on the Free plan (403 ``PLAN_UPGRADE_REQUIRED``). An
    id of another workspace is 404; an attachment of the other mode
    (live/test), or one expiring less than an hour after the send, is 422."""

    scheduled_at: str | None = None
    """ISO-8601 datetime to delay delivery. Omit to send immediately."""

    idempotency_key: str | None = None
    """UUID for idempotent sends. Duplicate requests with the same key return
    the original response without sending a second email."""


class BatchEmailError(TypedDict):
    """Why one item of a batch was not accepted."""

    code: str
    message: str


class _BatchEmailBase(TypedDict):
    status: Literal["queued", "failed"]
    to: list[str]


class BatchEmailResult(_BatchEmailBase, total=False):
    """One item of a batch response, in request order.

    ``id`` is present only when ``status == "queued"``, ``error`` only when
    ``status == "failed"``.
    """

    id: str
    error: BatchEmailError


class SendBatchResult(TypedDict):
    """Payload of the 202 returned by ``emails.send_batch``."""

    batchId: str
    livemode: bool
    accepted: int
    failed: int
    emails: list[BatchEmailResult]


class EmailAttachment(TypedDict):
    """One item of ``attachments`` on ``emails.get``, as it was when the email
    was accepted."""

    id: str
    filename: str
    contentType: str
    size: int


# ── Attachment types ──────────────────────────────────────────────────────────

class Attachment(TypedDict):
    """Metadata returned by ``attachments.upload`` and ``attachments.get``."""

    id: str
    """``att_`` followed by 21 characters."""
    filename: str
    """As the recipient will see it, after sanitising."""
    contentType: str
    size: int
    """Bytes."""
    sha256: str
    """Hex SHA-256 of the bytes."""
    livemode: bool
    expiresAt: str
    """After this instant the attachment can no longer be sent."""


# ── Contact types ─────────────────────────────────────────────────────────────

ContactStatus = Literal["subscribed", "unsubscribed", "bounced", "complained"]


@dataclass(kw_only=True)
class CreateContactOptions:
    """Options for creating a contact."""

    email: str
    first_name: str | None = None
    last_name: str | None = None
    status: str = "subscribed"
    tags: list[str] = field(default_factory=list)
    custom_fields: dict[str, object] = field(default_factory=dict)


@dataclass(kw_only=True)
class UpdateContactOptions:
    """Options for updating a contact. Only supplied fields are changed."""

    first_name: str | None = None
    last_name: str | None = None
    status: str | None = None
    """One of ``subscribed``, ``unsubscribed``, ``bounced``, ``complained``."""
    tags: list[str] | None = None
    custom_fields: dict[str, object] | None = None


# ── Audience types ────────────────────────────────────────────────────────────

AudienceOperator = Literal[
    "equals", "not_equals", "contains", "not_contains", "array_contains"
]


@dataclass(kw_only=True)
class AudienceRule:
    """A single segmentation rule for an audience."""

    field: str
    """Contact field to evaluate (e.g. ``'plan'``, ``'tags'``)."""

    operator: str
    """Comparison operator. One of: ``equals``, ``not_equals``, ``contains``,
    ``not_contains``, ``array_contains``."""

    value: str | int | bool
    """Value to compare against."""


@dataclass(kw_only=True)
class CreateAudienceOptions:
    """Options for creating an audience."""

    name: str
    description: str | None = None
    rules: list[AudienceRule] | None = None
    """Optional segmentation rules. Contacts matching all rules are auto-added."""


# ── Template types ────────────────────────────────────────────────────────────

TemplateStatus = Literal["draft", "published"]


@dataclass(kw_only=True)
class CreateTemplateOptions:
    """Options for creating an email template."""

    name: str
    """Display name for this template (max 256 characters)."""

    html: str = ""
    """Initial HTML content. Use ``{{variable_name}}`` for template variables."""

    markdown: str | None = None
    """emailmd markdown source. Creates a ``format: 'emailmd'`` template whose
    HTML is rendered server-side at save time. Mutually exclusive with *html*."""


@dataclass(kw_only=True)
class UpdateTemplateOptions:
    """Options for updating a template. Only supplied fields are changed.

    Changing *html* automatically creates a new version.
    """

    name: str | None = None
    html: str | None = None
    markdown: str | None = None
    """New markdown source for an emailmd template (re-rendered at save)."""
    status: str | None = None
    """Set to ``'published'`` to make the template available for campaigns."""


# ── Campaign types ────────────────────────────────────────────────────────────

CampaignStatus = Literal["draft", "sending", "scheduled", "paused", "completed"]


@dataclass(kw_only=True)
class CreateCampaignOptions:
    """Options for creating a marketing campaign."""

    name: str
    """Internal campaign name (max 200 characters)."""

    template_id: str
    """ID of the template to send. Must be in ``published`` status."""

    audience_id: str
    """ID of the audience to send to."""

    from_name: str
    """Sender display name (e.g. ``'Acme Newsletter'``)."""

    from_email: str
    """Sender email address. Must use a verified domain."""

    subject_a: str
    """Primary subject line (max 998 characters)."""

    subject_b: str | None = None
    """Alternate subject line for A/B testing (max 998 characters)."""

    reply_to: str | None = None
    """Reply-To address for every email of the campaign. Any valid address,
    no verified domain needed. When omitted and *from_email* is omitted too,
    the workspace default sender's Reply-To applies."""


@dataclass(kw_only=True)
class UpdateCampaignOptions:
    """Options for updating a *draft* campaign. Only supplied fields are changed.

    For *audience_id*, *reply_to* and *subject_b*, ``None`` clears the value;
    leave them at :data:`UNSET` to keep it.
    """

    name: str | None = None
    template_id: str | None = None
    """Swap the template: replaces the campaign's content."""
    html: str | None = None
    markdown: str | None = None
    """Only on an emailmd campaign. Mutually exclusive with *html*."""
    audience_id: str | None | _Unset = UNSET
    """``None`` targets every contact in the workspace."""
    from_name: str | None = None
    from_email: str | None = None
    reply_to: str | None | _Unset = UNSET
    """``None`` removes the Reply-To. Not re-resolved when *from_email* changes."""
    subject_a: str | None = None
    subject_b: str | None | _Unset = UNSET
    """``None`` removes the B variant (no A/B test)."""


# ── Webhook types ─────────────────────────────────────────────────────────────

WebhookEventType = Literal[
    "sent", "delivered", "opened", "clicked", "bounced", "complained", "unsubscribed", "failed"
]


class FailedEventData(TypedDict):
    """``data`` of a ``failed`` webhook event (the email was not sent)."""

    reason: str
    """Same code as ``failureReason`` on ``emails.get``, e.g.
    ``"attachment_unavailable"``. An open set: handle unknown values."""
    error: str


class BouncedEventData(TypedDict, total=False):
    """``data`` of a ``bounced`` webhook event.

    Every key is optional: read them with ``.get()``.
    """

    type: str
    """Bounce type, usually ``"Permanent"`` or ``"Transient"``. An open set:
    handle unknown values. Always present today."""
    subType: str
    """Finer category, e.g. ``"General"``. Always present today."""
    diagnosticCode: str
    """The receiving server's reply, with control characters removed and at
    most 1000 characters. Third-party text: log it, don't parse it."""
    dsnStatus: str
    """Enhanced status code ``X.Y.Z``, e.g. ``"5.1.1"``."""


@dataclass(kw_only=True)
class CreateWebhookOptions:
    """Options for registering a webhook endpoint."""

    url: str
    """HTTPS URL that Tratto will POST events to."""

    events: list[str]
    """Event types to subscribe to. At least one required.

    Valid values: ``sent``, ``delivered``, ``opened``, ``clicked``,
    ``bounced``, ``complained``, ``unsubscribed``, ``failed``. ``failed`` (the
    email was not sent, ``data`` is :class:`FailedEventData`) is delivered
    only to webhooks that list it. ``bounced`` data is :class:`BouncedEventData`.
    """
