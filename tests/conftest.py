"""
conftest.py — Pytest fixtures shared across all tests.

Fixture hierarchy:
  browser_context_args  → sets up browser options (video, trace, etc.)
  page                  → creates a new page per test
  authenticated_page    → page with SSO token pre-injected
  login_page            → LoginPage object
  dashboard_page        → DashboardPage object
"""
import os
import pytest
import logging
from pathlib import Path
from playwright.sync_api import Browser, BrowserContext, Page, sync_playwright

from config.settings import settings
from tests.pages.login_page import LoginPage
from tests.pages.dashboard_page import DashboardPage
from utils.api.sso_helper import SSOHelper
from utils.api.api_client import APIClient

logger = logging.getLogger(__name__)

# ── Ensure output directories exist ──────────────────────────────────────────
Path("reports").mkdir(exist_ok=True)
Path("reports/downloads").mkdir(exist_ok=True)
Path("reports/traces").mkdir(exist_ok=True)
Path("reports/videos").mkdir(exist_ok=True)


# ── Browser context configuration ────────────────────────────────────────────

@pytest.fixture(scope="session")
def browser_context_args(browser_context_args):
    """Override default browser context args with our config."""
    return {
        **browser_context_args,
        "record_video_dir": "reports/videos",
        "accept_downloads": True,
        "viewport": {"width": 1920, "height": 1080},
        "ignore_https_errors": True,
    }


@pytest.fixture(scope="session")
def browser_type_launch_args(browser_type_launch_args):
    """Browser launch arguments."""
    return {
        **browser_type_launch_args,
        "headless": settings.headless,
        "slow_mo": settings.slow_mo,
        "args": ["--no-sandbox", "--disable-dev-shm-usage"],
    }


# ── Core page fixture ─────────────────────────────────────────────────────────

@pytest.fixture(scope="function")
def page(browser: Browser):
    """
    Creates a fresh browser context and page per test.
    Captures trace and video on failure.
    """
    context = browser.new_context(
        record_video_dir="reports/videos",
        accept_downloads=True,
        viewport={"width": 1920, "height": 1080},
        ignore_https_errors=True,
    )
    context.tracing.start(screenshots=True, snapshots=True, sources=True)

    page = context.new_page()
    page.set_default_timeout(settings.timeout)

    yield page

    # ── Teardown ──────────────────────────────────────────────────────────────
    test_name = os.environ.get("PYTEST_CURRENT_TEST", "test").split("::")[-1].split(" ")[0]

    if settings.trace in ("on", "retain-on-failure"):
        trace_path = f"reports/traces/{test_name}.zip"
        context.tracing.stop(path=trace_path)
        logger.info(f"Trace saved: {trace_path}")
    else:
        context.tracing.stop()

    context.close()


# ── Authenticated page fixture ────────────────────────────────────────────────

@pytest.fixture(scope="function")
def authenticated_page(page: Page):
    """
    Returns a page that is already authenticated via SSO token injection.
    Skips the live SSO redirect — this is what cut our suite from 40+ min to <15 min.
    """
    sso = SSOHelper()
    token = sso.get_token()
    login = LoginPage(page)
    login.login_via_sso_token(token)
    return page


# ── Page Object fixtures ──────────────────────────────────────────────────────

@pytest.fixture
def login_page(page: Page) -> LoginPage:
    return LoginPage(page)


@pytest.fixture
def dashboard_page(authenticated_page: Page) -> DashboardPage:
    return DashboardPage(authenticated_page)


# ── API client fixture ────────────────────────────────────────────────────────

@pytest.fixture(scope="session")
def api_client() -> APIClient:
    return APIClient(base_url=settings.api_base_url)


# ── Pytest hooks ──────────────────────────────────────────────────────────────

def pytest_configure(config):
    """Set up logging format."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%H:%M:%S",
    )


def pytest_runtest_logreport(report):
    """Log test result after each test."""
    if report.when == "call":
        status = "PASSED" if report.passed else "FAILED" if report.failed else "SKIPPED"
        logger.info(f"[{status}] {report.nodeid}")
