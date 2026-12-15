from .. import exception as exception
from ..common import NotifyFormat as NotifyFormat, NotifyType as NotifyType
from ..exception import AppriseImproperlyConfigured as AppriseImproperlyConfigured
from ..url import PrivacyMode as PrivacyMode
from ..utils.parse import parse_bool as parse_bool, parse_list as parse_list, validate_regex as validate_regex
from .base import NotifyBase as NotifyBase
from _typeshed import Incomplete

NOTIFY_SIMPLEPUSH_ENCRYPTION: bool
SIMPLEPUSH_INTEGRATION_PREFIX: str
SIMPLEPUSH_PRIORITIES: Incomplete
SIMPLEPUSH_PRIORITY_MAP: Incomplete

class NotifySimplePush(NotifyBase):
    """A wrapper for Simplepush; every message is sent as a task."""
    requirements: Incomplete
    service_name: str
    service_url: str
    secure_protocol: Incomplete
    setup_url: str
    notify_url: str
    attachment_url: str
    user_url: str
    integration_keys_url: str
    notify_format: Incomplete
    attachment_support: bool
    links_max: int
    body_maxlen: int
    title_maxlen: int
    encrypted_maxlen: Incomplete
    templates: Incomplete
    template_tokens: Incomplete
    template_args: Incomplete
    token: Incomplete
    integration: Incomplete
    _credential: Incomplete
    _seed: Incomplete
    broadcast: Incomplete
    shared: Incomplete
    topics: Incomplete
    members: Incomplete
    priority: Incomplete
    critical_volume: Incomplete
    sptag: Incomplete
    links: Incomplete
    topic_auth_token: Incomplete
    _keys: Incomplete
    _account_salt: Incomplete
    _org_keys: Incomplete
    def __init__(self, token, targets=None, broadcast=None, shared=None, priority=None, critical_volume=None, sptag=None, links=None, topic_auth_token=None, **kwargs) -> None:
        """Initialize Simplepush Object."""
    def _auth_headers(self):
        """The sender credential."""
    def _derive_key(self, salt):
        '''Derives the (key, fingerprint) for the password and salt.

        The salt is the topic for topic sends and the account\'s password salt
        for sends to your own devices:

            sha256(salt)[:16] --Argon2id(password)--> master (64 bytes)
            HKDF-SHA256 expand(master, "symmetric-key") --> key (32 bytes)
            fingerprint = base64(sha256(key)[:8])
        '''
    @staticmethod
    def _seal(data, key):
        """XChaCha20-Poly1305; 24 byte nonce + ciphertext + 16 byte tag."""
    @staticmethod
    def _encrypt(content, key):
        """Encrypts a text field; base64 of the sealed UTF-8 bytes."""
    def _get_json(self, url, what):
        """GETs a JSON object with the sender credential, or None."""
    def _password_salt(self):
        """Fetches the salt of the Personal Password, or None on failure."""
    def _org_key_set(self):
        """Opens the organization keys wrapped for the integration token.

        Returns {version: key}, empty when the organization has no
        encryption, or None on failure.
        """
    def _encryption(self, kind, target):
        """The (key, marker) to encrypt a task with; (None, None) sends it
        in the clear and None means the key could not be obtained."""
    @staticmethod
    def _error_message(r):
        """The server's error message followed by a separator, or ''."""
    def send(self, body, title: str = '', notify_type=..., attach=None, **kwargs):
        """Perform Simplepush Notification."""
    def _send(self, payload, target):
        """Creates one task; returns the parsed response or None."""
    def _upload(self, attachment_id, blob):
        """Uploads one attachment: presign, PUT the bytes, complete.

        A failed upload is reported to the server so the recipient sees it
        as failed instead of waiting for it.
        """
    @property
    def url_identifier(self):
        """Returns all of the identifiers that make this URL unique from
        another simliar one.

        Targets or end points should never be identified here.
        """
    def url(self, privacy: bool = False, *args, **kwargs):
        """Returns the URL built dynamically based on specified arguments."""
    def __len__(self) -> int:
        """Returns the number of targets associated with this notification."""
    @staticmethod
    def parse_url(url):
        """Parses the URL and returns enough arguments that can allow us to re-
        instantiate this object."""
    @staticmethod
    def runtime_deps():
        """Return a tuple of top-level Python package names that this plugin
        imported as optional runtime dependencies.
        """
