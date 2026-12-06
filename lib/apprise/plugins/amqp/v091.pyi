from .common import AMQPConfig as AMQPConfig, AMQPError as AMQPError, AMQPMessage as AMQPMessage
from _typeshed import Incomplete
from typing import Any

PIKA_SUPPORT_AVAILABLE: bool
PikaError = AMQPError
PIKA_FAILURES: Incomplete

class AMQP091Adapter:
    """Publish messages over AMQP 0-9-1."""
    enabled = PIKA_SUPPORT_AVAILABLE
    package: str
    config: Incomplete
    connection: Any | None
    channel: Any | None
    def __init__(self, config: AMQPConfig) -> None:
        """Prepare an adapter that is not connected yet."""
    def connect(self) -> None:
        """Connect and log into the broker, or raise ``AMQPError``."""
    def publish(self, target: str, message: AMQPMessage) -> None:
        """Publish ``message`` using ``target`` as the routing key."""
    def close(self) -> None:
        """Close our connection; this never raises."""
