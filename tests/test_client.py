import httpx
import pytest

from zap_rest import ZAPClient, ZAPAPIError, ZAPConnectionError


def test_version_request(httpx_mock):
    httpx_mock.add_response(
        json={"version": "2.17.0"},
        url="http://127.0.0.1:8080/JSON/core/view/version/?apikey=secret",
    )

    with ZAPClient(api_key="secret") as zap:
        result = zap.core.view.version()

    assert result == {"version": "2.17.0"}


def test_spider_scan_includes_api_key(httpx_mock):
    httpx_mock.add_response(
        json={"scan": "0"},
        url="http://127.0.0.1:8080/JSON/spider/action/scan/?apikey=test-key&url=https%3A%2F%2Fexample.com",
    )

    with ZAPClient(api_key="test-key") as zap:
        result = zap.spider.action.scan(url="https://example.com")

    assert result == {"scan": "0"}


def test_dynamic_component_access(httpx_mock):
    httpx_mock.add_response(
        json={"sites": ["https://example.com"]},
        url="http://127.0.0.1:8080/JSON/core/view/sites/",
    )

    with ZAPClient() as zap:
        result = zap.core.view.sites()

    assert result == {"sites": ["https://example.com"]}


def test_api_error_response(httpx_mock):
    httpx_mock.add_response(
        json={"code": "error", "message": "Bad API key", "detail": "Invalid key"},
        url="http://127.0.0.1:8080/JSON/spider/action/scan/?apikey=bad&url=https%3A%2F%2Fexample.com",
    )

    with ZAPClient(api_key="bad") as zap:
        with pytest.raises(ZAPAPIError) as exc_info:
            zap.spider.action.scan(url="https://example.com")

    assert exc_info.value.code == "error"
    assert "Bad API key" in str(exc_info.value)


def test_connection_error(httpx_mock):
    httpx_mock.add_exception(httpx.ConnectError("Connection refused"))

    with ZAPClient() as zap:
        with pytest.raises(ZAPConnectionError):
            zap.core.view.version()


def test_component_call_helper(httpx_mock):
    httpx_mock.add_response(
        json={"contextId": "1"},
        url="http://127.0.0.1:8080/JSON/context/action/newContext/?apikey=k&contextName=test",
    )

    with ZAPClient(api_key="k") as zap:
        result = zap.context.call("action", "newContext", contextName="test")

    assert result == {"contextId": "1"}


def test_invalid_operation_raises(httpx_mock):
    with ZAPClient() as zap:
        with pytest.raises(ZAPAPIError, match="Invalid operation"):
            zap.spider.call("invalid", "scan")
