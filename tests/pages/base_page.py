"""
BasePage — all common Playwright actions in one place.
Every page object inherits from this.
"""
import logging
from typing import Optional
from playwright.sync_api import Page, Locator, expect

logger = logging.getLogger(__name__)


class BasePage:
    """
    Wraps Playwright's Page with consistent logging, waits, and error handling.
    All page objects extend this class.
    """

    def __init__(self, page: Page):
        self.page = page

    # ── Navigation ────────────────────────────────────────────────────────────

    def navigate(self, url: str) -> None:
        logger.info(f"Navigating to: {url}")
        self.page.goto(url, wait_until="domcontentloaded")

    def get_current_url(self) -> str:
        return self.page.url

    def reload(self) -> None:
        self.page.reload(wait_until="domcontentloaded")

    # ── Element interactions ──────────────────────────────────────────────────

    def click(self, selector: str, timeout: int = 10000) -> None:
        logger.info(f"Clicking: {selector}")
        self.page.locator(selector).wait_for(state="visible", timeout=timeout)
        self.page.locator(selector).click()

    def fill(self, selector: str, value: str, timeout: int = 10000) -> None:
        logger.info(f"Filling '{selector}' with value")
        locator = self.page.locator(selector)
        locator.wait_for(state="visible", timeout=timeout)
        locator.clear()
        locator.fill(value)

    def select_option(self, selector: str, value: str) -> None:
        logger.info(f"Selecting option '{value}' in: {selector}")
        self.page.locator(selector).select_option(value)

    def check(self, selector: str) -> None:
        self.page.locator(selector).check()

    def uncheck(self, selector: str) -> None:
        self.page.locator(selector).uncheck()

    def hover(self, selector: str) -> None:
        self.page.locator(selector).hover()

    def press_key(self, selector: str, key: str) -> None:
        self.page.locator(selector).press(key)

    # ── Getters ───────────────────────────────────────────────────────────────

    def get_text(self, selector: str) -> str:
        return self.page.locator(selector).inner_text().strip()

    def get_attribute(self, selector: str, attr: str) -> Optional[str]:
        return self.page.locator(selector).get_attribute(attr)

    def get_input_value(self, selector: str) -> str:
        return self.page.locator(selector).input_value()

    def get_all_texts(self, selector: str) -> list[str]:
        return self.page.locator(selector).all_inner_texts()

    # ── Waits ─────────────────────────────────────────────────────────────────

    def wait_for_visible(self, selector: str, timeout: int = 10000) -> None:
        self.page.locator(selector).wait_for(state="visible", timeout=timeout)

    def wait_for_hidden(self, selector: str, timeout: int = 10000) -> None:
        self.page.locator(selector).wait_for(state="hidden", timeout=timeout)

    def wait_for_url(self, pattern: str, timeout: int = 10000) -> None:
        self.page.wait_for_url(pattern, timeout=timeout)

    def wait_for_network_idle(self, timeout: int = 10000) -> None:
        self.page.wait_for_load_state("networkidle", timeout=timeout)

    def wait_for_selector(self, selector: str, timeout: int = 10000) -> Locator:
        return self.page.wait_for_selector(selector, timeout=timeout)

    # ── Assertions ────────────────────────────────────────────────────────────

    def assert_visible(self, selector: str) -> None:
        expect(self.page.locator(selector)).to_be_visible()

    def assert_hidden(self, selector: str) -> None:
        expect(self.page.locator(selector)).to_be_hidden()

    def assert_text(self, selector: str, expected: str) -> None:
        expect(self.page.locator(selector)).to_have_text(expected)

    def assert_contains_text(self, selector: str, expected: str) -> None:
        expect(self.page.locator(selector)).to_contain_text(expected)

    def assert_url_contains(self, fragment: str) -> None:
        expect(self.page).to_have_url(f".*{fragment}.*")

    def assert_enabled(self, selector: str) -> None:
        expect(self.page.locator(selector)).to_be_enabled()

    def assert_disabled(self, selector: str) -> None:
        expect(self.page.locator(selector)).to_be_disabled()

    def assert_checked(self, selector: str) -> None:
        expect(self.page.locator(selector)).to_be_checked()

    # ── Screenshot ───────────────────────────────────────────────────────────

    def take_screenshot(self, name: str = "screenshot") -> bytes:
        return self.page.screenshot(path=f"reports/{name}.png", full_page=True)

    # ── Frames & popups ──────────────────────────────────────────────────────

    def switch_to_frame(self, frame_selector: str):
        return self.page.frame_locator(frame_selector)

    def handle_dialog(self, action: str = "accept") -> None:
        """Auto-handle browser dialogs (alert/confirm/prompt)."""
        if action == "accept":
            self.page.on("dialog", lambda d: d.accept())
        else:
            self.page.on("dialog", lambda d: d.dismiss())

    # ── JavaScript ────────────────────────────────────────────────────────────

    def execute_script(self, script: str, *args):
        return self.page.evaluate(script, *args)

    def scroll_to_element(self, selector: str) -> None:
        self.page.locator(selector).scroll_into_view_if_needed()

    # ── Visibility checks ─────────────────────────────────────────────────────

    def is_visible(self, selector: str) -> bool:
        return self.page.locator(selector).is_visible()

    def is_enabled(self, selector: str) -> bool:
        return self.page.locator(selector).is_enabled()

    def element_count(self, selector: str) -> int:
        return self.page.locator(selector).count()
