from .common import AMQPConfig as AMQPConfig, AMQPError as AMQPError, AMQPMessage as AMQPMessage
from _typeshed import Incomplete
from typing import Any

PROTON_SUPPORT_AVAILABLE: bool
ProtonException = AMQPError
PROTON_FAILURES: Incomplete

class AMQP10Adapter:
    """Publish messages over AMQP 1.0."""
    enabled = PROTON_SUPPORT_AVAILABLE
    package: str
    config: Incomplete
    connection: Any | None
    def __init__(self, config: AMQPConfig) -> None:
        """Prepare an adapter that is not connected yet."""
    def connect(self) -> None:
        """Connect and log into the broker, or raise ``AMQPError``."""
    def publish(self, target: str, message: AMQPMessage) -> None:
        """Publish ``message`` to the ``target`` address."""
    def close(self) -> None:
        """Close our connection within our read timeout; this never raises."""
