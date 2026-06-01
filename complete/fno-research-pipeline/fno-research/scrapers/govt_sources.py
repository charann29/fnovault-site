"""
Government primary source scraper.

Pulls the authoritative ground truth used for fact-checking:
  - Income Tax Act sections (from incometaxindia.gov.in)
  - Notifications and circulars (CBDT, CBIC)
  - ICAI guidance notes (8th Edition on Tax Audit)
  - eGazette finance act texts
  - ITAT/CESTAT decisions involving F&O / Section 43(5)

These sources back every claim verification in Phase 4.

Usage:
  python -m scrapers.govt_sources crawl       # crawl all configured
  python -m scrapers.govt_sources crawl --source incometaxindia
"""
from __future__ import annotations

import asyncio
import json
import re
from datetime import datetime
from typing import Optional
from urllib.parse import urljoin, urlparse

import typer
from loguru import logger

from scrapers.common import (
    CONFIG, db_conn, fetch_url, html_to_markdown, init_db,
    insert_entities, save_raw, setup_logging, upsert_source,
)

app = typer.Typer(help="Government primary source scraper")


async def discover_links_from_index(index_url: str, max_depth: int = 2) -> set[str]:
    """Crawl an index page and its sub-pages for downloadable docs/articles."""
    from bs4 import BeautifulSoup

    discovered: set[str] = set()
    to_visit: list[tuple[str, int]] = [(index_url, 0)]
    visited: set[str] = set()
    base_domain = urlparse(index_url).netloc

    while to_visit:
        url, depth = to_visit.pop(0)
        if url in visited or depth > max_depth:
            continue
        visited.add(url)

        try:
            status, html, _ = await fetch_url(url, timeout=30)
            if status != 200:
                continue

            soup = BeautifulSoup(html, "lxml")
            for a in soup.find_all("a", href=True):
                href = a["href"]
                full = urljoin(url, href)
                parsed = urlparse(full)
                if parsed.netloc != base_domain:
                    continue
                # Only follow links that look relevant
                if any(p in full.lower() for p in [
                    "act", "rule", "notification", "circular", "section",
                    "44ab", "44ad", "44aa", "43(5)", "f-o", "presumptive",
                    "audit", "itr", "guidance", "form-3"
                ]):
                    discovered.add(full)
                    if depth < max_depth:
                        to_visit.append((full, depth + 1))
        except Exception as e:
            logger.debug(f"Index crawl failed for {url}: {e}")
            continue

    return discovered


async def fetch_and_store_govt_doc(url: str, doc_type: str) -> Optional[int]:
    """Fetch a single government document."""
    try:
        status, html, _ = await fetch_url(url, timeout=45)
        if status != 200:
            return None

        save_raw(html, url, "govt")
        markdown, meta = html_to_markdown(html, url)
        if not markdown or len(markdown) < 100:
            return None

        # Filter to ones containing tax keywords
        kw_filter = CONFIG["govt_sources"]["filter_keywords"]
        if not any(k.lower() in markdown.lower() for k in kw_filter):
            return None

        # Extract date from title or text
        date_match = re.search(r"\b(\d{1,2}[\s/-][A-Za-z]+[\s/-]\d{4})\b", markdown[:500])
        publish_date = None
        if date_match:
            try:
                from dateutil.parser import parse
                publish_date = parse(date_match.group(1))
            except Exception:
                pass

        source_id = upsert_source(
            source_type="govt",
            url=url,
            title=meta.get("title") or url.split("/")[-1],
            publish_date=publish_date,
            raw_content=html[:50000],
            cleaned_markdown=markdown,
            metadata={"doc_type": doc_type, "authoritative": True},
        )
        insert_entities(source_id, markdown)
        return source_id
    except Exception as e:
        logger.error(f"Fetch failed for {url}: {e}")
        return None


@app.command()
def crawl(
    source: Optional[str] = typer.Option(None, help="Single source domain"),
    max_pages_per_source: int = typer.Option(500),
):
    """Crawl configured government primary sources."""
    setup_logging("govt_sources")
    init_db()

    sources_config = CONFIG["govt_sources"]["primary"]
    if source:
        sources_config = [s for s in sources_config if source in s["url"]]

    async def run():
        total = 0
        for src in sources_config:
            logger.info(f"\n=== {src['type']}: {src['url']} ===")
            links = await discover_links_from_index(src["url"], max_depth=2)
            logger.info(f"  Discovered {len(links)} candidate links")
            links_list = list(links)[:max_pages_per_source]

            sem = asyncio.Semaphore(3)  # be very polite to govt sites

            async def one(url):
                async with sem:
                    sid = await fetch_and_store_govt_doc(url, src["type"])
                    return sid

            results = await asyncio.gather(*[one(u) for u in links_list], return_exceptions=True)
            stored = sum(1 for r in results if isinstance(r, int) and r)
            logger.info(f"  Stored: {stored}/{len(links_list)}")
            total += stored

        logger.info(f"\nTotal govt docs stored: {total}")

    asyncio.run(run())


@app.command()
def icai_guidance():
    """Specifically fetch ICAI 8th Edition Guidance Note on Tax Audit (2022)."""
    setup_logging("icai_guidance")
    init_db()
    urls = [
        "https://resource.cdn.icai.org/71382dtc56751.pdf",  # 8th Ed GN
        "https://www.icai.org/post/guidance-notes-tax-audit",
        "https://kb.icai.org/pdfs/PDFFile5b27973a02e2f0.40308886.pdf",  # related
    ]

    async def run():
        for url in urls:
            sid = await fetch_and_store_govt_doc(url, "icai_guidance")
            if sid:
                logger.info(f"  Stored: {url}")

    asyncio.run(run())


@app.command()
def stats():
    init_db()
    with db_conn() as conn:
        total = conn.execute(
            "SELECT COUNT(*) c FROM sources WHERE source_type='govt'"
        ).fetchone()["c"]
        by_domain = conn.execute(
            "SELECT domain, COUNT(*) c FROM sources WHERE source_type='govt' "
            "GROUP BY domain ORDER BY c DESC"
        ).fetchall()
    print(f"Total government docs: {total}")
    for r in by_domain:
        print(f"  {r['domain']}: {r['c']}")


if __name__ == "__main__":
    app()
