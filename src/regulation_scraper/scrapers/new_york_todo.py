from typing import AsyncGenerator
from urllib.parse import urljoin
from uuid import UUID

from selectolax.parser import Node

from regulation_scraper.schemas.regulation import (
    RegulationItem,
    RegulationUnit,
    RegulationSection,
    RegulationStatus,
)
from regulation_scraper.scrapers.regulation_scraper import RegulationScraper

_SEED = "https://govt.westlaw.com/calregs/Document/I7A6B47D0FD4311ECBA0CE8BD2C3F45C2?viewType=FullText&originationContext=documenttoc&transitionType=StatuteNavigator&contextData=%28sc.Default%29"
_SHORT_NAMES = {
    "TODO": "TODO"
}
_DECOMPOSE = [
    "TODO"
]


class NewYork(RegulationScraper):
    async def regulations(self) -> AsyncGenerator[RegulationItem]:
        seen: dict[str, RegulationUnit] = {}
        page_url = _SEED
        section_idx: int = 0
        pass

    def _section(
        self, page: Node, page_url: str, unit_id: UUID, section_idx: int
    ) -> RegulationSection:
        document = page.css_first("#co_document")
        for selector in _DECOMPOSE:
            for node in document.css(selector):
                node.decompose(recursive=True)
        pass


def _reg_unit(page_url: str, page: Node) -> RegulationUnit:
    pass


SCRAPER = NewYork()
