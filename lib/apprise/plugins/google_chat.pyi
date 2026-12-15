from ..common import NotifyFormat as NotifyFormat, NotifyType as NotifyType
from ..conversion import commonmark_emphasis_run as commonmark_emphasis_run, commonmark_escape_link_url as commonmark_escape_link_url, commonmark_find_backtick_run as commonmark_find_backtick_run, commonmark_headings_to_bold as commonmark_headings_to_bold, commonmark_index_backtick_runs as commonmark_index_backtick_runs, commonmark_new_scan_budget as commonmark_new_scan_budget, commonmark_open_link_label as commonmark_open_link_label, commonmark_pick_emphasis_sentinel as commonmark_pick_emphasis_sentinel, commonmark_render_emphasis_markers as commonmark_render_emphasis_markers, commonmark_scan_angle_dest as commonmark_scan_angle_dest, commonmark_scan_autolink_dest as commonmark_scan_autolink_dest, commonmark_scan_paren_dest as commonmark_scan_paren_dest, commonmark_take_link_label as commonmark_take_link_label
from ..exception import AppriseImproperlyConfigured as AppriseImproperlyConfigured
from ..utils.parse import validate_regex as validate_regex
from .base import NotifyBase as NotifyBase
from _typeshed import Incomplete

class NotifyGoogleChat(NotifyBase):
    """A wrapper to Google Chat Notifications."""
    service_name: str
    service_url: str
    secure_protocol: str
    setup_url: str
    notify_url: str
    notify_format: Incomplete
    title_maxlen: int
    body_maxlen: int
    templates: Incomplete
    template_tokens: Incomplete
    template_args: Incomplete
    workspace: Incomplete
    webhook_key: Incomplete
    webhook_token: Incomplete
    thread_key: Incomplete
    def __init__(self, workspace, webhook_key, webhook_token, thread_key=None, **kwargs) -> None:
        """Initialize Google Chat Object."""
    def dialect_convert(self, body, body_format=None, *args, **kwargs):
        """Translate declared CommonMark to Google Chat markup."""
    @classmethod
    def _commonmark_to_google_chat(cls, body):
        """Translate CommonMark to Google Chat formatting.

        CommonMark          Google Chat
        ------------------  -----------------
        # heading           *heading* (Chat has no heading syntax)
        **bold**            *bold*
        *italic*            _italic_
        `code`              `code`
        [label](<url>)      <url|label>
        &, <, >             HTML entities

        Chat uses HTML-like anchors, so text and code escape ``&``, ``<``,
        and ``>`` before delivery.
        """
    def send(self, body, title: str = '', notify_type=..., body_format=None, body_passthrough=None, **kwargs):
        """Perform Google Chat Notification."""
    @property
    def url_identifier(self):
        """Returns all of the identifiers that make this URL unique from
        another simliar one.

        Targets or end points should never be identified here.
        """
    def url(self, privacy: bool = False, *args, **kwargs):
        """Returns the URL built dynamically based on specified arguments."""
    @staticmethod
    def parse_url(url):
        """Parses the URL and returns enough arguments that can allow us to re-
        instantiate this object.

        Syntax:
          gchat://workspace/webhook_key/webhook_token
          gchat://workspace/webhook_key/webhook_token/thread_key
        """
    @staticmethod
    def parse_native_url(url):
        """
        Support
           https://chat.googleapis.com/v1/spaces/{workspace}/messages
                 '?key={key}&token={token}
           https://chat.googleapis.com/v1/spaces/{workspace}/messages
                 '?key={key}&token={token}&threadKey={thread}
        """
