"""HTTP client for the ZAP REST API."""

from __future__ import annotations

from typing import Any, Literal
from urllib.parse import urljoin

import httpx

from zap_rest._component import ComponentProxy
from zap_rest.exceptions import ZAPAPIError, ZAPConnectionError

ResponseFormat = Literal["JSON", "XML", "HTML", "OTHER"]


class ZAPClient:
    """Client for the ZAP REST API.

    ZAP exposes endpoints at ``/{format}/{component}/{operation}/{name}/``.
    See https://www.zaproxy.org/docs/api/ for the full API catalogue.

    Example::

        from zap_rest import ZAPClient

        zap = ZAPClient(base_url="http://127.0.0.1:8080", api_key="change-me")
        version = zap.core.view.version()
        scan_id = zap.spider.action.scan(url="https://example.com")
    """

    def __init__(
        self,
        base_url: str = "http://127.0.0.1:8080",
        *,
        api_key: str | None = None,
        response_format: ResponseFormat = "JSON",
        timeout: float = 120.0,
        verify: bool = True,
        client: httpx.Client | None = None,
    ) -> None:
        self.base_url = base_url.rstrip("/") + "/"
        self.api_key = api_key
        self.response_format = response_format
        self.timeout = timeout
        self.verify = verify
        self._owns_client = client is None
        self._http = client or httpx.Client(timeout=timeout, verify=verify)
        self._component_cache: dict[str, ComponentProxy] = {}

    def close(self) -> None:
        if self._owns_client:
            self._http.close()

    def __enter__(self) -> ZAPClient:
        return self

    def __exit__(self, *args: object) -> None:
        self.close()

    def component(self, name: str) -> ComponentProxy:
        """Return a proxy for any ZAP API component."""
        if name not in self._component_cache:
            self._component_cache[name] = ComponentProxy(self, name)
        return self._component_cache[name]

    def __getattr__(self, name: str) -> ComponentProxy:
        if name.startswith("_"):
            raise AttributeError(name)
        return self.component(name)

    def _request(
        self,
        component: str,
        operation: str,
        name: str,
        params: dict[str, Any] | None = None,
    ) -> Any:
        path = f"{self.response_format}/{component}/{operation}/{name}/"
        url = urljoin(self.base_url, path)
        query = self._prepare_params(params or {})

        try:
            response = self._http.get(url, params=query)
        except httpx.RequestError as exc:
            raise ZAPConnectionError(
                f"Failed to connect to ZAP at {self.base_url!r}: {exc}"
            ) from exc

        return self._parse_response(response, component, operation, name)

    def _prepare_params(self, params: dict[str, Any]) -> dict[str, str]:
        query: dict[str, str] = {}
        if self.api_key:
            query["apikey"] = self.api_key
        for key, value in params.items():
            if value is None:
                continue
            query[key] = str(value)
        return query

    def _parse_response(
        self,
        response: httpx.Response,
        component: str,
        operation: str,
        name: str,
    ) -> Any:
        endpoint = f"{component}/{operation}/{name}"

        if response.status_code >= 400:
            raise ZAPAPIError(
                f"HTTP {response.status_code} from ZAP endpoint {endpoint}",
                status_code=response.status_code,
                detail=response.text,
            )

        if self.response_format == "JSON":
            payload = response.json()
            if isinstance(payload, dict) and payload.get("code") == "error":
                raise ZAPAPIError(
                    payload.get("message", "ZAP API error"),
                    code=payload.get("code"),
                    detail=payload.get("detail"),
                    status_code=response.status_code,
                )
            return payload

        return response.text

    @property
    def accessControl(self) -> ComponentProxy:
        return self.component("accessControl")

    @property
    def ajaxSpider(self) -> ComponentProxy:
        return self.component("ajaxSpider")

    @property
    def alert(self) -> ComponentProxy:
        return self.component("alert")

    @property
    def ascan(self) -> ComponentProxy:
        return self.component("ascan")

    @property
    def context(self) -> ComponentProxy:
        return self.component("context")

    @property
    def core(self) -> ComponentProxy:
        return self.component("core")

    @property
    def spider(self) -> ComponentProxy:
        return self.component("spider")

    @property
    def pscan(self) -> ComponentProxy:
        return self.component("pscan")

    @property
    def users(self) -> ComponentProxy:
        return self.component("users")
