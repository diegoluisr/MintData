# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

`regulation-scraper` — async scrapers for state regulatory codes (currently California via Westlaw; New York is a stub in `new_york_todo.py`). Python >= 3.13, managed with `uv`.

## Commands

```bash
uv sync                                          # install deps (incl. dev group)
uv run regulation-scraper scrape <out_dir> --state california   # run a scrape (repeat --state for more)
uv run pytest                                    # run tests (testpaths = tests/)
uv run pytest tests/test_foo.py::test_name       # run a single test
uv run ruff check                                # lint
```

Tests use `pytest-asyncio` (fixture loop scope is `class`) and `pytest-httpserver` for HTTP mocking.

## Architecture

Flow: `main.py` (Typer CLI) → dynamically loads a per-state scraper module → the scraper yields Pydantic models → CLI writes them as JSONL.

- **Dynamic scraper loading**: `main.py` does not import scrapers. It uses `dynamic.load_module()` to load `src/regulation_scraper/scrapers/<state>.py` by file path (relative to `dynamic.py`'s directory) and reads a module-level `SCRAPER` variable, which must be an instance of the scraper. So `--state california` maps directly to the filename `scrapers/california.py`. To add a state: create that file, subclass `RegulationScraper`, and assign `SCRAPER = <YourClass>()` at module level.
- **`RegulationScraper` base class** (`scrapers/regulation_scraper.py`): provides `page(url)` (fetch + parse into a selectolax `Node`) and `markdown(node)` (HTML → markdown via markitdown). Subclasses implement `regulations()`, an async generator yielding `RegulationUnit` (a node in the title/division/chapter hierarchy) and `RegulationSection` (actual regulation text, linked to its unit via `unit_id` with a per-unit `index`) — both defined in `schemas/regulation.py`, both frozen Pydantic models.
- **Caching**: `page()` caches raw HTML in `.cache/<scraper_class_name_lowercase>/<uuid5-of-url>.html` and reads from cache on subsequent runs. Delete the cache dir to force refetch.
- **HTTP**: `web/http_client.py` uses `curl_cffi` with Chrome impersonation (needed to get past Westlaw's bot detection).
- **Output layout**: `<out_dir>/<timestamp>-<uuid>/reg_unit/<state>.jsonl` and `.../reg_section/<state>.jsonl` — a fresh run directory per invocation.
- Everything I/O-bound is async (`aiofiles`, async generators); the CLI bridges with `asyncio.run()` per state.

## Conventions

- Relative imports are banned (ruff `TID252`, `ban-relative-imports = "all"`); always use absolute `regulation_scraper.` imports.
- OpenSpec (`openspec/`) is used for spec-driven change proposals (`/opsx:propose`, `/opsx:apply`, etc.).
