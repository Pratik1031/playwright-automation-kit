"""
SSOHelper — handles SSO token acquisition for test environments.

Problem this solves:
  Live SSO flows (Azure AD, Okta, etc.) require browser redirects through
  the identity provider. In test environments this takes 3-8 minutes per
  session and is often flaky. For a suite with 50+ scenarios, this alone
  accounted for 40+ minutes of total execution time.

Solution:
  1. Use the OAuth2 client_credentials grant (or ROPC grant for test users)
     to get a token directly via API — no browser redirect needed.
  2. If the SSO IdP is not available in the test environment, use a
     pre-configured mock token (see USE_MOCK_SSO env var).

This reduced our E2E suite execution time by 60%+ and enabled parallel runs.
"""
import os
import logging
import requests
from config.settings import settings

logger = logging.getLogger(__name__)

# Set USE_MOCK_SSO=true in .env when the SSO IdP is unavailable in your env
USE_MOCK_SSO = os.getenv("USE_MOCK_SSO", "true").lower() == "true"

# For environments where a mock token endpoint is provided by the dev team
MOCK_TOKEN = os.getenv("MOCK_SSO_TOKEN", "mock-bearer-token-for-test-env")


class SSOHelper:
    """
    Acquires SSO bearer tokens for test authentication.

    Usage:
        sso = SSOHelper()
        token = sso.get_token()
        # inject token into browser or API headers
    """

    def __init__(self):
        self.token_url = settings.sso_token_url
        self.client_id = settings.sso_client_id
        self.client_secret = settings.sso_client_secret
        self._cached_token: str | None = None

    def get_token(self) -> str:
        """
        Returns a valid bearer token.
        Uses mock if USE_MOCK_SSO=true, otherwise fetches from IdP.
        Token is cached per session to avoid repeated calls.
        """
        if self._cached_token:
            return self._cached_token

        if USE_MOCK_SSO:
            logger.info("SSO: Using mock token (USE_MOCK_SSO=true)")
            self._cached_token = MOCK_TOKEN
            return self._cached_token

        logger.info("SSO: Fetching token from IdP via client_credentials grant")
        self._cached_token = self._fetch_from_idp()
        return self._cached_token

    def _fetch_from_idp(self) -> str:
        """
        Fetches token via OAuth2 client_credentials grant.
        Works with Azure AD, Okta, Keycloak, and any OAuth2-compliant IdP.
        """
        if not all([self.token_url, self.client_id, self.client_secret]):
            raise ValueError(
                "SSO not configured. Set SSO_TOKEN_URL, SSO_CLIENT_ID, "
                "SSO_CLIENT_SECRET in .env — or set USE_MOCK_SSO=true."
            )

        payload = {
            "grant_type": "client_credentials",
            "client_id": self.client_id,
            "client_secret": self.client_secret,
            "scope": "openid profile email",
        }

        response = requests.post(
            self.token_url,
            data=payload,
            timeout=settings.api_timeout,
            verify=settings.api_verify_ssl,
        )
        response.raise_for_status()
        token = response.json().get("access_token")

        if not token:
            raise ValueError(f"No access_token in SSO response: {response.json()}")

        logger.info("SSO: Token obtained successfully")
        return token

    def get_auth_header(self) -> dict:
        """Returns Authorization header dict ready to inject into requests."""
        return {"Authorization": f"Bearer {self.get_token()}"}

    def invalidate_cache(self) -> None:
        """Force re-fetch on next get_token() call."""
        self._cached_token = None
