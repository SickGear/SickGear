import dataclasses
from ...exception import ApprisePluginException as ApprisePluginException
from .smtp import SMTPSecureMode as SMTPSecureMode, SMTP_DEFAULT_PORTS as SMTP_DEFAULT_PORTS
from _typeshed import Incomplete

class AppriseEmailException(ApprisePluginException):
    """Raised when an email cannot be prepared."""
    def __init__(self, message, error_code: int = 601) -> None: ...

class WebBaseLogin:
    """Identify the login format expected by an email provider."""
    EMAIL: str
    USERID: str
SecureMailMode = SMTPSecureMode
SECURE_MODES: Incomplete

@dataclasses.dataclass
class EmailMessage:
    """Prepared email payload and recipients."""
    recipient: str
    to_addrs: list[str]
    body: str
