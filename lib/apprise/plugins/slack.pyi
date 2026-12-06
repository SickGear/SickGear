from ..apprise_attachment import AppriseAttachment as AppriseAttachment
from ..common import NotifyFormat as NotifyFormat, NotifyImageSize as NotifyImageSize, NotifyType as NotifyType
from ..conversion import commonmark_emphasis_run as commonmark_emphasis_run, commonmark_escape_link_url as commonmark_escape_link_url, commonmark_find_backtick_run as commonmark_find_backtick_run, commonmark_headings_to_bold as commonmark_headings_to_bold, commonmark_index_backtick_runs as commonmark_index_backtick_runs, commonmark_new_scan_budget as commonmark_new_scan_budget, commonmark_open_link_label as commonmark_open_link_label, commonmark_pick_emphasis_sentinel as commonmark_pick_emphasis_sentinel, commonmark_render_emphasis_markers as commonmark_render_emphasis_markers, commonmark_scan_angle_dest as commonmark_scan_angle_dest, commonmark_scan_autolink_dest as commonmark_scan_autolink_dest, commonmark_scan_paren_dest as commonmark_scan_paren_dest, commonmark_take_link_label as commonmark_take_link_label
from ..exception import AppriseImproperlyConfigured as AppriseImproperlyConfigured
from ..utils.parse import is_email as is_email, parse_bool as parse_bool, parse_choice as parse_choice, parse_list as parse_list, validate_regex as validate_regex
from ..utils.templates import TemplateType as TemplateType, apply_template as apply_template
from .base import NotifyBase as NotifyBase
from _typeshed import Incomplete
from typing import Any

SLACK_HTTP_ERROR_MAP: Incomplete
CHANNEL_LIST_DELIM: Incomplete
CHANNEL_RE: Incomplete

class SlackMode:
    """Tracks the mode of which we're using Slack."""
    WEBHOOK: str
    WEBHOOK_GOV: str
    BOT: str
    WORKFLOW: str
    WORKFLOW_TRIGGER: str

SLACK_MODES: Incomplete

class NotifySlack(NotifyBase):
    """A wrapper for Slack Notifications."""
    service_name: str
    service_url: str
    secure_protocol: str
    request_rate_per_sec: float
    setup_url: str
    attachment_support: bool
    webhook_url: str
    webhook_gov_url: str
    workflow_url: str
    workflow_trigger_url: str
    api_url: str
    image_size: Incomplete
    max_slack_body_len: int
    max_slack_template_size: int
    max_slack_header_len: int
    max_slack_section_len: int
    notify_format: Incomplete
    default_notification_channel: str
    templates: Incomplete
    template_tokens: Incomplete
    template_args: Incomplete
    template_kwargs: Incomplete
    _re_formatting_map: Incomplete
    _re_channel_support: Incomplete
    _re_user_id_support: Incomplete
    _re_url_support: Incomplete
    def dialect_convert(self, body: str, body_format: NotifyFormat | None = None, *args: Any, **kwargs: Any) -> str:
        """Adapt a declared body to Slack's own text rules.

        - Markdown becomes Slack ``mrkdwn``.
        - Plain text escapes ``&``, ``<`` and ``>`` so they stay literal.
        """
    @classmethod
    def _commonmark_to_slack(cls, body):
        """Translate CommonMark to Slack ``mrkdwn``.

        CommonMark          Slack mrkdwn
        ------------------  -----------------
        # heading           *heading* (Slack has no heading syntax)
        **bold**            *bold*
        *italic*            _italic_
        `code`              `code`
        [label](<url>)      <url|label>
        &, <, >             HTML entities

        Slack retains supported backslash escapes and uses its native anchor
        syntax for labeled links.
        """
    mode: Incomplete
    access_token: Incomplete
    token_a: Incomplete
    token_b: Incomplete
    token_c: Incomplete
    workflow_path: Incomplete
    _lookup_users: Incomplete
    use_blocks: Incomplete
    channels: Incomplete
    _re_formatting_rules: Incomplete
    include_image: Incomplete
    include_footer: Incomplete
    include_timestamp: Incomplete
    template: Incomplete
    tokens: Incomplete
    def __init__(self, access_token=None, token_a=None, token_b=None, token_c=None, targets=None, include_image=None, include_footer=None, include_timestamp=None, use_blocks=None, mode=None, template=None, tokens=None, workflow_path=None, **kwargs) -> None:
        """Initialize Slack Object."""
    def gen_payload(self, body, title: str = '', notify_type=..., **kwargs):
        """Return a validated Block Kit attachment, or ``False``."""
    def send(self, body, title: str = '', notify_type=..., attach=None, body_format=None, body_passthrough=None, **kwargs):
        """Perform Slack Notification."""
    def lookup_userid(self, email):
        """Takes an email address and attempts to resolve/acquire it's user id
        for notification purposes."""
    def _send(self, url, payload, attach=None, http_method: str = 'post', params=None, **kwargs):
        """Wrapper to the requests (post) object."""
    @property
    def title_maxlen(self) -> int:
        """The most characters a title may hold."""
    @property
    def body_maxlen(self) -> int:
        """The most characters one message body may hold."""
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
    @staticmethod
    def parse_native_url(url):
        """
        Supports:
          - https://hooks.slack.com/services/TOKEN_A/TOKEN_B/TOKEN_C
          - https://hooks.slack-gov.com/services/TOKEN_A/TOKEN_B/TOKEN_C
          - https://hooks.slack.com/workflows/T.../F.../X.../Y...
          - https://hooks.slack.com/triggers/T.../X.../Y...
        """
