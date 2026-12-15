from .e2ee import MatrixSASVerification as MatrixSASVerification, verify_device_keys as verify_device_keys
from _typeshed import Incomplete

EVENT_REQUEST: str
EVENT_READY: str
EVENT_START: str
EVENT_ACCEPT: str
EVENT_CANCEL: str
EVENT_KEY: str
EVENT_MAC: str
EVENT_DONE: str
SAS_METHOD: Incomplete
REQUEST_MAX_PAST_MS: Incomplete
REQUEST_MAX_FUTURE_MS: Incomplete
MAX_ID_LEN: int
MAX_DEVICE_KEYS: int
MAX_RESPONSE_BYTES: Incomplete

def _valid_id(value):
    """Return whether a Matrix ID is a non-empty string within our limit."""

SYNC_FILTER: Incomplete
FALLBACK_SYNC_POLL_MS: int
MIN_SYNC_POLL_MS: int

def _sync_poll_ms(plugin):
    """Return a safe polling interval based on the configured read timeout."""
def store_verified_binding(plugin):
    """Remember that the current custom E2EE identity completed SAS."""
def refresh_verified_state(plugin):
    """Refresh the identity state needed to retain SAS trust.

    A changed device or E2EE account requires verification again. Other
    cached Matrix state is left untouched.
    """
def auto_verify(plugin):
    """Automatically complete one same-user SAS verification for *plugin*.

    This is the entry point for the opt-in ``autoverify=yes`` bootstrap.
    """

class MatrixSASAutoVerifier:
    """Complete one same-user SAS verification.

    Each instance handles one transaction and is discarded afterward.
    """
    plugin: Incomplete
    active: Incomplete
    deadline: Incomplete
    def __init__(self, plugin) -> None:
        """Bind this verifier to the owning NotifyMatrix instance."""
    def _bounded_fetch(self, path, bound_sec=None, best_effort: bool = False, **kwargs):
        """Fetch within this verification attempt's remaining time.

        ``bound_sec`` can shorten a call. ``best_effort`` allows the final
        cancellation request after the deadline.
        """
    def run(self):
        """Poll ``/sync`` until a SAS verification completes or expires."""
    def _handle_event(self, event):
        """Dispatch one ``/sync`` to-device event.

        Returns ``True``/``False`` when verification has reached a final
        outcome, or ``None`` to keep polling.
        """
    def _handle_request(self, sender, content):
        """Handle ``m.key.verification.request``."""
    def _handle_cancel(self, content):
        """Handle ``m.key.verification.cancel`` from the peer."""
    def _handle_start(self, sender, content):
        """Handle ``m.key.verification.start``."""
    def _handle_key(self, sas, sender, content):
        """Handle ``m.key.verification.key``."""
    def _handle_mac(self, sas, content):
        """Handle ``m.key.verification.mac``."""
    def _handle_done(self, sas):
        """Handle ``m.key.verification.done``."""
    def _send_event(self, event_type, user_id, device_id, content, best_effort: bool = False):
        """Send one unencrypted SAS event to a specific Matrix device."""
    def _cancel(self, code, reason):
        """Cancel the active SAS transaction on the peer device."""
    def _fail(self, code, reason):
        """Cancel the active transaction (if any) and report failure."""
    def _peer_keys(self, user_id, device_id):
        """Return validated device and advertised cross-signing keys."""
