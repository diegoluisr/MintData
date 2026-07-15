import asyncio

from seleniumbase import Driver

RECONNECT_TIME = 4


class SeleniumHttpClient:
    def __init__(self) -> None:
        self._driver: Driver | None = None

    async def fetch(self, url: str) -> str:
        return await asyncio.to_thread(self._fetch, url)

    def _fetch(self, url: str) -> str:
        if self._driver is None:
            self._driver = Driver(uc=True)

        self._driver.uc_open_with_reconnect(url, reconnect_time=RECONNECT_TIME)
        return self._driver.page_source

    def close(self) -> None:
        if self._driver is not None:
            self._driver.quit()
            self._driver = None
