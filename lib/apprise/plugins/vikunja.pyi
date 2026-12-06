from ..attachment.base import AttachBase as AttachBase
from ..common import NotifyFormat as NotifyFormat, NotifyType as NotifyType, PersistentStoreMode as PersistentStoreMode
from ..conversion import html_to_text as html_to_text
from ..exception import AppriseImproperlyConfigured as AppriseImproperlyConfigured
from ..utils.parse import is_hostname as is_hostname, parse_bool as parse_bool, parse_choice as parse_choice, parse_list as parse_list, validate_regex as validate_regex
from .base import NotifyBase as NotifyBase
from _typeshed import Incomplete
from typing import Any

VIKUNJA_PRIORITIES: Incomplete
VIKUNJA_PRIORITY_MAP: Incomplete
VIKUNJA_PRIORITY_BY_TYPE: Incomplete
IS_TIME_SPAN: Incomplete
TIME_SPAN_UNITS: Incomplete
IS_ID: Incomplete
IS_HTML_BLOCK: Incomplete

def split_names(value: Any) -> list[str]:
    """Return the names in ``value``, split on commas only.

    - Spaces, brackets and semicolons stay part of a name.
    - A list (even one inside another, as YAML can give) is read entry by
      entry.
    """

TARGET_PROJECT: str
TARGET_TASK: str
VIKUNJA_CLOUD_HOST: str

class VikunjaMode:
    """Tracks where the Vikunja plugin sends to."""
    CLOUD: str
    PRIVATE: str

VIKUNJA_MODES: Incomplete

class VikunjaUpdate:
    """How a notification changes a task that already exists."""
    COMMENT: str
    APPEND: str
    TIMESTAMP: str
    REPLACE: str

VIKUNJA_UPDATES: Incomplete

class NotifyVikunja(NotifyBase):
    """A wrapper for Vikunja Notifications."""
    service_name: str
    service_url: str
    protocol: str
    secure_protocol: str
    setup_url: str
    attachment_support: bool
    notify_format: Incomplete
    body_maxlen: int
    storage_mode: Incomplete
    default_cache_expiry_sec: Incomplete
    templates: Incomplete
    template_tokens: Incomplete
    template_args: Incomplete
    update: Incomplete
    mode: Incomplete
    token: Incomplete
    targets: Incomplete
    invalid_targets: Incomplete
    priority: Incomplete
    due: Incomplete
    remind: Incomplete
    labels: Incomplete
    assignees: Incomplete
    color_by_type: Incomplete
    def __init__(self, token: str, targets: Any | None = None, mode: str | None = None, update: str | None = None, priority: Any | None = None, due: str | None = None, remind: Any | None = None, labels: Any | None = None, assignees: Any | None = None, color: bool | None = None, **kwargs: Any) -> None:
        """Initialize Vikunja Object."""
    @staticmethod
    def time_span(value: Any) -> str | None:
        """Return ``value`` as a tidy time span (such as 30m), or None."""
    @staticmethod
    def time_span_sec(span: str) -> int:
        """Return the seconds in a span made by ``time_span()``."""
    def send(self, body: str, title: str = '', notify_type: NotifyType = ..., attach: list[AttachBase] | None = None, **kwargs: Any) -> bool:
        """Perform Vikunja Notification."""
    def _update_task(self, target: tuple[str, Any], body: str, title: str) -> int | None:
        """Update the task ``target`` with our message; return its ID, or
        None."""
    def _edit_task(self, task_id: int, body: str, title: str) -> bool:
        """Change the description of ``task_id`` (and its title when
        replacing it); return True if it was saved."""
    def _with_title(self, body: str, title: str) -> str:
        """Return ``body`` led by ``title`` in bold, as a comment or a
        description has no title field of its own."""
    def _new_task(self, target: tuple[str, Any], body: str, title: str, notify_type: NotifyType) -> int | None:
        """Create a task in the project ``target``; return its ID, or None.

        A retry reuses the task an earlier attempt created.
        """
    def _create_task(self, project_id: int, name: str, body: str, title: str, notify_type: NotifyType) -> int | None:
        """Create a task in ``project_id`` and return its ID, or None."""
    def _project_id(self, name: str) -> int | None:
        """Return the ID of the project ``name``, looking it up if needed."""
    def _user_ids(self, project_id: int) -> list[int] | None:
        """Return the IDs of our assignees, or None if one is missing.

        An assignee that can not be looked up at all is left off.
        """
    def _project_users(self, project_id: int) -> list[dict[str, Any]] | None:
        """Return everyone who can see ``project_id``, or None if they can
        not be listed."""
    def _label_ids(self) -> list[int] | None:
        """Return the IDs of our labels, creating any that are missing.

        A label that can not be looked up is left off.
        """
    def _find_id(self, kind: str, name: str, path: str, fields: tuple[str, ...]) -> tuple[bool, int | None]:
        """Find the ``kind`` called ``name``; return the search's success
        and its ID (None when nothing matched)."""
    def _list(self, kind: str, path: str, search: str | None = None) -> list[dict[str, Any]] | None:
        """Return the entries Vikunja lists at ``path``, or None if it
        would not list them."""
    @staticmethod
    def _match(entries: list[dict[str, Any]], name: str, fields: tuple[str, ...]) -> int | None:
        """Return the ID of the first entry with ``name`` in ``fields``."""
    def _attach(self, task_id: int, target: tuple[str, Any], attach: list[AttachBase]) -> bool:
        """Upload each attachment to ``task_id``; return True if all were."""
    @staticmethod
    def _cache_key(kind: str, name: str) -> str:
        """Return the persistent store key for a ``kind`` called ``name``."""
    def _send(self, method: str, path: str, payload: dict[str, Any] | None = None, params: dict[str, str] | None = None, files: dict[str, Any] | None = None, throttle: bool = True, quiet: bool = False) -> tuple[bool, Any, int | None]:
        """Call the Vikunja API; return its success, its parsed reply and
        its status code (None when it could not be reached).

        A ``quiet`` failure is only written to the debug log.
        """
    def __len__(self) -> int:
        """Returns the number of targets associated with this notification."""
    @property
    def request_rate_per_sec(self) -> float:
        """Seconds to wait between requests for the active mode."""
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
