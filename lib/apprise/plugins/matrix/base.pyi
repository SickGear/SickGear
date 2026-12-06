from . import sas as sas
from ...common import NotifyFormat as NotifyFormat, NotifyImageSize as NotifyImageSize, NotifyType as NotifyType, PersistentStoreMode as PersistentStoreMode
from ...conversion import html_to_text as html_to_text, markdown_to_html as markdown_to_html
from ...exception import AppriseImproperlyConfigured as AppriseImproperlyConfigured, ApprisePluginException as ApprisePluginException
from ...url import PrivacyMode as PrivacyMode
from ...utils.http import is_secure_http_url as is_secure_http_url, read_bounded_response as read_bounded_response
from ...utils.parse import is_hostname as is_hostname, parse_bool as parse_bool, parse_list as parse_list, validate_regex as validate_regex
from ..base import NotifyBase as NotifyBase
from .e2ee import MATRIX_E2EE_SUPPORT as MATRIX_E2EE_SUPPORT, MatrixMegOlmSession as MatrixMegOlmSession, MatrixOlmAccount as MatrixOlmAccount, encrypt_attachment as encrypt_attachment, verify_device_keys as verify_device_keys, verify_signed_otk as verify_signed_otk
from .sizing import MATRIX_EVENT_BYTE_LIMIT as MATRIX_EVENT_BYTE_LIMIT, MATRIX_EVENT_SAFETY_MARGIN as MATRIX_EVENT_SAFETY_MARGIN
from _typeshed import Incomplete
from collections.abc import Generator
from typing import Any

MATRIX_V1_WEBHOOK_PATH: str
MATRIX_V2_API_PATH: str
MATRIX_V3_API_PATH: str
MATRIX_V3_MEDIA_PATH: str
MATRIX_V2_MEDIA_PATH: str

class MatrixDiscoveryException(ApprisePluginException):
    """Apprise Matrix Exception Class."""

MATRIX_HTTP_ERROR_MAP: Incomplete
IS_ROOM_ALIAS: Incomplete
IS_ROOM_ID: Incomplete
IS_USER: Incomplete
IS_IMAGE: Incomplete

class MatrixMessageType:
    """The Matrix Message types."""
    TEXT: str
    NOTICE: str

MATRIX_MESSAGE_TYPES: Incomplete

class MatrixVersion:
    V2: str
    V3: str

MATRIX_VERSIONS: Incomplete

class MatrixWebhookMode:
    DISABLED: str
    MATRIX: str
    SLACK: str
    T2BOT: str
    HOOKSHOT: str

MATRIX_WEBHOOK_MODES: Incomplete

