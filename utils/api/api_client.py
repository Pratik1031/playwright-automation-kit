"""
APIClient — reusable HTTP client for API testing.

Wraps `requests` with:
  - Automatic auth header injection
  - Consistent logging
  - Response validation helpers
  - Retry support
"""
import logging
import time
from typing import Any, Optional
import requests
from requests import Response
from config.settings import settings

logger = logging.getLogger(__name__)


class APIClient:
    """
    Generic REST API client used across all API tests.

    Usage:
        client = APIClient(base_url="https://api.example.com")
        response = client.get("/users/1")
        client.assert_status(response, 200)
        data = client.get_json(response)
    """

    def __init__(self, base_url: str = None, headers: dict = None):
        self.base_url = (base_url or settings.api_base_url).rstrip("/")
        self.session = requests.Session()
        self.session.verify = settings.api_verify_ssl
        self.session.headers.update({
            "Content-Type": "application/json",
            "Accept": "application/json",
            **(headers or {}),
        })

    # ── Auth ──────────────────────────────────────────────────────────────────

    def set_bearer_token(self, token: str) -> None:
        self.session.headers.update({"Authorization": f"Bearer {token}"})

    def set_api_key(self, key: str, header_name: str = "X-API-Key") -> None:
        self.session.headers.update({header_name: key})

    # ── HTTP Methods ─────────────────────────────────────────────────────────

    def get(self, endpoint: str, params: dict = None, **kwargs) -> Response:
        url = self._url(endpoint)
        logger.info(f"GET {url} params={params}")
        return self._request("GET", url, params=params, **kwargs)

    def post(self, endpoint: str, json: Any = None, data: Any = None, **kwargs) -> Response:
        url = self._url(endpoint)
        logger.info(f"POST {url} body={json or data}")
        return self._request("POST", url, json=json, data=data, **kwargs)

    def put(self, endpoint: str, json: Any = None, **kwargs) -> Response:
        url = self._url(endpoint)
        logger.info(f"PUT {url}")
        return self._request("PUT", url, json=json, **kwargs)

    def patch(self, endpoint: str, json: Any = None, **kwargs) -> Response:
        url = self._url(endpoint)
        logger.info(f"PATCH {url}")
        return self._request("PATCH", url, json=json, **kwargs)

    def delete(self, endpoint: str, **kwargs) -> Response:
        url = self._url(endpoint)
        logger.info(f"DELETE {url}")
        return self._request("DELETE", url, **kwargs)

    # ── Core request with retry ───────────────────────────────────────────────

    def _request(self, method: str, url: str, retries: int = None, **kwargs) -> Response:
        retries = retries if retries is not None else settings.retry_count
        delay = settings.retry_delay / 1000  # ms → seconds
        last_exc = None

        for attempt in range(retries + 1):
            try:
                response = self.session.request(
                    method, url,
                    timeout=settings.api_timeout,
                    **kwargs
                )
                logger.info(f"Response: {response.status_code} ({response.elapsed.total_seconds():.2f}s)")
                return response
            except requests.exceptions.RequestException as e:
                last_exc = e
                if attempt < retries:
                    logger.warning(f"Request failed (attempt {attempt + 1}/{retries + 1}): {e}. Retrying...")
                    time.sleep(delay)

        raise last_exc

    # ── Response helpers ─────────────────────────────────────────────────────

    def get_json(self, response: Response) -> Any:
        try:
            return response.json()
        except Exception:
            raise ValueError(f"Response is not JSON. Status: {response.status_code}, Body: {response.text[:200]}")

    def assert_status(self, response: Response, expected: int) -> None:
        assert response.status_code == expected, (
            f"Expected status {expected}, got {response.status_code}. "
            f"Body: {response.text[:300]}"
        )

    def assert_status_ok(self, response: Response) -> None:
        assert response.status_code in (200, 201, 202, 204), (
            f"Expected 2xx, got {response.status_code}. Body: {response.text[:300]}"
        )

    def assert_json_key(self, response: Response, key: str, expected_value: Any = None) -> None:
        data = self.get_json(response)
        assert key in data, f"Key '{key}' not found in response: {data}"
        if expected_value is not None:
            assert data[key] == expected_value, (
                f"Expected '{key}'={expected_value}, got {data[key]}"
            )

    def assert_response_time(self, response: Response, max_seconds: float) -> None:
        elapsed = response.elapsed.total_seconds()
        assert elapsed <= max_seconds, (
            f"Response time {elapsed:.2f}s exceeded limit of {max_seconds}s"
        )

    # ── Private ───────────────────────────────────────────────────────────────

    def _url(self, endpoint: str) -> str:
        return f"{self.base_url}/{endpoint.lstrip('/')}"
