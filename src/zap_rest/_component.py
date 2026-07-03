"""Dynamic proxy for ZAP API components."""

from __future__ import annotations

from typing import Any

from zap_rest.exceptions import ZAPAPIError


class _OperationProxy:
    """Proxy for a ZAP API operation type (view, action, or other)."""

    __slots__ = ("_client", "_component", "_operation")

    def __init__(self, client: Any, component: str, operation: str) -> None:
        self._client = client
        self._component = component
        self._operation = operation

    def __getattr__(self, name: str) -> Any:
        if name.startswith("_"):
            raise AttributeError(name)

        def caller(**params: Any) -> Any:
            return self._client._request(self._component, self._operation, name, params)

        caller.__name__ = name
        caller.__doc__ = (
            f"Call ZAP {self._component}/{self._operation}/{name}. "
            "See https://www.zaproxy.org/docs/api/ for parameters."
        )
        return caller

    def __call__(self, name: str, **params: Any) -> Any:
        return self._client._request(self._component, self._operation, name, params)


class ComponentProxy:
    """Proxy for a ZAP API component (e.g. spider, ascan, alert)."""

    __slots__ = ("_client", "_name")

    def __init__(self, client: Any, name: str) -> None:
        self._client = client
        self._name = name

    @property
    def view(self) -> _OperationProxy:
        return _OperationProxy(self._client, self._name, "view")

    @property
    def action(self) -> _OperationProxy:
        return _OperationProxy(self._client, self._name, "action")

    @property
    def other(self) -> _OperationProxy:
        return _OperationProxy(self._client, self._name, "other")

    def call(self, operation: str, name: str, **params: Any) -> Any:
        if operation not in {"view", "action", "other"}:
            raise ZAPAPIError(f"Invalid operation '{operation}'. Must be view, action, or other.")
        return self._client._request(self._name, operation, name, params)
