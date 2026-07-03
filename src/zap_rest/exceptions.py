"""Exception types raised by the ZAP REST SDK."""


class ZAPError(Exception):
    """Base exception for all ZAP SDK errors."""


class ZAPConnectionError(ZAPError):
    """Raised when the SDK cannot reach the ZAP instance."""


class ZAPAPIError(ZAPError):
    """Raised when ZAP returns an API error response."""

    def __init__(
        self,
        message: str,
        *,
        code: str | None = None,
        detail: str | None = None,
        status_code: int | None = None,
    ) -> None:
        super().__init__(message)
        self.code = code
        self.detail = detail
        self.status_code = status_code
