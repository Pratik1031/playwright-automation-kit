"""
DashboardPage — landing page after successful login.
"""
from playwright.sync_api import Page
from tests.pages.base_page import BasePage
from config.settings import settings


class DashboardPage(BasePage):

    # ── Selectors ─────────────────────────────────────────────────────────────
    WELCOME_HEADING   = "[data-testid='welcome-heading'], h1.welcome, .dashboard-title"
    USER_MENU         = "[data-testid='user-menu'], .user-avatar, #user-dropdown"
    LOGOUT_OPTION     = "[data-testid='logout'], .logout-btn, a[href*='logout']"
    NAV_LINKS         = "nav a, .sidebar-nav a"
    NOTIFICATION_BELL = "[data-testid='notifications'], .notification-bell"
    NOTIFICATION_COUNT = "[data-testid='notif-count'], .badge"

    def __init__(self, page: Page):
        super().__init__(page)
        self.url = f"{settings.base_url}/dashboard"

    # ── Actions ───────────────────────────────────────────────────────────────

    def open(self) -> "DashboardPage":
        self.navigate(self.url)
        return self

    def logout(self) -> None:
        self.click(self.USER_MENU)
        self.click(self.LOGOUT_OPTION)

    def get_welcome_text(self) -> str:
        return self.get_text(self.WELCOME_HEADING)

    def get_nav_links(self) -> list[str]:
        return self.get_all_texts(self.NAV_LINKS)

    def get_notification_count(self) -> int:
        try:
            count_text = self.get_text(self.NOTIFICATION_COUNT)
            return int(count_text)
        except Exception:
            return 0

    # ── Assertions ────────────────────────────────────────────────────────────

    def assert_dashboard_loaded(self) -> None:
        self.assert_url_contains("/dashboard")
        self.assert_visible(self.WELCOME_HEADING)

    def assert_welcome_contains(self, name: str) -> None:
        self.assert_contains_text(self.WELCOME_HEADING, name)

    def assert_nav_link_present(self, link_text: str) -> None:
        links = self.get_nav_links()
        assert any(link_text.lower() in l.lower() for l in links), \
            f"Nav link '{link_text}' not found. Available: {links}"
