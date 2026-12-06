from ..common import NotifyFormat as NotifyFormat, NotifyImageSize as NotifyImageSize, NotifyType as NotifyType
from ..conversion import commonmark_emphasis_run as commonmark_emphasis_run, commonmark_find_backtick_run as commonmark_find_backtick_run, commonmark_index_backtick_runs as commonmark_index_backtick_runs, commonmark_new_scan_budget as commonmark_new_scan_budget, commonmark_pick_emphasis_sentinel as commonmark_pick_emphasis_sentinel, commonmark_render_emphasis_markers as commonmark_render_emphasis_markers, commonmark_scan_angle_dest as commonmark_scan_angle_dest, commonmark_scan_autolink_dest as commonmark_scan_autolink_dest, commonmark_scan_paren_dest as commonmark_scan_paren_dest
from ..exception import AppriseImproperlyConfigured as AppriseImproperlyConfigured
from ..utils.parse import parse_bool as parse_bool, parse_list as parse_list, validate_regex as validate_regex
from .base import NotifyBase as NotifyBase
from _typeshed import Incomplete
from typing import Any

CLIQ_HTTP_ERROR_MAP: Incomplete

class CliqRegion:
    """The Zoho data centers that host Cliq accounts."""
    US: str
    EU: str
    INDIA: str
    AUSTRALIA: str
    CHINA: str
    JAPAN: str
    SAUDI_ARABIA: str
    UNITED_KINGDOM: str
    CANADA: str

CLIQ_REGION_DOMAINS: Incomplete
CLIQ_DOMAIN_REGIONS: Incomplete
CLIQ_REGIONS: Incomplete
IS_CHANNEL: Incomplete
IS_BOT: Incomplete

class NotifyCliq(NotifyBase):
    """A wrapper for Zoho Cliq Notifications."""
    service_name: str
    service_url: str
    secure_protocol: Incomplete
    setup_url: str
    notify_url: str
    image_size: Incomplete
    notify_format: Incomplete
    body_maxlen: int
    title_maxlen: int
    templates: Incomplete
    template_tokens: Incomplete
    template_args: Incomplete
    token: Incomplete
    region: Incomplete
    company: Incomplete
    botname: Incomplete
    include_image: Incomplete
    broadcast: Incomplete
    targets: Incomplete
    invalid_targets: Incomplete
    def __init__(self, token: str, targets: Any | None = None, botname: str | None = None, region: str | None = None, company: str | None = None, include_image: bool = True, broadcast: bool = False, **kwargs: Any) -> None:
        """Initialize Zoho Cliq Object."""
    def dialect_convert(self, body: str, body_format: str | None = None, *args: Any, **kwargs: Any) -> str:
        """Translate declared CommonMark to Zoho Cliq formatting."""
    @classmethod
    def _commonmark_to_cliq(cls, body: str) -> str:
        """Translate CommonMark to Zoho Cliq formatting.

        CommonMark          Zoho Cliq
        ------------------  -----------------
        **bold**            *bold*
        *italic*            _italic_
        [label](<url>)      [label](url)
        <url>               url
        \\*                 *
        """
    def send(self, body: str, title: str = '', notify_type: NotifyType = ..., **kwargs: Any) -> bool:
        """Perform Zoho Cliq Notification."""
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
    @staticmethod
    def parse_native_url(url: str) -> dict[str, Any] | None:
        """
        Support:
           https://cliq.zoho.com/api/v2/channelsbyname/{channel}/message
                 ?zapikey={token}
           https://cliq.zoho.eu/company/{id}/api/v2/bots/{bot}/message
                 ?zapikey={token}
        """
