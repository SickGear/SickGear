from ..exception import AppriseImproperlyConfigured as AppriseImproperlyConfigured
from ..utils.parse import is_ipaddr as is_ipaddr, parse_list as parse_list
from .base import NotifyBase as NotifyBase
from .ipp import NotifyIPP as NotifyIPP
from _typeshed import Incomplete
from typing import Any

class CUPSMode:
    """Tracks the mode of operation for the CUPS plugin."""
    LOCAL: str
    REMOTE: str

CUPS_MODES: Incomplete

class NotifyCUPS(NotifyIPP):
    """A wrapper for CUPS Printer Notifications."""
    service_name: Incomplete
    service_url: str
    protocol: str
    secure_protocol: str
    setup_url: str
    socket_paths: Incomplete
    templates: Incomplete
    template_tokens: Incomplete
    template_args: Incomplete
    secure: Incomplete
    mode: Incomplete
    targets: Incomplete
    printers: Incomplete
    socket_path: Incomplete
    host: str
    port: Incomplete
    user: Incomplete
    password: Incomplete
    def __init__(self, targets: list[str] | None = None, mode: str | None = None, **kwargs: Any) -> None:
        """Initialize CUPS Printer Object."""
    @property
    def url_identifier(self) -> tuple[Any, ...]:
        """Returns all of the identifiers that make this URL unique from
        another simliar one.

        Targets or end points should never be identified here.
        """
    def url(self, privacy: bool = False, *args: Any, **kwargs: Any) -> str:
        """Returns the URL built dynamically based on specified arguments."""
    def __len__(self) -> int:
        """Returns the number of targets associated with this notification."""
    def send(self, *args: Any, **kwargs: Any) -> bool:
        """Perform CUPS Printer Notification."""
    def _document(self, title: str, body: str) -> tuple[bytes, str]:
        """Return the message as UTF-8 text for CUPS to lay out."""
    def _post(self, path: str, payload: bytes, headers: dict[str, str]) -> tuple[int, bytes] | None:
        """Post ``payload`` to ``path`` over the network or the CUPS socket.

        ``None`` is returned when CUPS could not be reached.
        """
    @staticmethod
    def parse_url(url: str) -> dict[str, Any] | None:
        """Parses the URL and returns enough arguments that can allow us to re-
        instantiate this object."""
