from ..common import NotifyFormat as NotifyFormat, NotifyType as NotifyType
from ..conversion import commonmark_decode_backslash_escapes as commonmark_decode_backslash_escapes, commonmark_emphasis_run as commonmark_emphasis_run, commonmark_find_backtick_run as commonmark_find_backtick_run, commonmark_headings_to_bold as commonmark_headings_to_bold, commonmark_index_backtick_runs as commonmark_index_backtick_runs, commonmark_new_scan_budget as commonmark_new_scan_budget, commonmark_open_link_label as commonmark_open_link_label, commonmark_pick_emphasis_sentinel as commonmark_pick_emphasis_sentinel, commonmark_render_emphasis_markers as commonmark_render_emphasis_markers, commonmark_scan_angle_dest as commonmark_scan_angle_dest, commonmark_scan_autolink_dest as commonmark_scan_autolink_dest, commonmark_scan_paren_dest as commonmark_scan_paren_dest, commonmark_take_link_label as commonmark_take_link_label
from ..exception import AppriseImproperlyConfigured as AppriseImproperlyConfigured
from ..utils.parse import is_phone_no as is_phone_no, parse_phone_no as parse_phone_no, validate_regex as validate_regex
from .base import NotifyBase as NotifyBase
from _typeshed import Incomplete

class NotifyEvolution(NotifyBase):
    """A wrapper for Evolution API (WhatsApp) Notifications."""
    service_name: str
    service_url: str
    protocol: str
    secure_protocol: str
    setup_url: str
    request_rate_per_sec: int
    notify_format: Incomplete
    title_maxlen: int
    templates: Incomplete
    template_tokens: Incomplete
    template_args: Incomplete
    apikey: Incomplete
    instance: Incomplete
    phone: Incomplete
    invalid_targets: Incomplete
    def __init__(self, apikey, instance, targets=None, **kwargs) -> None:
        """Initialize Evolution API Object."""
    @staticmethod
    def _append_whatsapp_link(out, link_stack, raw_url) -> None:
        """Replace a buffered link with WhatsApp's ``label (url)`` form.

        CommonMark escapes are decoded and closing parentheses are protected.
        """
    def dialect_convert(self, body, body_format=None, *args, **kwargs):
        """Translate repaired CommonMark to WhatsApp formatting."""
    @classmethod
    def _commonmark_to_whatsapp(cls, body):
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
    def send(self, body, title: str = '', notify_type=..., body_format=None, body_passthrough=None, **kwargs):
        """Perform Evolution API Notification."""
    def __len__(self) -> int:
        """Returns the number of targets associated with this notification."""
    @property
    def url_identifier(self):
        """Returns all of the identifiers that make this URL unique from
        another similar one.

        Targets or end points should never be identified here.
        """
    def url(self, privacy: bool = False, *args, **kwargs):
        """Returns the URL built dynamically based on specified arguments."""
    @staticmethod
    def parse_url(url):
        """Parses the URL and returns enough arguments that can allow us to
        re-instantiate this object."""
