from ..apprise_attachment import AppriseAttachment as AppriseAttachment
from ..asset import AppriseAsset as AppriseAsset
from ..exception import AppriseImproperlyConfigured as AppriseImproperlyConfigured, ApprisePluginException as ApprisePluginException
from ..logger import logger as logger
from ..utils.cwe312 import cwe312_loggable as cwe312_loggable
from _typeshed import Incomplete

def _ensure_imghdr_shim() -> None:
    """Install a minimal imghdr shim when the module is absent.

    PGPy 0.6.0 still imports this module after Python 3.13 removed it.
    Apprise does not use PGPy's image detection, so a minimal fallback is
    sufficient.
    """

PGP_SUPPORT: bool

class ApprisePGPException(ApprisePluginException):
    """Raised when PGP processing fails."""
    def __init__(self, message, error_code: int = 602) -> None: ...

class ApprisePGPController:
    """Manage PGP keys, signing, encryption, and discovery."""
    max_pgp_public_key_size: int
    max_pgp_private_key_size: int
    __key_lookup: Incomplete
    path: Incomplete
    email: Incomplete
    wkd: Incomplete
    asset: Incomplete
    _pub_keyfile: Incomplete
    _prv_keyfile: Incomplete
    def __init__(self, path, pub_keyfile=None, prv_keyfile=None, email=None, asset=None, wkd=None, **kwargs) -> None:
        """Configure PGP key storage and discovery.

        ``path`` stores generated keys. Explicit key files and a WKD
        controller may provide keys from other sources.
        """
    def keygen(self, email=None, name=None, force: bool = False):
        """Generates a set of keys based on email configured."""
    def _pub_key_candidates(self, *emails):
        """Return public-key filenames in search order."""
    def _prv_key_candidates(self):
        """Returns the ordered list of candidate private-key filenames to
        search, highest priority first.

        Shared by private_keyfile() and the diagnostic warning in private_key()
        so both always reflect exactly the same search order.
        """
    def public_keyfile(self, *emails):
        """Return the first usable public-key path for these addresses."""
    def private_keyfile(self):
        """Return the selected private-key path.

        An inaccessible explicit key returns ``False``. A missing discovered
        key returns ``None``.
        """
    def private_key(self):
        """Load an explicit or stored PGP private key.

        Returns ``None`` for missing, unusable, or passphrase-protected keys.
        """
    def sign(self, message):
        """Create a detached PGP signature.

        Returns the armored signature and MIME hash label, or ``None`` when
        signing is unavailable.
        """
    def _fetch_wkd_key(self, *emails):
        """Attempt a Web Key Directory lookup for each email in turn.

        Returns a pgpy.PGPKey on the first successful fetch, or None if
        WKD is not configured, no emails are provided, or all lookups
        fail.
        """
    def public_key(self, *emails, autogen=None):
        """Load the public key used to encrypt a message."""
    max_autocrypt_header_size: Incomplete
    autocrypt_fold_width: int
    @staticmethod
    def _has_encryption_subkey(key):
        """Check the exported key's UID and encryption-subkey shape.

        It requires one self-signed UID, no user attributes, and one usable
        encryption subkey. Pass a key parsed from the bytes being advertised.
        """
    def autocrypt_header(self):
        """Build an Autocrypt header advertising our public key.

        Returns ``None`` when the sender address or a usable sender private
        key is missing, or when the result exceeds Autocrypt's size limit.
        """
    def encrypt(self, message, *emails, autogen=None):
        """Encrypt with the selected public key.

        ``autogen=False`` limits lookup to existing keys.
        """
    def prune(self) -> None:
        """Prunes old entries from the public_key index."""
    @property
    def pub_keyfile(self):
        """Returns the Public Keyfile Path if set otherwise it returns None
        This property returns False if a keyfile was provided, but was
        invalid."""
    @property
    def prv_keyfile(self):
        """Returns the Private Keyfile Path if set, otherwise returns None.
        Returns False when an explicit keyfile was provided but could not
        be accessed."""
