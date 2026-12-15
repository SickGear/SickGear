from ...logger import logger as logger
from ...utils.http import HTTPPolicy as HTTPPolicy, is_public_ip_address as is_public_ip_address
from ...utils.socket import AppriseSocketError as AppriseSocketError, SocketTransport as SocketTransport
from .crypto import NostrKey as NostrKey
from _typeshed import Incomplete
from typing import Any

WS_ACCEPT_GUID: str
WS_CONTINUATION: int
WS_TEXT: int
WS_CLOSE: int
WS_PING: int
WS_PONG: int
WS_MAX_HEADER: int
WS_MAX_MESSAGE: int
RELAY_MAX_EVENTS: int
RELAY_MAX_ADDRESSES: int

class RelayTransport(SocketTransport):
    """A socket that checks TLS against the relay's name.

    This lets us connect to an address we looked up and checked ourselves
    while still confirming the relay's certificate by its own name.
    """
    server_hostname: Incomplete
    def __init__(self, server_hostname: str, *args: Any, **kwargs: Any) -> None:
        """Remember the relay's own name for TLS."""
    def _server_hostname_for_tls(self) -> str:
        """Always use the relay's own name, never a reverse lookup."""
    _connect_timeout: Incomplete
    def connect(self, timeout: float | None = None) -> None:
        """Connect, optionally allowing less time than usual."""

class NostrRelay:
    """One websocket connection to a Nostr relay."""
    url: Incomplete
    secure: Incomplete
    host: Incomplete
    port: Incomplete
    path: Incomplete
    host_header: Incomplete
    key: Incomplete
    user_agent: Incomplete
    public_only: Incomplete
    connect_timeout: Incomplete
    timeout: Incomplete
    transport: Incomplete
    _buffer: Incomplete
    _challenge: str | None
    def __init__(self, url: str, key: NostrKey, verify: bool = True, timeout: tuple[float, float] = (4.0, 4.0), user_agent: str = 'Apprise', public_only: bool = False) -> None:
        """Prepare a connection to the relay at ``url``.

        Set ``public_only`` for relays that someone else told us about, so
        we never connect to a private address.
        """
    def __enter__(self) -> NostrRelay:
        """Connect when used in a ``with`` block."""
    def __exit__(self, *args: Any) -> None:
        """Disconnect when leaving a ``with`` block."""
    def connect(self) -> None:
        """Open the connection and perform the websocket handshake."""
    def _connect_public(self) -> None:
        """Connect to one of the relay's public addresses, in turn."""
    def close(self) -> None:
        """Say goodbye to the relay and close the socket."""
    def publish(self, event: dict[str, Any]) -> tuple[bool, str]:
        """Send ``event`` and return whether the relay accepted it."""
    def query(self, filters: dict[str, Any]) -> list[dict[str, Any]]:
        """Return the stored events that match ``filters``."""
    def _subscribe(self, sub_id: str, filters: dict[str, Any], events: list[dict[str, Any]]) -> str | None:
        """Collect events into ``events``; return why it closed, if it did."""
    def _authenticate(self) -> bool:
        """Answer the relay's NIP-42 challenge; return True if accepted."""
    def _wait_ok(self, event_id: str) -> tuple[bool, str]:
        """Wait for the relay's OK reply about ``event_id``."""
    def _send(self, message: list[Any]) -> None:
        """Send one protocol message as a websocket text frame."""
    def _recv(self, deadline: float) -> list[Any]:
        """Return the next protocol message from the relay."""
    def _read_frame(self, deadline: float) -> tuple[int, bytes]:
        """Return the first header byte and payload of the next frame."""
    def _write_frame(self, opcode: int, payload: bytes) -> None:
        """Send one masked websocket frame."""
    def _fill(self, deadline: float) -> None:
        """Read more data from the relay into our buffer."""
