from ...common import NotifyFormat as NotifyFormat, NotifyType as NotifyType
from ...exception import AppriseImproperlyConfigured as AppriseImproperlyConfigured
from ...url import PrivacyMode as PrivacyMode
from ...utils.parse import parse_bool as parse_bool, parse_list as parse_list
from ..base import NotifyBase as NotifyBase
from .common import AMQPConfig as AMQPConfig, AMQPError as AMQPError, AMQPMessage as AMQPMessage, AMQPVersion as AMQPVersion, AMQP_CONTENT_TYPES as AMQP_CONTENT_TYPES, AMQP_SHORTSTR_MAX as AMQP_SHORTSTR_MAX, AMQP_VERSIONS as AMQP_VERSIONS, AMQP_VERSION_MAP as AMQP_VERSION_MAP, AMQP_VERSION_OPTIONS as AMQP_VERSION_OPTIONS
from .v091 import AMQP091Adapter as AMQP091Adapter
from .v10 import AMQP10Adapter as AMQP10Adapter
from _typeshed import Incomplete
from typing import Any

AMQP_ADAPTERS: Incomplete
AMQP_VERSION_FORMAT: Incomplete
AMQP_VERSION_DIGITS: Incomplete

class NotifyAMQP(NotifyBase):
    """A wrapper for AMQP Notifications."""
    requirements: Incomplete
    service_name: str
    service_url: str
    protocol: str
    secure_protocol: str
    setup_url: str
    default_insecure_port: int
    default_secure_port: int
    title_maxlen: int
    body_maxlen: int
    request_rate_per_sec: int
    notify_format: Incomplete
    templates: Incomplete
    template_tokens: Incomplete
    template_args: Incomplete
    template_kwargs: Incomplete
    version: Incomplete
    adapter: Incomplete
    exchange: Incomplete
    vhost: Incomplete
    persistent: Incomplete
    mandatory: Incomplete
    priority: Incomplete
    ttl: Incomplete
    headers: Incomplete
    targets: Incomplete
    invalid_targets: Incomplete
    def __init__(self, targets: list[str] | None = None, version: str | None = None, exchange: str | None = None, vhost: str | None = None, persistent: bool | None = None, mandatory: bool | None = None, priority: int | None = None, ttl: int | None = None, headers: dict[str, str] | None = None, **kwargs: Any) -> None:
        """Initialize AMQP Object."""
    def _bounded_int(self, key: str, value: Any) -> int | None:
        """Return ``value`` as an int within the limits of ``key``."""
    def send(self, body: str, title: str = '', notify_type: NotifyType = ..., body_format: NotifyFormat | None = None, **kwargs: Any) -> bool:
        """Perform AMQP Notification."""
    @property
    def url_identifier(self) -> tuple[Any, ...]:
        """Return the fields that identify this broker connection.

        Targets are intentionally excluded.
        """
    def url(self, privacy: bool = False, *args: Any, **kwargs: Any) -> str:
        """Returns the URL built dynamically based on specified arguments."""
    def __len__(self) -> int:
        """Returns the number of targets associated with this notification."""
    @staticmethod
    def parse_url(url: str) -> dict[str, Any] | None:
        """Parse an AMQP URL into constructor arguments."""
    @staticmethod
    def runtime_deps() -> tuple[str, ...]:
        """Return the optional packages imported by this plugin."""
