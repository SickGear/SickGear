import types
from ...exception import AppriseImproperlyConfigured as AppriseImproperlyConfigured
from ...logger import logger as logger
from _typeshed import Incomplete

class SMTPSecureMode:
    """SMTP transport security mode."""
    INSECURE: str
    SSL: str
    STARTTLS: str

SMTP_SECURE_MODES: Incomplete
SMTP_DEFAULT_PORTS: Incomplete
SMTP_EXCEPTIONS: Incomplete

class AppriseSMTPController:
    """Manage one authenticated SMTP connection within a context manager.

    ``sendmail()`` returns false for delivery errors. Connection and login
    errors leave the context so the plugin can report the whole send as failed.

        with AppriseSMTPController(
            host=host, port=port, secure_mode=secure_mode,
            user=user, password=password,
        ) as smtp:
            for target in targets:
                message = build_message(target)
                if not smtp.sendmail(from_addr, [target], message):
                    has_error = True
    """
    host: Incomplete
    port: Incomplete
    secure_mode: Incomplete
    user: Incomplete
    password: Incomplete
    verify_certificate: Incomplete
    socket_connect_timeout: Incomplete
    _socket: Incomplete
    def __init__(self, host: str, port: int, secure_mode: str, user: str | None = None, password: str | None = None, verify_certificate: bool = True, socket_connect_timeout: int = 15) -> None: ...
    def __enter__(self) -> AppriseSMTPController:
        """Connects, secures, and authenticates the SMTP session."""
    def sendmail(self, from_addr: str, to_addrs: list, message: str) -> bool:
        """Send one prepared message and return whether it succeeded."""
    def __exit__(self, exc_type: type[BaseException] | None, exc_val: BaseException | None, exc_tb: types.TracebackType | None) -> None:
        """Gracefully terminates the connection with the server."""
