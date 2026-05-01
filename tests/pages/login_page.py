"""
LoginPage — handles standard login and SSO-based login flows.

SSO Note:
  In test environments, SSO providers (e.g. Azure AD, Okta) are often
  unavailable or require real credentials. To avoid slow redirects and
  flaky flows, we support token-based SSO bypass via API mock.
  See utils/api/sso_helper.py for the mock token approach.
"""
import logging
from playwright.sync_api import Page
from tests.pages.base_page import BasePage
from config.settings import settings

logger = logging.getLogger(__name__)


class LoginPage(BasePage):

    # ── Selectors ─────────────────────────────────────────────────────────────
    USERNAME_INPUT = "[data-testid='username'], input[name='username'], #username"
    PASSWORD_INPUT = "[data-testid='password'], input[name='password'], #password"
    LOGIN_BUTTON   = "[data-testid='login-btn'], button[type='submit'], #login-btn"
    ERROR_MESSAGE  = "[data-testid='error-msg'], .error-message, .alert-danger"
    SSO_BUTTON     = "[data-testid='sso-login'], .sso-login-btn, #sso-btn"
    LOADING_SPINNER = ".spinner, [data-testid='loader']"

    def __init__(self, page: Page):
        super().__init__(page)
        self.url = f"{settings.base_url}/login"

    # ── Actions ───────────────────────────────────────────────────────────────

    def open(self) -> "LoginPage":
        self.navigate(self.url)
        return self

    def enter_username(self, username: str) -> "LoginPage":
        self.fill(self.USERNAME_INPUT, username)
        return self

    def enter_password(self, password: str) -> "LoginPage":
        self.fill(self.PASSWORD_INPUT, password)
        return self

    def click_login(self) -> None:
        self.click(self.LOGIN_BUTTON)
        # Wait for spinner to disappear before proceeding
        try:
            self.wait_for_hidden(self.LOADING_SPINNER, timeout=5000)
        except Exception:
            pass  # spinner may not exist on all pages

    def login(self, username: str = None, password: str = None) -> None:
        """Standard credential-based login."""
        user = username or settings.username
        pwd  = password or settings.password
        logger.info(f"Logging in as: {user}")
        self.open()
        self.enter_username(user)
        self.enter_password(pwd)
        self.click_login()

    def login_via_sso_token(self, token: str) -> None:
        """
        SSO bypass: inject a pre-obtained bearer token into localStorage/cookie
        and navigate directly, skipping the live SSO redirect entirely.

        This is the key technique that reduced our E2E suite from 40+ min → <15 min.
        The token is obtained via utils/api/sso_helper.get_sso_token().
        """
        logger.info("Performing SSO login via token injection (bypassing live SSO redirect)")
        self.navigate(settings.base_url)
        self.execute_script(f"localStorage.setItem('auth_token', '{token}')")
        self.execute_script(f"sessionStorage.setItem('auth_token', '{token}')")
        # Navigate to the app — the app reads the token and skips SSO
        self.navigate(f"{settings.base_url}/dashboard")
        self.wait_for_url("**/dashboard")
        logger.info("SSO token injection complete — dashboard loaded")

    def click_sso_login(self) -> None:
        """Click SSO button (use only when testing the SSO button UI itself)."""
        self.click(self.SSO_BUTTON)

    # ── Assertions ────────────────────────────────────────────────────────────

    def assert_login_error_visible(self) -> None:
        self.assert_visible(self.ERROR_MESSAGE)

    def assert_error_message(self, expected: str) -> None:
        self.assert_contains_text(self.ERROR_MESSAGE, expected)

    def assert_on_login_page(self) -> None:
        self.assert_url_contains("/login")
        self.assert_visible(self.USERNAME_INPUT)

    def get_error_message(self) -> str:
        return self.get_text(self.ERROR_MESSAGE)
