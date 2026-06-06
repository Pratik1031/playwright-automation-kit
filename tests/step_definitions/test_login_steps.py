"""
Step definitions for login.feature
"""
import pytest
from pytest_bdd import given, when, then, parsers, scenarios

from tests.pages.login_page import LoginPage
from tests.pages.dashboard_page import DashboardPage
from utils.api.sso_helper import SSOHelper
from config.settings import settings

scenarios("../features/login.feature")


# ── Given ─────────────────────────────────────────────────────────────────────

@given("the user is on the login page")
def user_on_login_page(login_page: LoginPage):
    login_page.open()
    login_page.assert_on_login_page()


# ── When ──────────────────────────────────────────────────────────────────────

@when("the user enters valid username and password")
def enter_valid_credentials(login_page: LoginPage):
    login_page.enter_username(settings.username)
    login_page.enter_password(settings.password)


@when("the user authenticates via SSO token")
def authenticate_via_sso(login_page: LoginPage):
    sso = SSOHelper()
    token = sso.get_token()
    login_page.login_via_sso_token(token)


@when("clicks the login button")
def click_login(login_page: LoginPage):
    login_page.click_login()


@when("the user clicks the login button without entering credentials")
def click_login_empty(login_page: LoginPage):
    login_page.click_login()


@when("the user enters valid username and invalid password")
def enter_invalid_password(login_page: LoginPage):
    login_page.enter_username(settings.username)
    login_page.enter_password("WrongPassword999!")


@when(parsers.parse('the user enters "{username}" and "{password}"'))
def enter_custom_credentials(login_page: LoginPage, username: str, password: str):
    login_page.enter_username(username)
    login_page.enter_password(password)


# ── Then ──────────────────────────────────────────────────────────────────────

@then("the user should be redirected to the dashboard")
def assert_on_dashboard(login_page: LoginPage):
    login_page.wait_for_url("**/dashboard")
    login_page.assert_url_contains("/dashboard")


@then("the welcome message should be displayed")
def assert_welcome_message(login_page: LoginPage):
    dashboard = DashboardPage(login_page.page)
    dashboard.assert_dashboard_loaded()


@then("the session should be active")
def assert_session_active(login_page: LoginPage):
    dashboard = DashboardPage(login_page.page)
    dashboard.assert_dashboard_loaded()


@then("an error message should be displayed")
def assert_error_visible(login_page: LoginPage):
    login_page.assert_login_error_visible()


@then("the user should remain on the login page")
def assert_still_on_login(login_page: LoginPage):
    login_page.assert_on_login_page()
