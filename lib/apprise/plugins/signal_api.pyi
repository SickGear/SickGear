from .. import exception as exception
from ..common import NotifyType as NotifyType
from ..conversion import commonmark_can_close_emphasis as commonmark_can_close_emphasis, commonmark_can_open_emphasis as commonmark_can_open_emphasis, commonmark_decode_backslash_escapes as commonmark_decode_backslash_escapes, commonmark_emphasis_run as commonmark_emphasis_run, commonmark_find_backtick_run as commonmark_find_backtick_run, commonmark_headings_to_bold as commonmark_headings_to_bold, commonmark_index_backtick_runs as commonmark_index_backtick_runs, commonmark_match_emphasis as commonmark_match_emphasis, commonmark_new_scan_budget as commonmark_new_scan_budget, commonmark_open_link_label as commonmark_open_link_label, commonmark_pick_emphasis_sentinel as commonmark_pick_emphasis_sentinel, commonmark_scan_angle_dest as commonmark_scan_angle_dest, commonmark_scan_autolink_dest as commonmark_scan_autolink_dest, commonmark_scan_paren_dest as commonmark_scan_paren_dest, commonmark_take_link_label as commonmark_take_link_label
from ..exception import AppriseImproperlyConfigured as AppriseImproperlyConfigured
from ..utils.parse import is_phone_no as is_phone_no, parse_bool as parse_bool, parse_phone_no as parse_phone_no
from ..utils.sanitize import sanitize_payload as sanitize_payload
from .base import NotifyBase as NotifyBase, NotifyFormat as NotifyFormat
from _typeshed import Incomplete
from typing import Any

GROUP_REGEX: Incomplete
SIGNAL_STYLE_CHARS: str
SIGNAL_ZWSP: str

class NotifySignalAPI(NotifyBase):
    """A wrapper for SignalAPI Notifications."""
    service_name: str
    service_url: str
    protocol: str
    secure_protocol: str
    setup_url: str
    attachment_support: bool
    default_batch_size: int
    title_maxlen: int
    templates: Incomplete
    template_tokens: Incomplete
    template_args: Incomplete
    batch: Incomplete
    status: Incomplete
    targets: Incomplete
    invalid_targets: Incomplete
    source: Incomplete
    def __init__(self, source=None, targets=None, batch: bool = False, status: bool = False, **kwargs) -> None:
        """Initialize SignalAPI Object."""
    def dialect_convert(self, body: str, body_format: NotifyFormat | None = None, *args: Any, **kwargs: Any) -> str:
        """Translate repaired CommonMark to Signal styled text."""
    @classmethod
    def _commonmark_to_signal(cls, body: str) -> str:
        """Translate CommonMark to signal-cli-rest-api styled text.

        CommonMark          Signal
        ------------------  ---------------------------
        # heading           **heading** (Signal has no headings)
        **bold**            **bold**
        *italic*            *italic*
        ~~strike~~          ~strike~
        `code`              `code`
        [label](<url>)      label (url)
        \\_                 _

        Unescaped ``||spoiler||`` is Signal's own syntax and is kept. Other
        backslash escapes are dropped unless Signal needs them to keep a
        ``*``, backtick, ``~`` or ``|`` literal.
        """
    @staticmethod
    def _append_signal_link(out: list[str], link_stack: list[int], raw_url: str, escape: dict[int, str]) -> None:
        """Replace a buffered link with Signal's ``label (url)`` form."""
    def send(self, body, title: str = '', notify_type=..., attach=None, **kwargs):
        """Perform Signal API Notification."""
    @property
    def url_identifier(self):
        """Returns all of the identifiers that make this URL unique from
        another simliar one.

        Targets or end points should never be identified here.
        """
    def url(self, privacy: bool = False, *args, **kwargs):
        """Returns the URL built dynamically based on specified arguments."""
    def __len__(self) -> int:
        """Returns the number of targets associated with this notification."""
    @staticmethod
    def parse_url(url):
        """Parses the URL and returns enough arguments that can allow us to re-
        instantiate this object."""
