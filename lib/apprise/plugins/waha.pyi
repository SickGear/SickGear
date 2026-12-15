from ..attachment.base import AttachBase as AttachBase
from ..common import NotifyFormat as NotifyFormat, NotifyType as NotifyType
from ..conversion import commonmark_decode_backslash_escapes as commonmark_decode_backslash_escapes, commonmark_emphasis_run as commonmark_emphasis_run, commonmark_find_backtick_run as commonmark_find_backtick_run, commonmark_headings_to_bold as commonmark_headings_to_bold, commonmark_index_backtick_runs as commonmark_index_backtick_runs, commonmark_new_scan_budget as commonmark_new_scan_budget, commonmark_open_link_label as commonmark_open_link_label, commonmark_pick_emphasis_sentinel as commonmark_pick_emphasis_sentinel, commonmark_render_emphasis_markers as commonmark_render_emphasis_markers, commonmark_scan_angle_dest as commonmark_scan_angle_dest, commonmark_scan_autolink_dest as commonmark_scan_autolink_dest, commonmark_scan_paren_dest as commonmark_scan_paren_dest, commonmark_take_link_label as commonmark_take_link_label
from ..exception import AppriseException as AppriseException, AppriseImproperlyConfigured as AppriseImproperlyConfigured
from ..utils.parse import is_phone_no as is_phone_no, parse_bool as parse_bool, parse_phone_no as parse_phone_no, validate_regex as validate_regex
from .base import NotifyBase as NotifyBase
from _typeshed import Incomplete
from typing import Any

WAHA_HTTP_ERROR_MAP: Incomplete
IS_GROUP_ID: Incomplete
IS_CHAT_ID: Incomplete
WAHA_MEDIA_METHODS: Incomplete

class NotifyWAHA(NotifyBase):
    """A wrapper for WAHA (WhatsApp HTTP API) Notifications."""
    service_name: str
    service_url: str
    protocol: str
    secure_protocol: str
    setup_url: str
    attachment_support: bool
    request_rate_per_sec: float
    body_maxlen: int
    title_maxlen: int
    notify_format: Incomplete
    default_session: str
    templates: Incomplete
    template_tokens: Incomplete
    template_args: Incomplete
    apikey: Incomplete
    session: Incomplete
    preview: Incomplete
    targets: Incomplete
    invalid_targets: Incomplete
    def __init__(self, apikey: str | None = None, targets: Any | None = None, session: str | None = None, preview: bool | None = None, **kwargs: Any) -> None:
        """Initialize WAHA Object."""
    @staticmethod
    def _append_whatsapp_link(out: list[str], link_stack: list[int], raw_url: str) -> None:
        """Replace a buffered link with WhatsApp's ``label (url)`` form.

        CommonMark escapes are decoded and closing parentheses are protected.
        """
    def dialect_convert(self, body: str, body_format: NotifyFormat | None = None, *args: Any, **kwargs: Any) -> str:
        """Translate repaired CommonMark to WhatsApp formatting."""
    @classmethod
    def _commonmark_to_whatsapp(cls, body: str) -> str:
        """Translate CommonMark to WhatsApp formatting.

        CommonMark          WhatsApp
        ------------------  ---------------------------
        # heading           *heading* (WhatsApp has no heading syntax)
        **bold**            *bold*
        *italic*            _italic_
        `code`              ```code``` (triple backticks)
        [label](<url>)      label (url)
        \\*                 *

        WhatsApp auto-links bare URLs but has no custom-label link syntax.
        Backslash escapes are removed because WhatsApp does not use them.
        """
    def send(self, body: str, title: str = '', notify_type: NotifyType = ..., attach: list[AttachBase] | None = None, **kwargs: Any) -> bool:
        """Perform WAHA Notification."""
    def _send(self, url: str, payload: dict[str, Any], headers: dict[str, str]) -> bool:
        """Post one message to WAHA and return whether it was sent."""
    def __len__(self) -> int:
        """Returns the number of targets associated with this notification."""
    @property
    def url_identifier(self) -> tuple[Any, ...]:
        """Returns all of the identifiers that make this URL unique from
        another simliar one.

        Targets or end points should never be identified here.
        """
    def url(self, privacy: bool = False, *args: Any, **kwargs: Any) -> str:
        """Returns the URL built dynamically based on specified arguments."""
    @staticmethod
    def parse_url(url: str) -> dict[str, Any] | None:
        """Parses the URL and returns enough arguments that can allow us to re-
        instantiate this object."""
