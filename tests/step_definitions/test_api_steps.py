"""
Step definitions for api_validation.feature
"""
import pytest
from pytest_bdd import given, when, then, parsers, scenarios
from requests import Response

from utils.api.api_client import APIClient
from utils.helpers.data_generator import DataGenerator
from config.settings import settings

scenarios("../features/api_validation.feature")

gen = DataGenerator()


# ── State shared between steps via pytest fixtures ────────────────────────────

@pytest.fixture
def api_state():
    return {}


# ── Given ─────────────────────────────────────────────────────────────────────

@given("the API is available", target_fixture="api_client")
def api_is_available():
    client = APIClient(base_url=settings.api_base_url)
    client.set_api_key(settings.api_key)
    return client


# ── When ──────────────────────────────────────────────────────────────────────

@when(parsers.parse('I send a GET request to "{endpoint}"'), target_fixture="response")
def send_get(api_client: APIClient, endpoint: str) -> Response:
    return api_client.get(endpoint)


@when(parsers.parse('I send a POST request to "{endpoint}" with valid user data'), target_fixture="response")
def send_post_user(api_client: APIClient, endpoint: str) -> Response:
    user_data = gen.user()
    return api_client.post(endpoint, json=user_data)


@when(parsers.parse('I send an unauthenticated GET request to "{endpoint}"'), target_fixture="response")
def send_unauth_get(endpoint: str) -> Response:
    # Fresh client with no auth headers
    unauth_client = APIClient(base_url=settings.api_base_url)
    return unauth_client.get(endpoint)


# ── Then ──────────────────────────────────────────────────────────────────────

@then(parsers.parse("the response status should be {status_code:d}"))
def assert_status(api_client: APIClient, response: Response, status_code: int):
    api_client.assert_status(response, status_code)


@then(parsers.parse('the response should contain key "{key}"'))
def assert_key_present(api_client: APIClient, response: Response, key: str):
    api_client.assert_json_key(response, key)


@then(parsers.parse("the response time should be under {seconds:f} seconds"))
def assert_response_time(api_client: APIClient, response: Response, seconds: float):
    api_client.assert_response_time(response, seconds)
