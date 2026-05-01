"""
WaitHelper — smart waits that eliminate test flakiness.

Replaces brittle time.sleep() calls with condition-based waits.
These patterns were key to reducing flaky failures by 35% in AGNES.
"""
import time
import logging
from typing import Callable, Any, Optional
from playwright.sync_api import Page

logger = logging.getLogger(__name__)


class WaitHelper:
    """
    Condition-based wait utilities for Playwright tests.

    Always prefer these over time.sleep() — they fail fast when
    the condition is met and give clear error messages on timeout.
    """

    @staticmethod
    def wait_until(
        condition: Callable[[], bool],
        timeout: int = 10,
        poll_interval: float = 0.3,
        error_message: str = "Condition not met within timeout",
    ) -> None:
        """
        Polls a condition function until it returns True or timeout is reached.

        Args:
            condition: Callable that returns True when ready
            timeout: max seconds to wait
            poll_interval: seconds between polls
            error_message: raised in TimeoutError if condition never met
        """
        deadline = time.time() + timeout
        while time.time() < deadline:
            try:
                if condition():
                    return
            except Exception as e:
                logger.debug(f"Condition check raised: {e}")
            time.sleep(poll_interval)
        raise TimeoutError(f"{error_message} (timeout: {timeout}s)")

    @staticmethod
    def wait_for_element_count(
        page: Page,
        selector: str,
        expected_count: int,
        timeout: int = 10,
    ) -> None:
        """Wait until a selector matches exactly N elements."""
        WaitHelper.wait_until(
            condition=lambda: page.locator(selector).count() == expected_count,
            timeout=timeout,
            error_message=f"Expected {expected_count} elements for '{selector}', "
                          f"got {page.locator(selector).count()}"
        )

    @staticmethod
    def wait_for_element_count_gte(
        page: Page,
        selector: str,
        min_count: int,
        timeout: int = 10,
    ) -> None:
        """Wait until a selector matches at least N elements."""
        WaitHelper.wait_until(
            condition=lambda: page.locator(selector).count() >= min_count,
            timeout=timeout,
            error_message=f"Expected >= {min_count} elements for '{selector}'"
        )

    @staticmethod
    def wait_for_text_change(
        page: Page,
        selector: str,
        original_text: str,
        timeout: int = 10,
    ) -> str:
        """Wait until an element's text changes from original_text. Returns new text."""
        def changed():
            current = page.locator(selector).inner_text()
            return current != original_text

        WaitHelper.wait_until(
            condition=changed,
            timeout=timeout,
            error_message=f"Text of '{selector}' did not change from '{original_text}'"
        )
        return page.locator(selector).inner_text()

    @staticmethod
    def wait_for_value(
        fn: Callable[[], Any],
        expected: Any,
        timeout: int = 10,
        poll_interval: float = 0.5,
    ) -> None:
        """Wait until fn() returns the expected value."""
        WaitHelper.wait_until(
            condition=lambda: fn() == expected,
            timeout=timeout,
            poll_interval=poll_interval,
            error_message=f"Expected value '{expected}' not returned by {fn.__name__}"
        )

    @staticmethod
    def wait_for_api_response(
        page: Page,
        url_pattern: str,
        action: Callable,
        timeout: int = 10,
    ):
        """
        Waits for a specific API response while performing an action.
        Useful for intercepting background API calls triggered by UI actions.

        Returns the response object.
        """
        with page.expect_response(
            lambda r: url_pattern in r.url and r.status == 200,
            timeout=timeout * 1000
        ) as response_info:
            action()
        return response_info.value

    @staticmethod
    def safe_sleep(seconds: float, reason: str = "") -> None:
        """
        Use ONLY as a last resort when no condition-based wait is possible.
        Always provide a reason so it's easy to find and remove later.
        """
        if reason:
            logger.warning(f"safe_sleep({seconds}s): {reason} — consider replacing with a condition-based wait")
        time.sleep(seconds)
