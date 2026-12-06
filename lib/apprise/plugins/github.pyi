from ..common import NotifyFormat as NotifyFormat, NotifyType as NotifyType
from ..exception import AppriseImproperlyConfigured as AppriseImproperlyConfigured
from ..utils.parse import parse_list as parse_list, validate_regex as validate_regex
from .base import NotifyBase as NotifyBase
from _typeshed import Incomplete
from typing import Any

GITHUB_HTTP_ERROR_MAP: Incomplete

class GitHubKind:
    """GitHub notification targets."""
    ISSUE: str
    PULL: str
    DISCUSSION: str

GITHUB_KINDS: Incomplete
GITHUB_KIND_MAP: Incomplete
GITHUB_DEFAULT_CATEGORY: str
IS_NUMBER: Incomplete
GITHUB_QUERY_DISCUSSION: str
GITHUB_QUERY_CATEGORIES: str
GITHUB_MUTATION_COMMENT: str
GITHUB_MUTATION_DISCUSSION: str

class NotifyGitHub(NotifyBase):
    """Send notifications to GitHub issues, pull requests, and discussions."""
    service_name: str
    service_url: str
    secure_protocol: str
    setup_url: str
    notify_url: str
    graphql_url: str
    api_version: str
    body_maxlen: int
    notify_format: Incomplete
    templates: Incomplete
    template_tokens: Incomplete
    template_args: Incomplete
    token: Incomplete
    owner: Incomplete
    repo: Incomplete
    kind: Incomplete
    number: Incomplete
    labels: Incomplete
    assignees: Incomplete
    category: Incomplete
    def __init__(self, token: str | None = None, owner: str | None = None, repo: str | None = None, kind: str | None = None, number: int | str | None = None, labels: str | list[str] | None = None, assignees: str | list[str] | None = None, category: str | None = None, **kwargs: Any) -> None:
        """Initialize a GitHub notification target."""
    def send(self, body: str, title: str = '', notify_type: NotifyType = ..., **kwargs: Any) -> bool:
        """Send the notification to GitHub."""
    def _send_discussion(self, body: str, title: str) -> bool:
        """Comment on a discussion, or start a new one."""
    def _post(self, url: str, payload: dict[str, Any]) -> tuple[bool, dict[str, Any]]:
        """POST to GitHub and return ``(ok, parsed response)``."""
    @property
    def title_maxlen(self) -> int:
        """Maximum title length: 256 for something new, 0 for a comment."""
    @property
    def url_identifier(self) -> tuple[str, ...]:
        """Return the account fields that uniquely identify this URL."""
    def url(self, privacy: bool = False, *args: Any, **kwargs: Any) -> str:
        """Return this notification target as an Apprise URL."""
    @staticmethod
    def parse_url(url: str) -> dict[str, Any] | None:
        """Parse an Apprise URL into GitHub constructor arguments."""