class NotifyMatrix(NotifyBase):
    """A wrapper for Matrix Notifications."""
    service_name: str
    service_url: str
    protocol: str
    secure_protocol: str
    attachment_support: bool
    setup_url: str
    notify_format: Incomplete
    image_size: Incomplete
    title_maxlen: int
    overflow_amalgamate_title: bool
    body_maxlen_default: int
    body_maxlen_e2ee: int
    request_rate_per_sec: float
    default_retries: int
    default_wait_ms: int
    storage_mode: Incomplete
    default_cache_expiry_sec: Incomplete
    default_autoverify_timeout_sec: int
    default_autoverify_retry_cooldown_sec: Incomplete
    default_autoverify_refresh_interval_sec: Incomplete
    discovery_base_key: str
    discovery_identity_key: str
    discovery_cache_length_sec: int
    max_response_bytes: Incomplete
    templates: Incomplete
    template_tokens: Incomplete
    template_args: Incomplete
    access_token: Incomplete
    rooms: Incomplete
    users: Incomplete
    home_server: Incomplete
    user_id: Incomplete
    device_id: Incomplete
    transaction_id: int
    _e2ee_account: Incomplete
    include_image: Incomplete
    discovery: Incomplete
    hsreq: Incomplete
    webhook_path: Incomplete
    autoverify: Incomplete
    e2ee: Incomplete
    _autoverify_lock: Incomplete
    mode: Incomplete
    version: Incomplete
    msgtype: Incomplete
    def __init__(self, targets=None, mode=None, msgtype=None, version=None, include_image=None, discovery=None, hsreq=None, webhook_path=None, e2ee=None, autoverify=None, **kwargs) -> None:
        """Initialize Matrix Object."""
    def _build_send_calls(self, body=None, title=None, body_format=None, **kwargs) -> Generator[Incomplete, Incomplete]:
        """Choose a content-aware limit before normal framework splitting.

        A normalized preview sizes direct events without changing the values
        passed to the framework. This preserves its trimming behavior and
        warnings while accounting for JSON, rich text, titles, and E2EE.
        """
    def send(self, body, title: str = '', notify_type=..., body_format=None, **kwargs):
        """Perform Matrix Notification."""
    def dialect_convert(self, body: str, body_format: NotifyFormat | None = None, *args: Any, **kwargs: Any) -> str:
        """Render CommonMark as HTML for Matrix's rich-text fields.

        Slack webhooks keep CommonMark and receive HTML as plain text.
        """
    def _matrix_html_body(self, body: str, body_format: NotifyFormat | None, body_passthrough: bool | None) -> str:
        """Return the HTML sent in Matrix's formatted body."""
    def _matrix_plain_fallback(self, body, body_format, body_passthrough):
        """Build Matrix's plain-text fallback.

        Strip confirmed HTML or Markdown. Preserve plain and passthrough
        content because its source format is unknown.
        """
    def _send_webhook_notification(self, body, title: str = '', notify_type=..., **kwargs):
        """Perform Matrix Notification as a webhook."""
    _re_slack_formatting_map: Incomplete
    _re_slack_formatting_rules: Incomplete
    def _slack_webhook_payload(self, body, title: str = '', notify_type=..., body_format=None, **kwargs):
        """Format the payload for a Slack based message."""
    def _matrix_webhook_payload(self, body, title: str = '', notify_type=..., body_format=None, body_passthrough=None, **kwargs):
        """Format the payload for a Matrix based message."""
    def _t2bot_webhook_payload(self, body, title: str = '', notify_type=..., **kwargs):
        """Format the payload for a T2Bot Matrix based messages."""
    def _hookshot_webhook_payload(self, body, title: str = '', notify_type=..., body_format=None, body_passthrough=None, **kwargs):
        """Format the payload for a matrix-hookshot webhook."""
    def _send_server_notification(self, body, title: str = '', notify_type=..., attach=None, body_format=None, body_passthrough=None, **kwargs):
        """Perform Direct Matrix Server Notification (no webhook)"""
    def _send_attachments(self, attach):
        """Posts all of the provided attachments."""
    def _register(self):
        """Register with the service if possible."""
    def _login(self):
        """Acquires the matrix token required for making future requests.

        If we fail we return False, otherwise we return True
        """
    def _whoami(self):
        """Resolve user_id, device_id, and home_server via GET /account/whoami.

        Raw access tokens skip login, so this fetches the missing identity
        values and caches them. Returns ``True`` on success.
        """
    def _logout(self):
        """Relinquishes token from remote server."""
    def _room_join(self, room):
        """Joins a matrix room if we're not already in it.

        Otherwise it attempts to create it if it doesn't exist and
        always returns the room_id if it was successful, otherwise it
        returns None
        """
    def _room_create(self, room):
        """Creates a matrix room and return it's room_id if successful
        otherwise None is returned."""
    def _joined_rooms(self):
        """Returns a list of the current rooms the logged in user is a
        part of."""
    def _room_id(self, room):
        """Get room id from its alias.
        Args:
            room (str): The room alias name.

        Returns:
            returns the room id if it can, otherwise it returns None
        """
    def _loggable_content(self, content, credentials: bool = False):
        """Return enough of a reply for a useful debug log entry.

        A reply to a request that carried our password is held back while
        secure logging is on.
        """
    def _fetch(self, path, payload=None, params=None, attachment=None, method: str = 'POST', url_override=None, ok_status=None, timeout=None, max_retry_wait=None, max_response_bytes=None, credentials: bool = False, auth: bool = True):
        """Send a Matrix HTTP request and normalize its result.

        Returns ``(success, response, status_code)``. Invalid JSON uses an
        empty response. Optional arguments accept expected status codes and
        limit request time, retry delays, or response size.

        Set ``credentials`` when the payload contains a password. This hides
        the payload from logs and prevents redirects to another server.

        Set ``auth`` to False for probes that must not carry our access token.
        """
    def _e2ee_room_encrypted(self, room_id):
        """Return ``True`` if *room_id* has E2EE enabled on the server.

        The result is cached in the persistent store so subsequent sends
        to the same room do not issue additional network requests.
        """
    def _e2ee_binding_key(self):
        """Return the identity shared by this device and E2EE account.

        Keys uploaded status must match the current Matrix device identity
        and the account keys we are about to use. This lets us recover from
        cached state where the homeserver assigned a different device_id or
        where the local E2EE account changed.  A changed user, device, or
        account key must not reuse cached trust.
        """
    def _e2ee_auto_verify(self):
        """Automatically complete one same-user SAS verification.

        This delegates the opt-in bootstrap to the Matrix SAS helper.
        """
    def _e2ee_refresh_verified_state(self):
        """Extend SAS verification trust after a successful send.

        The Matrix SAS helper refreshes only identity-related state.
        """
    def _e2ee_setup(self):
        """Ensure the E2EE device account exists and keys are uploaded.

        Restores or creates the local account, then uploads device keys when
        the current server identity has not received them. Returns a boolean.
        """
    def _e2ee_upload_keys(self):
        """POST device keys to ``/_matrix/client/v3/keys/upload``.

        No one-time keys are published.  Apprise only sends, and a key
        share consumes the recipient's one-time keys, never ours, so any
        we upload would sit unused on the server.
        """
    def _e2ee_get_megolm(self, room_id):
        """Return the current outbound MegOLM session for *room_id*.

        Creates a new session when none exists or when the existing one
        has reached the rotation threshold.  Also clears the
        ``e2ee_key_shared_*`` flag so the new session key is re-shared.
        """
    def _e2ee_save_megolm(self, room_id, session) -> None:
        """Persist the updated MegOLM session state."""
    def _e2ee_room_members(self, room_id):
        '''Query device keys for all joined members of *room_id*.

        Returns a nested dict::

            {user_id: {device_id: {"curve25519": ..., "ed25519": ...}}}

        Returns ``None`` on HTTP failure, empty dict when the room has
        no members (unlikely but tolerated).
        '''
    def _e2ee_share_room_key(self, room_id, session):
        """Send the MegOLM session key to all devices in *room_id*.

        Flow:
          1. Fetch joined-member device keys via /keys/query
          2. Claim one-time keys via /keys/claim
          3. Create outbound Olm sessions and encrypt the room-key event
          4. Deliver via PUT /sendToDevice/m.room.encrypted/{txnId}

        Returns ``True`` on success (partial device failures are
        tolerated), ``False`` only when a critical step fails.
        """
    def _e2ee_send_to_room(self, room_id, body, title, notify_type, body_format=None, body_passthrough=None):
        """Encrypt and send one message to *room_id* via MegOLM.

        Shares the MegOLM session key with room members when the
        session is new or has just been rotated.
        Returns ``True`` on success, ``False`` on failure.
        """
    def _e2ee_send_attachment(self, attachment, room_id, session):
        """Encrypt *attachment* and deliver it to *room_id* via MegOLM.

        Steps:
        1. Read the file into memory and encrypt with AES-256-CTR.
        2. Upload the ciphertext to the media server (content_uri).
        3. Build an ``m.room.message`` inner event whose ``file`` field
           carries the EncryptedFile metadata (key + iv + sha256).
        4. Encrypt the inner event with MegOLM and PUT to the room.

        Returns ``True`` on success, ``False`` on any failure.
        """
    def _dm_room_find_or_create(self, user):
        """Resolve *user* (``@localpart`` or ``@localpart:homeserver``)
        to a Matrix room ID suitable for direct messaging.

        Lookup order:
        1. Persistent-store cache.
        2. ``GET /user/{selfId}/account_data/m.direct`` -- check whether
           an existing DM room already exists for this user.
        3. ``POST /createRoom`` with ``is_direct=true`` and an invite for
           the target user.  The ``m.direct`` account-data entry is then
           updated so other clients also recognise the room as a DM.

        Returns the room ID string on success, or ``None`` on failure.
        """
    def __del__(self) -> None:
        """Ensure we relinquish our token."""
    @property
    def body_maxlen(self):
        """Return the body character limit for the current message.

        Direct sends use the content-aware value while chunks are prepared.
        Reads outside preparation use the normal encrypted fallback, while
        webhook modes always retain their standard flat limit.
        """
    @property
    def url_identifier(self):
        """Returns all of the identifiers that make this URL unique from
        another simliar one.

        Targets or end points should never be identified here.
        """
    @staticmethod
    def runtime_deps():
        """Return runtime dependency package names.

        E2EE support requires the `cryptography` package.
        """
    def url(self, privacy: bool = False, *args, **kwargs):
        """Returns the URL built dynamically based on specified
        arguments."""
    def __len__(self) -> int:
        """Returns the number of targets associated with this
        notification."""
    @staticmethod
    def parse_url(url):
        """Parses the URL and returns enough arguments that can allow us
        to re-instantiate this object."""
    @staticmethod
    def parse_native_url(url):
        """
        Support https://webhooks.t2bot.io/api/v1/matrix/hook/WEBHOOK_TOKEN/
        """
    def server_discovery(self):
        """
        Home Server Discovery as documented here:
           https://spec.matrix.org/v1.11/client-server-api/#well-known-uri
        """
    @property
    def base_url(self):
        """Returns the base_url if known."""
    @property
    def identity_url(self):
        """Returns the identity_url if known."""
