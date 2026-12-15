from ...common import NotifyFormat as NotifyFormat
from ...exception import AppriseException as AppriseException
from _typeshed import Incomplete

class AMQPVersion:
    """The AMQP protocol versions a notification can be published with."""
    V091: str
    V10: str

AMQP_VERSIONS: Incomplete
AMQP_VERSION_MAP: Incomplete
AMQP_VERSION_OPTIONS: Incomplete
AMQP_CONTENT_TYPES: Incomplete
AMQP_SHORTSTR_MAX: int

class AMQPError(AppriseException):
    """Raised by an adapter when it cannot connect or publish."""

class AMQPConfig:
    """How to reach and log into the AMQP broker."""
    host: str
    port: int
    secure: bool
    verify_certificate: bool
    user: str | None
    password: str | None
    vhost: str | None
    connect_timeout: float
    read_timeout: float
    exchange: str
    mandatory: bool

class AMQPMessage:
    """One message, built once and published to every target."""
    body: bytes
    content_type: str
    app_id: str
    timestamp: int
    persistent: bool
    priority: int | None
    ttl: int | None
    headers: dict[str, str] | None
