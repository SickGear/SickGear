from ..attachment.base import AttachBase as AttachBase
from ..common import NotifyType as NotifyType
from ..exception import AppriseImproperlyConfigured as AppriseImproperlyConfigured
from ..url import PrivacyMode as PrivacyMode
from ..utils.parse import is_phone_no as is_phone_no, parse_phone_no as parse_phone_no, validate_regex as validate_regex
from .base import NotifyBase as NotifyBase
from _typeshed import Incomplete
from datetime import datetime
from typing import Any

IS_REGION: Incomplete
AWS_HTTP_ERROR_MAP: Incomplete

class NotifyAWSWhatsApp(NotifyBase):
    """A wrapper for AWS End User Messaging Social (WhatsApp)"""
    service_name: str
    service_url: str
    secure_protocol: str
    setup_url: str
    attachment_support: bool
    request_rate_per_sec: float
    meta_api_version: str
    body_maxlen: int
    title_maxlen: int
    templates: Incomplete
    template_tokens: Incomplete
    template_args: Incomplete
    component_key_re: Incomplete
    template_kwargs: Incomplete
    aws_session_token: Incomplete
    aws_access_key_id: Incomplete
    aws_secret_access_key: Incomplete
    aws_region_name: Incomplete
    from_phone_id: Incomplete
    template: Incomplete
    language: Incomplete
    bucket: Incomplete
    template_mapping: Incomplete
    components: Incomplete
    named_components: Incomplete
    notify_host: Incomplete
    s3_host: Incomplete
    aws_auth_version: str
    aws_auth_algorithm: str
    aws_auth_request: str
    targets: Incomplete
    def __init__(self, access_key_id: str, secret_access_key: str, region_name: str, from_phone_id: str, targets: Any | None = None, session_token: str | None = None, template: str | None = None, language: str | None = None, template_mapping: dict[str, str] | None = None, bucket: str | None = None, **kwargs: Any) -> None:
        """Initialize Notify AWS WhatsApp Object."""
    def send(self, body: str, title: str = '', notify_type: NotifyType = ..., attach: Any | None = None, **kwargs: Any) -> bool:
        """Perform AWS WhatsApp Notification."""
    def _upload(self, attachment: AttachBase) -> str | None:
        """Stage an attachment in S3, have WhatsApp import it, then remove
        it from S3 again.

        Returns the WhatsApp media ID, or None if the upload failed.
        """
    def _s3(self, key: str, attachment: AttachBase | None = None) -> bool:
        """Upload an attachment to our S3 bucket, or delete the object when
        no attachment is provided."""
    def _post(self, uri: str, payload: dict[str, Any], to: str) -> tuple[bool, dict[str, Any]]:
        """Wrapper to request.post() to manage it's response better and make
        the send() function cleaner and easier to maintain.

        This function returns a (status, response) tuple.
        """
    def aws_prepare_request(self, method: str, host: str, uri: str, service: str, payload_hash: str, headers: dict[str, str]) -> dict[str, str]:
        """Takes the headers we intend to send and returns them signed using
        AWS Signature Version 4.

        The payload_hash is the sha256 hex digest of the payload being sent.
        """
    def aws_auth_signature(self, to_sign: str, reference: datetime, service: str) -> str:
        """Generates a AWS v4 signature based on provided payload which should
        be in the form of a string."""
    @property
    def url_identifier(self) -> tuple[str, ...]:
        """Returns all of the identifiers that make this URL unique from
        another simliar one.

        Targets or end points should never be identified here.
        """
    def url(self, privacy: bool = False, *args: Any, **kwargs: Any) -> str:
        """Returns the URL built dynamically based on specified arguments."""
    def __len__(self) -> int:
        """Returns the number of targets associated with this notification."""
    @staticmethod
    def parse_url(url: str) -> dict[str, Any] | None:
        """Parses the URL and returns enough arguments that can allow us to re-
        instantiate this object."""
