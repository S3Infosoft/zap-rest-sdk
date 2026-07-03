"""Community-maintained Python SDK for the ZAP REST API."""

from zap_rest.client import ZAPClient
from zap_rest.exceptions import ZAPAPIError, ZAPConnectionError

__version__ = "0.1.0"
__all__ = ["ZAPClient", "ZAPAPIError", "ZAPConnectionError", "__version__"]
