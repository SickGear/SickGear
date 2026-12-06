from . import templates as templates
from ...common import NotifyFormat as NotifyFormat, NotifyType as NotifyType, PersistentStoreMode as PersistentStoreMode
from ...conversion import convert_between as convert_between
from ...exception import AppriseImproperlyConfigured as AppriseImproperlyConfigured
from ...logger import logger as logger
from ...url import PrivacyMode as PrivacyMode
from ...utils.parse import formataddr as formataddr, is_email as is_email, is_hostname as is_hostname, is_ipaddr as is_ipaddr, parse_bool as parse_bool, parse_choice as parse_choice, parse_emails as parse_emails
from ..base import NotifyBase as NotifyBase
from .common import AppriseEmailException as AppriseEmailException, EmailMessage as EmailMessage, SECURE_MODES as SECURE_MODES, SecureMailMode as SecureMailMode, WebBaseLogin as WebBaseLogin
from .smtp import AppriseSMTPController as AppriseSMTPController
from _typeshed import Incomplete

class PGPMode:
    """PGP security mode for outbound email."""
    NONE: str
    SIGN: str
    ENCRYPT: str

PGP_MODES: Incomplete
PGP_MODE_DEFAULT: Incomplete
SENDER_TRIM: str

class NotifyEmail(NotifyBase):
    """
    A wrapper to Email Notifications

    """
    service_name: str
    protocol: str
    secure_protocol: str
    setup_url: str
    attachment_support: bool
    storage_mode: Incomplete
    notify_format: Incomplete
    socket_connect_timeout: float
    templates: Incomplete
    template_tokens: Incomplete
    template_args: Incomplete
    template_kwargs: Incomplete
    targets: Incomplete
    invalid_targets: Incomplete
    cc: Incomplete
    bcc: Incomplete
    reply_to: Incomplete
    names: Incomplete
    headers: Incomplete
    from_addr: Incomplete
    smtp_host: Incomplete
    secure_mode: Incomplete
    host: Incomplete
    secure: bool
    port: Incomplete
    pgp_mode: Incomplete
    use_wkd: Incomplete
    pgp: Incomplete
    pgp_key: Incomplete
    pgp_privkey: Incomplete
    inline: Incomplete
    def __init__(self, smtp_host=None, from_addr=None, secure_mode=None, targets=None, cc=None, bcc=None, reply_to=None, headers=None, pgp_mode=None, pgp_key=None, pgp_privkey=None, use_wkd: bool = False, inline=None, **kwargs) -> None:
        """
        Initialize Email Object

        The smtp_host and secure_mode can be automatically detected depending
        on how the URL was built
        """
    def _protocol_headers(self, body):
        """Return protocol headers supplied by an Email subclass."""
    user: Incomplete
    def apply_email_defaults(self, secure_mode=None, port=None, **kwargs) -> None:
        """Apply provider defaults inferred from the sender address."""
    def send(self, body, title: str = '', notify_type=..., attach=None, body_format=None, **kwargs):
        """Perform Email Notification."""
    def _url_address(self, email: str, name: str | None = None) -> str:
        """Return ``email`` with its display name (if any) for url().

        - ``name`` is looked up when not given.
        """
    def url(self, privacy: bool = False, *args, **kwargs):
        """
        Returns the URL built dynamically based on specified arguments.
        """
    @property
    def url_identifier(self):
        """
        Returns all of the identifiers that make this URL unique from
        another similar one. Targets or end points should never be identified
        here.
        """
    def __len__(self) -> int:
        """
        Returns the number of targets associated with this notification
        """
    @staticmethod
    def named_sender(from_addr: str | None, name: object) -> str:
        """Return the sender with the deprecated name option folded in.

        - name is the old way to set the sender's name. It still works in a
          URL or YAML file but is left out of the listed options, since
          from= takes a name, an address or both (from=Name <address>)
        - url() only ever writes from=
        """
    @staticmethod
    def parse_url(url):
        """
        Parses the URL and returns enough arguments that can allow
        us to re-instantiate this object.

        """
    @staticmethod
    def _get_charset(input_string):
        """Use UTF-8 only when text contains non-ASCII characters.

        Encoding ASCII unnecessarily can trigger spam filters such as
        Rspamd's ``SUBJ_EXCESS_QP`` rule.
        """
    @staticmethod
    def prepare_emails(subject, body, from_addr, to, cc: set | None = None, bcc: set | None = None, reply_to: set | None = None, smtp_host=None, notify_format=..., attach=None, headers: dict | None = None, names=None, pgp=None, pgp_mode=..., inline: bool = False, tzinfo=None):
        """Yield prepared email messages.

        - ``from_addr`` is ``(name, address)``; ``to`` contains those pairs.
        - ``cc`` and ``bcc`` are address sets; ``reply_to`` is one address.
        - ``smtp_host`` forms the Message-ID, and ``notify_format`` selects
          plain text or HTML.
        - ``attach`` contains Apprise attachments; ``headers`` adds headers.
        - ``names`` maps addresses to display names for CC and BCC entries.
        - ``pgp`` supplies signing or encryption. ``PGPMode.SIGN`` may also
          encrypt when a recipient key is available.
        """
    @staticmethod
    def runtime_deps():
        """Return this plugin's optional package names."""
