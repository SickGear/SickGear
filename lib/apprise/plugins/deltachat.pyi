from ..common import NotifyFormat as NotifyFormat, NotifyType as NotifyType
from .email.base import NotifyEmail as NotifyEmail, PGPMode as PGPMode
from _typeshed import Incomplete

DELTACHAT_SUBJECT_EXCERPT_LEN: int

class NotifyDeltaChat(NotifyEmail):
    """Send Delta Chat messages through Email's SMTP and PGP support."""
    service_name: str
    service_url: str
    protocol: str
    secure_protocol: str
    setup_url: str
    notify_format: Incomplete
    title_maxlen: int
    @staticmethod
    def parse_url(url):
        """Parse an Email URL while always selecting plain text."""
    def send(self, body, title: str = '', notify_type=..., attach=None, body_format=None, **kwargs):
        """Perform Delta Chat Notification."""
    def _protocol_headers(self, body):
        """Return Delta Chat's protocol headers."""
    def _chat_subject(self, body):
        """Build a ``Chat:`` subject without exposing protected content."""
