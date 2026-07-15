import asyncio
import time

from seleniumbase import Driver
from selenium.common.exceptions import WebDriverException
from selenium.webdriver.common.by import By

# Base seconds to stay disconnected during a load so UC mode can pass the
# Cloudflare check before the WebDriver reattaches (escalated per attempt).
RECONNECT_TIME = 4
# How many times to re-open a URL trying to get past a Cloudflare challenge.
MAX_ATTEMPTS = 4
# Seconds to wait after a captcha-clearing gesture before re-checking readiness.
POST_CLEAR_WAIT = 3
# Content containers that only exist on a fully rendered Westlaw destination
# page — `#co_document` on content pages, `#co_breadcrumbsContainer` on
# browse/hierarchy pages — never on a Cloudflare interstitial.
READY_SELECTOR = "#co_document, #co_breadcrumbsContainer"


class SeleniumHttpClient:
    def __init__(self) -> None:
        self._driver: Driver | None = None

    async def fetch(self, url: str) -> str:
        return await asyncio.to_thread(self._fetch, url)

    def _fetch(self, url: str) -> str:
        if self._driver is None:
            self._driver = Driver(uc=True)

        for attempt in range(1, MAX_ATTEMPTS + 1):
            # Re-opening with a disconnect window is what reliably clears the
            # Cloudflare challenge; a single longer wait does not.
            self._driver.uc_open_with_reconnect(
                url, reconnect_time=RECONNECT_TIME + attempt
            )
            if self._ready():
                return self._driver.page_source

            # Challenge still showing: try to clear it (mouse then keyboard),
            # re-checking readiness after each gesture. Both are best-effort and
            # expected to raise when no challenge widget is present.
            for method in ("uc_gui_click_captcha", "uc_gui_handle_captcha"):
                try:
                    getattr(self._driver, method)()
                except Exception:
                    pass
                time.sleep(POST_CLEAR_WAIT)
                if self._ready():
                    return self._driver.page_source

        raise WebDriverException(
            f"Could not reach destination content for {url} after "
            f"{MAX_ATTEMPTS} attempts (Cloudflare challenge did not clear)"
        )

    def _ready(self) -> bool:
        """True once the destination page has rendered (not the interstitial)."""
        return bool(self._driver.find_elements(By.CSS_SELECTOR, READY_SELECTOR))

    def close(self) -> None:
        if self._driver is not None:
            self._driver.quit()
            self._driver = None
