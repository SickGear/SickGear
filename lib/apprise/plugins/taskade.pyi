from ..common import NotifyFormat as NotifyFormat, NotifyType as NotifyType
from ..conversion.commonmark import commonmark_headings_to_bold as commonmark_headings_to_bold
from ..exception import AppriseImproperlyConfigured as AppriseImproperlyConfigured
from ..utils.parse import parse_list as parse_list, validate_regex as validate_regex
from .base import NotifyBase as NotifyBase
from _typeshed import Incomplete
from typing import Any

TASKADE_HTTP_ERROR_MAP: Incomplete
IS_PROJECT_ID: Incomplete

class NotifyTaskade(NotifyBase):
    """A wrapper for Taskade Notifications."""
    service_name: str
    service_url: str
    secure_protocol: str
    setup_url: str
    notify_url: str
    notify_format: Incomplete
    title_maxlen: int
    request_rate_per_sec: float
    templates: Incomplete
    template_tokens: Incomplete
    template_args: Incomplete
    token: Incomplete
    targets: Incomplete
    invalid_targets: Incomplete
    def __init__(self, token: str, targets: Any | None = None, **kwargs: Any) -> None:
        """Initialize Taskade Object."""
    def dialect_convert(self, body: str, body_format: NotifyFormat | None = None, *args: Any, **kwargs: Any) -> str:
        """Turn Markdown headings into bold, which still reads on one line."""
    def send(self, body: str, title: str = '', notify_type: NotifyType = ..., body_format: NotifyFormat | None = None, **kwargs: Any) -> bool:
        """Perform Taskade Notification."""
    def _send(self, method: str, path: str, payload: dict[str, Any], project_id: str) -> tuple[bool, dict[str, Any]]:
        """Call the Taskade API; return its success and its parsed reply."""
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
