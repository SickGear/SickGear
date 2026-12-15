import requests
from ..common import ContentLocation as ContentLocation
from ..utils.http import ConnectionTracker as ConnectionTracker, WatchdogUnavailableError as WatchdogUnavailableError, track_connections as track_connections, tracked_session as tracked_session
from ..utils.parse import URL_ENCODED_PATH_SAFE_CHARS as URL_ENCODED_PATH_SAFE_CHARS
from .base import AttachBase as AttachBase
from _typeshed import Incomplete
from typing import Any

class AttachHTTP(AttachBase):
    """A wrapper for HTTP based attachment sources."""
    service_name: Incomplete
    protocol: str
    secure_protocol: str
    chunk_size: int
    location: Incomplete
    schema: Incomplete
    fullpath: Incomplete
    headers: Incomplete
    http_session: Incomplete
    download_dir: Incomplete
    _temp_file: Incomplete
    download_error: Incomplete
    _lock: Incomplete
    qsd: Incomplete
    def __init__(self, headers: dict[str, str] | None = None, http_session: requests.Session | None = None, download_dir: str | None = None, **kwargs: Any) -> None:
        """Initialize an HTTP attachment.

        ``headers`` adds request headers. ``download_dir`` selects the
        temporary-file directory and defaults to the system location.
        """
    detected_mimetype: Incomplete
    detected_name: Incomplete
    download_path: Incomplete
    def download(self, **kwargs: Any) -> bool:
        """Perform retrieval of the configuration based on the specified
        request."""
    def invalidate(self) -> None:
        """Close our temporary file."""
    def __del__(self) -> None:
        """Tidy memory if open."""
    def url(self, privacy: bool = False, *args, **kwargs):
        """Returns the URL built dynamically based on specified arguments."""
    @staticmethod
    def parse_url(url):
        """Parses the URL and returns enough arguments that can allow us to re-
        instantiate this object."""
