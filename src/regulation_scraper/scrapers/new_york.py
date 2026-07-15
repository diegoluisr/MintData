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

# Title 15 (Motor Vehicles) root browse page. NB: the take-home's listed Title 15
# guid actually resolves to Part 79; this is the real Title 15 root, taken from
# the breadcrumb of a Title 15 child page.
_ROOT = "https://govt.westlaw.com/nycrr/Browse/Home/NewYork/UnofficialNewYorkCodesRulesandRegulations?guid=I51dc5680ac3d11dd9f72c1eb90efe723&originationContext=documenttoc&transitionType=Default&contextData=(sc.Default)"
_STATE = "New York"
_SHORT_NAMES = {
    "Title": "T.",
    "Subtitle": "Subt.",
    "Chapter": "Ch.",
    "Subchapter": "Subch.",
    "Part": "Pt.",
    "Subpart": "Subpt.",
    "Article": "Art.",
}
_DECOMPOSE = [
    ".co_genericBoxContent",
    "#co_endOfDocument",
]


def _status(name: str) -> RegulationStatus:
    # Westlaw renders repeal as "(Repealed)" on the browse TOC but "[Repealed]"
    # on the document page, so detect it independent of the surrounding marker.
    return (
        RegulationStatus.REPEALED
        if "repealed" in name.lower()
        else RegulationStatus.ACTIVE
    )


def _external_reference_id(hierarchy: list[str]) -> str:
    parts: list[str] = []
    for level in hierarchy:
        tokens = level.split()
        short = _SHORT_NAMES.get(tokens[0], tokens[0])
        if len(tokens) >= 2:
            parts.append(f"{short} {tokens[1].rstrip('.')}")
        else:
            parts.append(short)
    return ", ".join(parts)


def _hierarchy(page: Node) -> list[str]:
    # Breadcrumb ancestors (dropping the leading "Browse - ..." crumb) plus the
    # current page heading form the full hierarchy path to this node.
    crumbs = page.css("#co_breadcrumbsContainer a")
    ancestors = [c.text().strip() for c in crumbs[1:]]
    heading = page.css_first("h1").text().strip()
    return ancestors + [heading]


class NewYork(RegulationScraper):
    async def regulations(self) -> AsyncGenerator[RegulationItem]:
        async for item in self._walk(_ROOT):
            yield item

    async def _walk(self, browse_url: str) -> AsyncGenerator[RegulationItem]:
        """Depth-first walk of the Title 15 browse hierarchy.

        A browse page whose children are all content (`/Document/`) links is a
        RegulationUnit; a page with any sub-hierarchy (`/Browse/`) child is
        intermediate and is recursed into (stray content children on a mixed
        page are a documented edge case and skipped).
        """
        page = await self.page(browse_url)

        doc_links: list[Node] = []
        browse_links: list[Node] = []
        for a in page.css("ul.co_genericWhiteBox > li > a"):
            href = a.attrs.get("href", "")
            if "/Document/" in href:
                doc_links.append(a)
            elif "/Browse/" in href:
                browse_links.append(a)

        if browse_links:
            for a in browse_links:
                async for item in self._walk(urljoin(browse_url, a.attrs["href"])):
                    yield item
            return

        if not doc_links:
            return

        hierarchy = _hierarchy(page)
        unit = RegulationUnit(
            state=_STATE,
            link=browse_url,
            name=hierarchy[-1],
            external_reference_id=_external_reference_id(hierarchy),
            hierarchy=hierarchy,
            status=_status(hierarchy[-1]),
        )
        yield unit

        for index, a in enumerate(doc_links, start=1):
            doc_url = urljoin(browse_url, a.attrs["href"])
            doc_page = await self.page(doc_url)
            yield self._section(doc_page, doc_url, unit.id, index)

    def _section(
        self, page: Node, page_url: str, unit_id: UUID, section_idx: int
    ) -> RegulationSection:
        document = page.css_first("#co_document")

        title = document.css_first(".co_title")
        cite = document.css_first(".co_cites")
        external_reference_id = cite.text().strip() if cite else ""
        # Section title; "Notes"/"Refs" leaf pages have no `.co_title`, so fall
        # back to their citation (e.g. "15 CRR-NY I E 68 Notes").
        name = title.text().strip() if title else external_reference_id

        for selector in _DECOMPOSE:
            for node in document.css(selector):
                node.decompose(recursive=True)

        return RegulationSection(
            state=_STATE,
            link=page_url,
            name=name,
            external_reference_id=external_reference_id,
            content=self.markdown(document),
            unit_id=unit_id,
            index=section_idx,
            status=_status(name),
        )


SCRAPER = NewYork()
