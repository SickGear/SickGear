import contextvars
import requests
import socket
import threading
from .parse import is_hostname as is_hostname
from _typeshed import Incomplete
from collections.abc import Iterator
from contextlib import contextmanager
from requests.adapters import HTTPAdapter
from typing import Any
from urllib3.connection import HTTPConnection, HTTPSConnection
from urllib3.connectionpool import HTTPConnectionPool, HTTPSConnectionPool
from urllib3.poolmanager import PoolManager

_DEFAULT_TIMEOUT: Incomplete
_DNS_POOL: Incomplete
_DNS_SLOTS: Incomplete
_active_tracker: contextvars.ContextVar[ConnectionTracker | None]
_CGN_SHARED_V4: Incomplete
_NAT64_NETWORKS: Incomplete

def is_public_ip_address(value):
    """Return true for an ordinary public unicast IP address."""
def is_secure_http_url(url):
    """Validate a URL before it is used as a request target.

    A valid URL:
     - uses HTTPS
     - points at a valid hostname or IP address
     - carries no username or password, even an empty one
     - has a usable port
     - has no fragment, which would not reach the server

    Private hosts remain valid for self-hosted services. Returns ``True``
    when all checks pass and ``False`` otherwise.
    """
def read_bounded_response(r, max_bytes, chunk_size: int = 65536):
    """Read and close a streamed response.

    Return ``None`` if the response exceeds ``max_bytes``; otherwise,
    return the bytes read.
    """
def _release_dns_slot(_future) -> None:
    """Release a DNS slot only after its lookup has actually stopped."""
def _set_socket_options(sock, options) -> None:
    '''Apply the same socket options urllib3 would normally configure.

    Three shapes of option arrive here, and all three are supported on
    purpose:

    - ``(level, option, value)``, which is what urllib3 itself supplies.
    - ``(level, option, value, "tcp"|"udp")``, which urllib3-future adds so
      one option list can describe both transports. Apprise never requires
      urllib3-future, but a host may well have it installed, and an option
      it supplies must not raise here.
    - ``(level, option, None, length)``, Python\'s own form for an option
      given by length rather than by value.

    The tests build each shape by hand instead of installing anything, so
    they also pass on systems that ship the older urllib3 1.26 series.
    '''

class HTTPPolicy:
    """Validate URLs and pin connections to approved DNS answers.

    ``url_filter`` and ``address_filter`` return true for allowed values.
    They are optional so applications can enforce only the rules they need.
    """
    url_filter: Incomplete
    address_filter: Incomplete
    resolve_timeout: Incomplete
    def __init__(self, url_filter=None, address_filter=None, resolve_timeout: float = 5.0) -> None: ...
    def validate_url(self, url) -> None:
        """Raise InvalidURL when a request URL is not approved."""
    def resolve(self, host, port):
        """Resolve once and return approved connection addresses."""
    def create_connection(self, host, port, timeout=..., source_address=None, socket_options=None):
        """Connect to a previously validated DNS answer."""

class _PolicyConnectionMixin:
    """Route urllib3 connections through an HTTPPolicy."""
    policy: Incomplete
    def _new_conn(self):
        """Open a pinned socket while retaining the original TLS hostname."""

def _shut_down(conn: Any) -> None:
    """End a connection, waking any read still waiting on it."""

class ConnectionTracker:
    """The connections one download is using, so they can be cut off.

    Once cut off, a connection the download uses afterwards is ended
    straight away, so one opened just as time runs out cannot slip through.
    """
    __slots__: Incomplete
    _lock: Incomplete
    connections: set[Any]
    expired: bool
    finished: bool
    def __init__(self) -> None:
        """Start with no connections."""
    def add(self, conn: Any) -> None:
        """Track a connection the download is about to use."""
    def release(self, conn: Any) -> None:
        """Stop tracking a connection that goes back to its pool."""
    def cut_off(self) -> None:
        """End every connection in use, and any the download uses later."""
    def finish(self) -> None:
        """Mark the download over, so a late cut off changes nothing."""

class WatchdogUnavailableError(RuntimeError):
    """No thread could be started to keep a download's time limit."""

class _Watchdog:
    """One thread that cuts off each tracked download once its time is up."""
    _wake: Incomplete
    _due: list[tuple[float, int, ConnectionTracker]]
    _order: Incomplete
    _stale: int
    _thread: threading.Thread | None
    def __init__(self) -> None:
        """Start with nothing to watch and no thread yet."""
    def watch(self, tracker: ConnectionTracker, deadline: float) -> None:
        """Cut off ``tracker`` once ``time.monotonic()`` passes ``deadline``.

        Raises WatchdogUnavailableError if no thread can be started to
        watch it, so a download never runs without its time limit.
        """
    def forget(self) -> None:
        """Note that one of the downloads being watched is over."""
    def _run(self) -> None:
        """Cut off each download in turn as its time runs out."""

