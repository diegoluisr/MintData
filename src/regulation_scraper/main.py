import asyncio
import datetime
import uuid
from pathlib import Path

import aiofiles
from typing import Annotated, Optional
from rich.console import Console

import typer

from regulation_scraper.dynamic import load_module
from regulation_scraper.schemas.regulation import RegulationUnit, RegulationSection
from regulation_scraper.scrapers.regulation_scraper import RegulationScraper

app = typer.Typer()
console = Console()


@app.command()
def scrape(
    out: Annotated[
        Path,
        typer.Argument(
            exists=False,
            help="Output directory where scraped regulations will be written",
        ),
    ],
    state: Annotated[Optional[list[str]], typer.Option()] = None,
):
    states = state or []
    if not states:
        print("No states provided...")
        return

    for state in states:
        state = state.lower()
        mod = load_module(f"./scrapers/{state}.py")
        scraper: RegulationScraper = mod.SCRAPER

        with console.status(f"Scraping {state}..."):
            asyncio.run(run(state, out, scraper))


async def run(state: str, out: Path, scraper: RegulationScraper):
    uid = "-".join(
        [
            datetime.datetime.now().strftime("%Y-%m-%d_%H_%M_%S"),
            str(uuid.uuid4()),
        ]
    )

    async def _prep(_type: str) -> Path:
        _out = out / uid / _type / f"{state}.jsonl"
        await aiofiles.os.makedirs(_out.parent, exist_ok=True)
        return _out

    try:
        async with (
            aiofiles.open(await _prep("reg_unit"), "w") as unit,
            aiofiles.open(await _prep("reg_section"), "w") as section,
        ):
            async for reg in scraper.regulations():
                json = reg.model_dump_json()
                if isinstance(reg, RegulationUnit):
                    print(f"Regulatory Unit: {reg.external_reference_id}")
                    await unit.write(json + "\n")
                elif isinstance(reg, RegulationSection):
                    print(f"Regulatory Section: {reg.external_reference_id}")
                    await section.write(json + "\n")
                else:
                    raise ValueError(f"Unexpected regulation type: {type(reg)}")
    finally:
        scraper.close()
