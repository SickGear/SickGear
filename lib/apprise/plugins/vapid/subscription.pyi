from ...apprise_attachment import AppriseAttachment as AppriseAttachment
from ...asset import AppriseAsset as AppriseAsset
from ...common import ContentLocation as ContentLocation
from ...exception import AppriseInvalidData as AppriseInvalidData
from ...logger import logger as logger
from ...utils.base64 import base64_urldecode as base64_urldecode
from ...utils.cwe312 import cwe312_loggable as cwe312_loggable
from ...utils.http import is_secure_http_url as is_secure_http_url
from _typeshed import Incomplete
from collections.abc import Iterable
from cryptography.hazmat.primitives.asymmetric import ec

CRYPTOGRAPHY_SUPPORT: bool

def webpush_origin(endpoint: str | None) -> str | None:
    """Return the HTTPS origin used as the Web Push JWT audience.

    Invalid endpoints and URLs containing credentials return ``None``. A
    non-default port is included, and private hosts remain available for
    trusted self-hosted subscriptions.
    """

class WebPushSubscription:
    """WebPush Subscription."""
    __endpoint: Incomplete
    __origin: Incomplete
    __p256dh: Incomplete
    __auth: Incomplete
    __auth_secret: Incomplete
    __public_key: Incomplete
    def __init__(self, content: str | dict | None = None) -> None:
        """Creates a subscription from a dictionary or JSON string."""
    def load(self, content: str | dict | None = None) -> bool:
        """Performs the loading/validation of the object."""
    def write(self, path: str, indent: int = 2) -> bool:
        """Writes this subscription to a JSON file."""
    @property
    def auth(self) -> str | None: ...
    @property
    def endpoint(self) -> str | None: ...
    @property
    def origin(self) -> str | None:
        """The origin our JWT must be addressed to for this endpoint."""
    @property
    def p256dh(self) -> str | None: ...
    @property
    def auth_secret(self) -> bytes | None: ...
    @property
    def public_key(self) -> ec.EllipticCurvePublicKey | None: ...
    @property
    def dict(self) -> dict: ...
    def json(self, indent: int = 2) -> str:
        """Returns JSON representation of the object."""
    def __bool__(self) -> bool:
        """Handle 'if' statement."""
    def __str__(self) -> str:
        """Returns our JSON entry as a string."""

class WebPushSubscriptionManager:
    """WebPush Subscription Manager."""
    max_load_failure_count: int
    default_filename: str
    __subscriptions: Incomplete
    __local: Incomplete
    __loaded: bool
    path: Incomplete
    subfile: Incomplete
    asset: Incomplete
    def __init__(self, path: str | None = None, subfile: str | None = None, asset: AppriseAsset | None = None) -> None:
        """Manage Web Push subscriptions.

        ``path`` is the default storage directory. ``subfile`` overrides it
        with a specific local or remote subscription file.
        """
    def __getitem__(self, key: str) -> WebPushSubscription:
        """Returns our indexed value if it exists."""
    def __setitem__(self, name: str, subscription: WebPushSubscription | str | dict) -> None:
        """Sets a named subscription when its data is valid."""
    def add(self, subscription: WebPushSubscription | str | dict, name: str | None = None) -> bool:
        """Add a subscription into our manager."""
    def __bool__(self) -> bool:
        """True is returned if at least one subscription has been loaded."""
    def __len__(self) -> int:
        """Return the number of subscription records held by this manager.

        Each record represents one endpoint and counts once, regardless of the
        endpoint's host or push-service implementation.
        """
    def __iadd__(self, subscription: WebPushSubscription | str | dict) -> WebPushSubscriptionManager: ...
    def __contains__(self, key: str) -> bool:
        """Checks if the key exists."""
    def remove(self, key: str) -> bool:
        """Removes a subscription. Returns True if one was removed."""
    def clear(self) -> None:
        """Remove every subscription record from this manager."""
    def loggable_path(self, path: str | None) -> str:
        """Returns a path that is safe to log, honouring secure_logging."""
    @property
    def local_file(self) -> str | None:
        """The local file we loaded from, or None if there was not one."""
    @property
    def subscription_file(self) -> str | None:
        """Return the configured file or our directory's default file.

        Returns ``None`` when neither is available.
        """
    @property
    def loaded(self) -> bool:
        """True once a load has been attempted, successful or not."""
    @property
    def template(self) -> dict:
        """An example entry showing what a subscription looks like."""
    def autogen(self) -> bool:
        """Creates a starter subscription file for our user to fill in.

        Nothing is written when we were pointed at a specific file, when we
        have no directory to work with, or when the file already exists.
        """
    @property
    def writable(self) -> bool:
        """Returns whether the loaded local file can be updated.

        Remote and read-only files cannot be changed.
        """
    def prune(self, names: Iterable[str], indent: int = 2) -> bool:
        """Removes named subscriptions from the current file on disk.

        Reloading preserves unnamed and invalid entries, plus changes made
        since this object loaded. Simultaneous writers still require locking.
        """
    @property
    def dict(self) -> dict:
        """Returns a dictionary of all entries."""
    def load(self, path: str | None = None, byte_limit: int = 0) -> bool:
        """Loads subscriptions from a local path or remote URL.

        Our own subscription file is used when a path is not provided.
        Remote files are temporary and read-only. A zero ``byte_limit``
        disables the size limit.
        """
    def write(self, path: str, indent: int = 2) -> bool:
        """Writes subscriptions as JSON using an atomic file replacement.

        A failed write leaves the old file intact. Symlinks are followed,
        metadata is preserved when permitted, and new files use mode 0600.
        """
    def __write(self, content: dict, path: str, indent: int = 2) -> bool:
        """Replaces a file without exposing partially written JSON.

        A temporary file is completed beside the target before being moved
        into place.
        """
    def json(self, indent: int = 2) -> str:
        """Returns JSON representation of the object."""