_WATCHDOG: Incomplete

@contextmanager
def track_connections(tracker: ConnectionTracker, deadline: float | None = None) -> Iterator[None]:
    """Track the connections used meanwhile, and cut them off in time.

    - ``tracker``: each connection used in this thread is added to it.
    - ``deadline``: a ``time.monotonic()`` value to cut them off at, or
      ``None`` for no limit.
    - Raises WatchdogUnavailableError if no thread can be started to keep
      the time.
    - Only tracked_session() and HTTPPolicySession connections can be
      reached; other transports keep theirs out of reach.
    """
def _track(conn: Any) -> None:
    """Add a connection to the download in progress, if one is tracked."""

class _TrackedConnectionMixin:
    """Let the download using a connection cut it off at any time."""
    apprise_tracker: ConnectionTracker | None
    apprise_sock: socket.socket | None
    apprise_opening: socket.socket | None
    def _new_conn(self) -> socket.socket:
        """Open the socket, and let the download reach it straight away."""
    def connect(self) -> None:
        """Open the connection, then let the download reach it."""
    def _opened(self, sock: socket.socket | None) -> None:
        """Swap the copy used while connecting for the finished socket.

        - ``sock``: the connection's socket, or ``None`` if it failed to
          open, in which case the socket being opened is closed too.
        """
    response_class: Incomplete
    def _tunnel(self) -> None:
        """Open a tunnel through a proxy, closing its reply if that fails."""
    def request(self, *args: Any, **kwargs: Any) -> Any:
        """Send a request, new connection or reused, as a tracked one."""

class _TrackedPoolMixin:
    """Stop tracking a connection once it goes back to its pool."""
    def _put_conn(self, conn: Any) -> None:
        """Release a connection from its download before pooling it."""

class _TrackedHTTPConnection(_TrackedConnectionMixin, HTTPConnection):
    """An HTTP connection a download can cut off."""
class _TrackedHTTPSConnection(_TrackedConnectionMixin, HTTPSConnection):
    """An HTTPS connection a download can cut off."""

class _TrackedHTTPConnectionPool(_TrackedPoolMixin, HTTPConnectionPool):
    """Use connections a download can cut off for HTTP."""
    ConnectionCls = _TrackedHTTPConnection

class _TrackedHTTPSConnectionPool(_TrackedPoolMixin, HTTPSConnectionPool):
    """Use connections a download can cut off for HTTPS."""
    ConnectionCls = _TrackedHTTPSConnection

_TRACKED_POOLS: dict[type, type]

def _tracked_pool(pool_cls: type) -> type:
    """Return a pool like ``pool_cls`` whose connections can be cut off."""
def _track_pools(manager: PoolManager) -> None:
    """Make every pool ``manager`` creates from now on a tracked one."""

class _TrackedHTTPAdapter(HTTPAdapter):
    """Install connection pools a download can cut off into Requests."""
    def init_poolmanager(self, connections: int, maxsize: int, block: bool = False, **pool_kwargs: Any) -> None:
        """Create the normal manager, then replace its pool classes."""
    def proxy_manager_for(self, proxy: str, **proxy_kwargs: Any) -> Any:
        """Create the normal proxy manager, then replace its pool classes."""

def tracked_session() -> requests.Session:
    """Return a plain Requests session that track_connections() can reach.

    Connections through a proxy are tracked too.
    """
def _policy_pool_classes(policy):
    """Build connection pools bound to one request policy."""

class _PolicyHTTPAdapter(HTTPAdapter):
    """Install policy-aware connection pools into Requests."""
    policy: Incomplete
    def __init__(self, policy, *args, **kwargs) -> None: ...
    _pool_connections: Incomplete
    _pool_maxsize: Incomplete
    _pool_block: Incomplete
    poolmanager: Incomplete
    def init_poolmanager(self, connections, maxsize, block: bool = False, **pool_kwargs) -> None:
        """Create the normal manager, then replace its pool classes."""
    def proxy_manager_for(self, proxy, **proxy_kwargs) -> None:
        """Reject proxies because they resolve targets outside this policy."""

class HTTPPolicySession(requests.Session):
    """A Requests session that validates every hop and pins its DNS result."""
    policy: Incomplete
    trust_env: bool
    def __init__(self, policy) -> None:
        """Create a session that enforces the given HTTPPolicy."""
    def send(self, request, **kwargs):
        """Validate the initial URL and every redirect before transmission."""
