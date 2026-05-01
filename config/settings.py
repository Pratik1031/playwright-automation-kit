"""
Central settings loader.
Reads config/config.yaml and merges with .env overrides.
"""
import os
import yaml
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

ROOT_DIR = Path(__file__).parent.parent
CONFIG_FILE = ROOT_DIR / "config" / "config.yaml"


def _load_yaml() -> dict:
    with open(CONFIG_FILE, "r") as f:
        return yaml.safe_load(f)


class Settings:
    """Single source of truth for all configuration values."""

    def __init__(self):
        raw = _load_yaml()
        env = os.getenv("ENV", raw.get("default_env", "qa"))
        self.env = env

        env_cfg = raw["environments"].get(env, {})
        browser_cfg = raw.get("browser", {})
        retry_cfg = raw.get("retry", {})
        pdf_cfg = raw.get("pdf", {})
        api_cfg = raw.get("api", {})

        # URLs — allow .env overrides
        self.base_url: str = os.getenv("BASE_URL", env_cfg.get("base_url", ""))
        self.api_base_url: str = os.getenv("API_BASE_URL", env_cfg.get("api_base_url", ""))
        self.timeout: int = env_cfg.get("timeout", 30000)

        # Credentials
        self.username: str = os.getenv("APP_USERNAME", "")
        self.password: str = os.getenv("APP_PASSWORD", "")
        self.api_key: str = os.getenv("API_KEY", "")

        # SSO
        self.sso_client_id: str = os.getenv("SSO_CLIENT_ID", "")
        self.sso_client_secret: str = os.getenv("SSO_CLIENT_SECRET", "")
        self.sso_token_url: str = os.getenv("SSO_TOKEN_URL", "")

        # Browser
        self.browser_name: str = browser_cfg.get("name", "chromium")
        self.headless: bool = env_cfg.get("headless", True)
        self.slow_mo: int = browser_cfg.get("slow_mo", 0)
        self.video: str = browser_cfg.get("video", "retain-on-failure")
        self.screenshot: str = browser_cfg.get("screenshot", "only-on-failure")
        self.trace: str = browser_cfg.get("trace", "retain-on-failure")

        # Retry
        self.retry_count: int = retry_cfg.get("count", 2)
        self.retry_delay: int = retry_cfg.get("delay", 1000)

        # PDF
        self.pdf_download_dir: str = str(ROOT_DIR / pdf_cfg.get("download_dir", "reports/downloads"))
        self.pdf_timeout: int = pdf_cfg.get("timeout", 15)

        # API
        self.api_timeout: int = api_cfg.get("timeout", 10)
        self.api_verify_ssl: bool = api_cfg.get("verify_ssl", True)

    def __repr__(self):
        return f"<Settings env={self.env} base_url={self.base_url}>"


# Singleton — import this everywhere
settings = Settings()
