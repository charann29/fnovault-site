"""
Google-surface scraper + keyword expansion.

Two modes:
  1. expand: Take seed keywords and grow them via Google Autocomplete + PAA + Related.
  2. scrape: For each keyword in DB, pull top N SERP results.

Uses SerpAPI for cleaner Google data when available.
Without SerpAPI, falls back to keyless search-surface scraping (Bing/DDG)
while still using Google Autocomplete for keyword expansion.

Usage:
  python -m scrapers.google_serp expand     # expand seeds → ~3,000 keywords
  python -m scrapers.google_serp scrape     # scrape SERPs for all keywords
  python -m scrapers.google_serp scrape --limit 100   # test
"""
from __future__ import annotations

import asyncio
import json
import os
import sys
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path
from typing import Optional
from urllib.parse import parse_qs, quote_plus, urlparse

import httpx
import typer
from loguru import logger

from scrapers.common import (
    CONFIG, PROJECT_ROOT, RAW_DIR,
    db_conn, enqueue_job, fetch_url, init_db, save_raw, setup_logging,
    track_spend,
)

app = typer.Typer(help="Google SERP + keyword expansion")

SERPAPI_KEY = os.getenv("SERPAPI_KEY", "")
SERPAPI_BASE = "https://serpapi.com/search.json"

# Cost per SerpAPI search: ~$0.01 on the $50/month plan (5,000 searches)
SERPAPI_COST_PER_SEARCH = 0.01

# Hard cap on SerpAPI searches per pipeline run. Free tier = 250/mo; we leave
# a 50-search buffer for retries/errors and any manual debugging.
SERPAPI_MAX_SEARCHES = int(os.getenv("SERPAPI_MAX_SEARCHES", "200"))
_SERPAPI_CALL_COUNT = 0


def _serpapi_calls_remaining() -> int:
    """Return how many SerpAPI calls are still allowed in this run."""
    return max(0, SERPAPI_MAX_SEARCHES - _SERPAPI_CALL_COUNT)

BING_SEARCH_BASE = "https://www.bing.com/search"
BING_RSS_SEARCH_BASE = "https://www.bing.com/search"
DDG_HTML_SEARCH_BASE = "https://html.duckduckgo.com/html/"

SEARCH_RESULT_KEYWORDS = {
    "tax",
    "income tax",
    "itr",
    "44ab",
    "44ad",
    "audit",
    "carry forward",
    "set off",
    "presumptive",
    "section 43",
    "section 44",
    "loss",
    "non-speculative",
    "trading tax",
}


# --------------------------------------------------------------------------
# Keyword expansion
# --------------------------------------------------------------------------

async def google_autocomplete(query: str) -> list[str]:
    """Pull Google Suggest results. Public endpoint, no key needed."""
    url = f"http://suggestqueries.google.com/complete/search?client=firefox&hl=en&gl=in&q={quote_plus(query)}"
    try:
        status, text, _ = await fetch_url(url, timeout=10)
        if status == 200:
            data = json.loads(text)
            # Format: [query, [suggestion1, suggestion2, ...]]
            return data[1] if len(data) > 1 else []
    except Exception as e:
        logger.warning(f"Autocomplete failed for '{query}': {e}")
    return []


async def serpapi_search(query: str, *, geo: str = "in", num: int = 30) -> Optional[dict]:
    """Query SerpAPI for full SERP data including PAA and related searches."""
    global _SERPAPI_CALL_COUNT
    if not SERPAPI_KEY:
        logger.error("SERPAPI_KEY not set in .env")
        return None
    if _SERPAPI_CALL_COUNT >= SERPAPI_MAX_SEARCHES:
        logger.warning(
            f"SerpAPI cap reached ({SERPAPI_MAX_SEARCHES} calls). Falling back to keyless search."
        )
        return None
    params = {
        "engine": "google",
        "q": query,
        "gl": geo,
        "hl": "en",
        "num": num,
        "api_key": SERPAPI_KEY,
    }
    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            r = await client.get(SERPAPI_BASE, params=params)
            r.raise_for_status()
            _SERPAPI_CALL_COUNT += 1
            track_spend("serpapi", "search", 1, SERPAPI_COST_PER_SEARCH)
            if _SERPAPI_CALL_COUNT % 10 == 0:
                logger.info(
                    f"SerpAPI usage: {_SERPAPI_CALL_COUNT}/{SERPAPI_MAX_SEARCHES} calls"
                )
            return r.json()
        except Exception as e:
            logger.error(f"SerpAPI failed for '{query}': {e}")
            return None


def _normalize_organic_url(href: str) -> Optional[str]:
    if not href:
        return None
    href = href.strip()
    if href.startswith("/url?"):
        parsed = urlparse(href)
        target = parse_qs(parsed.query).get("q", [None])[0]
        href = target or ""
    if not href.startswith("http"):
        return None
    parsed = urlparse(href)
    if parsed.scheme not in {"http", "https"}:
        return None
    if parsed.netloc.lower().endswith("bing.com") or parsed.netloc.lower().endswith("duckduckgo.com"):
        return None
    return href


def normalize_search_query(query: str) -> str:
    query = (query or "").strip()
    replacements = {
        "f&o": "futures and options",
        "f&o.": "futures and options",
        "fno": "futures and options",
        "itr-3": "ITR 3",
        "itr-4": "ITR 4",
    }
    lower = query.lower()
    for src, dst in replacements.items():
        lower = lower.replace(src, dst.lower())
    lower = lower.replace("&", " and ")
    lower = " ".join(lower.split())
    return lower


def configured_target_domains() -> set[str]:
    domains = set()
    for group in CONFIG.get("target_domains", {}).values():
        for target in group:
            raw = target if "://" in target else f"https://{target}"
            parsed = urlparse(raw)
            domain = parsed.netloc.lower().removeprefix("www.")
            if domain:
                domains.add(domain)
    return domains


TARGET_DOMAIN_SET = configured_target_domains()


def _empty_search_result() -> dict:
    return {
        "organic_results": [],
        "related_questions": [],
        "related_searches": [],
    }


def _parse_bing_rss(xml_text: str) -> dict:
    organic_results = []
    seen = set()
    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError:
        return _empty_search_result()

    for item in root.findall("./channel/item"):
        url = _normalize_organic_url(item.findtext("link") or "")
        title = (item.findtext("title") or "").strip()
        snippet = (item.findtext("description") or "").strip()
        if not url or not title or url in seen:
            continue
        organic_results.append({
            "position": len(organic_results) + 1,
            "link": url,
            "title": title[:300],
            "snippet": snippet[:500],
        })
        seen.add(url)

    return {
        "organic_results": organic_results,
        "related_questions": [],
        "related_searches": [],
    }


def is_relevant_search_result(url: str, title: str, snippet: str) -> bool:
    parsed = urlparse(url)
    domain = parsed.netloc.lower().removeprefix("www.")
    if domain in TARGET_DOMAIN_SET:
        return True

    haystack = " ".join([url, title, snippet]).lower()
    if any(keyword in haystack for keyword in SEARCH_RESULT_KEYWORDS):
        return True
    return False


def _parse_bing_html(html: str) -> dict:
    from bs4 import BeautifulSoup

    soup = BeautifulSoup(html, "lxml")
    organic_results = []
    seen = set()

    for item in soup.select("li.b_algo"):
        anchor = item.select_one("h2 a[href]") or item.select_one("a[href]")
        if not anchor:
            continue
        url = _normalize_organic_url(anchor.get("href"))
        if not url or url in seen:
            continue
        title = " ".join(anchor.stripped_strings)
        snippet_node = item.select_one(".b_caption p") or item.select_one("p")
        snippet = " ".join(snippet_node.stripped_strings)[:500] if snippet_node else ""
        if len(title) < 12:
            continue
        organic_results.append({
            "position": len(organic_results) + 1,
            "link": url,
            "title": title[:300],
            "snippet": snippet,
        })
        seen.add(url)

    related_searches = []
    for anchor in soup.select(".b_rs a[href]"):
        query = " ".join(anchor.stripped_strings).strip()
        if query:
            related_searches.append({"query": query})

    return {
        "organic_results": organic_results,
        "related_questions": [],
        "related_searches": related_searches,
    }


def _parse_duckduckgo_html(html: str) -> dict:
    from bs4 import BeautifulSoup

    soup = BeautifulSoup(html, "lxml")
    organic_results = []
    seen = set()

    for item in soup.select(".result"):
        anchor = item.select_one(".result__title a[href]") or item.select_one("a.result__a[href]")
        if not anchor:
            continue
        url = _normalize_organic_url(anchor.get("href"))
        if not url or url in seen:
            continue
        title = " ".join(anchor.stripped_strings)
        snippet_node = item.select_one(".result__snippet")
        snippet = " ".join(snippet_node.stripped_strings)[:500] if snippet_node else ""
        if len(title) < 12:
            continue
        organic_results.append({
            "position": len(organic_results) + 1,
            "link": url,
            "title": title[:300],
            "snippet": snippet,
        })
        seen.add(url)

    return {
        "organic_results": organic_results,
        "related_questions": [],
        "related_searches": [],
    }


async def direct_bing_search_http(query: str, *, geo: str = "in", num: int = 30) -> Optional[dict]:
    params = {
        "q": query,
        "count": min(max(num, 1), 50),
        "setlang": "en-IN",
    }
    try:
        status, html, _ = await fetch_url(
            f"{BING_SEARCH_BASE}?{httpx.QueryParams(params)}",
            timeout=20,
        )
    except Exception as e:
        logger.warning(f"Direct Bing HTTP search failed for '{query}': {e}")
        return None

    if status != 200 or not html:
        return None

    parsed = _parse_bing_html(html)
    return parsed if parsed["organic_results"] else None


async def direct_bing_rss_search(query: str, *, geo: str = "in", num: int = 30) -> Optional[dict]:
    normalized = normalize_search_query(query)
    params = {
        "format": "rss",
        "q": normalized,
    }
    try:
        status, text, _ = await fetch_url(
            f"{BING_RSS_SEARCH_BASE}?{httpx.QueryParams(params)}",
            timeout=20,
            headers={"Accept": "application/rss+xml, application/xml;q=0.9, */*;q=0.8"},
        )
    except Exception as e:
        logger.warning(f"Direct Bing RSS search failed for '{query}': {e}")
        return None

    if status != 200 or not text:
        return None

    parsed = _parse_bing_rss(text)
    return parsed if parsed["organic_results"] else None


async def direct_duckduckgo_search_http(query: str, *, geo: str = "in", num: int = 30) -> Optional[dict]:
    params = {
        "q": query,
    }
    try:
        status, html, _ = await fetch_url(
            f"{DDG_HTML_SEARCH_BASE}?{httpx.QueryParams(params)}",
            timeout=20,
        )
    except Exception as e:
        logger.warning(f"Direct DuckDuckGo HTTP search failed for '{query}': {e}")
        return None

    if status != 200 or not html:
        return None

    parsed = _parse_duckduckgo_html(html)
    return parsed if parsed["organic_results"] else None


async def google_search(query: str, *, geo: str = "in", num: int = 30) -> Optional[dict]:
    if SERPAPI_KEY and _serpapi_calls_remaining() > 0:
        result = await serpapi_search(query, geo=geo, num=num)
        if result:
            return result

    result = await direct_bing_rss_search(query, geo=geo, num=num)
    if result:
        track_spend("search_surface", "bing_rss", 0, 0)
        return result

    result = await direct_bing_search_http(query, geo=geo, num=num)
    if result:
        track_spend("search_surface", "bing_http", 0, 0)
        return result

    result = await direct_duckduckgo_search_http(query, geo=geo, num=num)
    if result:
        track_spend("search_surface", "ddg_http", 0, 0)
        return result

    logger.warning(f"Search-surface fallback returned no results for '{query}'")
    return None


async def expand_keyword(seed: str) -> list[tuple[str, str]]:
    """
    Expand a seed keyword.
    Returns list of (expanded_keyword, source) tuples.
    Sources: autocomplete, paa, related, prefix_variation
    """
    expanded: set[tuple[str, str]] = set()

    # 1. Google Autocomplete with prefix variations
    prefixes = ["", "how to ", "what is ", "best ", "free ", "calculator "]
    for prefix in prefixes:
        suggestions = await google_autocomplete(prefix + seed)
        for s in suggestions:
            expanded.add((s.lower().strip(), "autocomplete"))
        await asyncio.sleep(0.5)  # be polite

    # 2. Only SerpAPI currently provides meaningful PAA/related terms here.
    if SERPAPI_KEY and _serpapi_calls_remaining() > 0:
        serp = await google_search(seed, num=10)
        if serp:
            for q in serp.get("related_questions", []):
                if q.get("question"):
                    expanded.add((q["question"].lower().strip(), "paa"))
            for r in serp.get("related_searches", []):
                if r.get("query"):
                    expanded.add((r["query"].lower().strip(), "related"))

    return list(expanded)


def store_keyword(keyword: str, parent: str, source: str) -> None:
    """Insert keyword if new."""
    keyword = keyword.lower().strip()
    if not keyword or len(keyword) > 200:
        return
    with db_conn() as conn:
        conn.execute(
            """
            INSERT OR IGNORE INTO keywords (keyword, parent_keyword, source)
            VALUES (?, ?, ?)
            """,
            (keyword, parent, source),
        )


@app.command()
def expand(
    seeds_file: Path = typer.Option(
        PROJECT_ROOT / "keywords_seed.json",
        help="Path to seed keywords JSON",
    ),
    depth: int = typer.Option(2, help="Expansion depth (1=seeds only expand, 2=expand expansions too)"),
):
    """Expand seed keywords into a larger universe."""
    setup_logging("google_serp_expand")
    init_db()

    seeds_data = json.loads(seeds_file.read_text())
    seeds = [s["keyword"] for s in seeds_data["seeds"]]
    logger.info(f"Loaded {len(seeds)} seed keywords. Expanding to depth {depth}.")

    # Insert seeds
    for s in seeds:
        store_keyword(s, parent="", source="seed")

    asyncio.run(_expand_async(seeds, depth))

    # Stats
    with db_conn() as conn:
        total = conn.execute("SELECT COUNT(*) c FROM keywords").fetchone()["c"]
        by_source = conn.execute(
            "SELECT source, COUNT(*) c FROM keywords GROUP BY source"
        ).fetchall()
    logger.info(f"Keyword universe: {total} total")
    for row in by_source:
        logger.info(f"  {row['source']}: {row['c']}")


async def _expand_async(seeds: list[str], depth: int):
    current_layer = seeds
    for d in range(depth):
        logger.info(f"Expansion layer {d+1} on {len(current_layer)} keywords")
        next_layer: set[str] = set()
        for i, kw in enumerate(current_layer):
            logger.info(f"  [{i+1}/{len(current_layer)}] {kw}")
            results = await expand_keyword(kw)
            for new_kw, source in results:
                store_keyword(new_kw, parent=kw, source=source)
                if d < depth - 1:
                    next_layer.add(new_kw)
        current_layer = list(next_layer)


# --------------------------------------------------------------------------
# SERP scraping
# --------------------------------------------------------------------------

async def scrape_serp_for_keyword(keyword_id: int, keyword: str) -> int:
    """
    Scrape SERP for a keyword. Store results in serp_results.
    Returns number of results stored.
    """
    num_results = CONFIG["google_serp"]["results_per_keyword"]
    serp = await google_search(keyword, num=num_results)
    if not serp:
        return 0

    # Save raw for debugging
    save_raw(json.dumps(serp), f"https://google.com/search?q={keyword}", "serp_json")

    organic = serp.get("organic_results", [])
    rows = []
    for r in organic:
        position = r.get("position")
        url = r.get("link")
        title = r.get("title")
        snippet = r.get("snippet")
        if not url or not is_relevant_search_result(url, title or "", snippet or ""):
            continue
        features = {
            "displayed_link": r.get("displayed_link"),
            "sitelinks": r.get("sitelinks"),
            "rich_snippet": r.get("rich_snippet"),
        }
        rows.append((keyword_id, position, url, title, snippet, json.dumps(features)))

    with db_conn() as conn:
        conn.executemany(
            """
            INSERT INTO serp_results (keyword_id, position, url, title, snippet, serp_features)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            rows,
        )
        conn.execute("UPDATE keywords SET serp_scraped = TRUE WHERE id = ?", (keyword_id,))

    # Also enqueue the URLs for blog crawler
    for r in rows:
        url = r[2]
        enqueue_job("blog_crawl", url)

    return len(rows)


@app.command()
def scrape(
    limit: int = typer.Option(0, help="Max keywords to scrape (0 = all unscraped)"),
    parallel: int = typer.Option(3, help="Concurrent SERP requests"),
):
    """Scrape SERPs for all keywords not yet scraped."""
    setup_logging("google_serp_scrape")
    init_db()

    with db_conn() as conn:
        # Prioritize seed keywords first (highest intent), then PAA/related, then autocomplete.
        # Within a source bucket, shorter keywords (head terms) get scraped first because
        # they have more SERP signal per query.
        q = """
            SELECT id, keyword FROM keywords
            WHERE serp_scraped = FALSE
            ORDER BY
              CASE source
                WHEN 'seed' THEN 0
                WHEN 'paa' THEN 1
                WHEN 'related' THEN 2
                WHEN 'autocomplete' THEN 3
                ELSE 4
              END,
              LENGTH(keyword) ASC
        """
        if limit > 0:
            q += f" LIMIT {limit}"
        rows = conn.execute(q).fetchall()

    if not rows:
        logger.info("No keywords to scrape.")
        return

    logger.info(f"Scraping SERPs for {len(rows)} keywords (parallel={parallel})")

    async def runner():
        sem = asyncio.Semaphore(parallel)
        async def one(r):
            async with sem:
                try:
                    n = await scrape_serp_for_keyword(r["id"], r["keyword"])
                    logger.info(f"  {r['keyword']!r}: {n} results")
                except Exception as e:
                    logger.error(f"  {r['keyword']!r}: FAILED — {e}")
        await asyncio.gather(*[one(r) for r in rows])

    asyncio.run(runner())

    with db_conn() as conn:
        urls = conn.execute("SELECT COUNT(DISTINCT url) c FROM serp_results").fetchone()["c"]
    logger.info(f"Total unique URLs discovered: {urls}")


@app.command()
def stats():
    """Show keyword + SERP stats."""
    init_db()
    with db_conn() as conn:
        total_kw = conn.execute("SELECT COUNT(*) c FROM keywords").fetchone()["c"]
        scraped_kw = conn.execute(
            "SELECT COUNT(*) c FROM keywords WHERE serp_scraped = TRUE"
        ).fetchone()["c"]
        total_urls = conn.execute(
            "SELECT COUNT(DISTINCT url) c FROM serp_results"
        ).fetchone()["c"]
        top_domains = conn.execute(
            """
            SELECT
                SUBSTR(url, INSTR(url, '://')+3,
                       INSTR(SUBSTR(url, INSTR(url, '://')+3), '/')-1) domain,
                COUNT(*) c
            FROM serp_results
            GROUP BY domain
            ORDER BY c DESC
            LIMIT 20
            """
        ).fetchall()

    print(f"Keywords: {total_kw} total, {scraped_kw} scraped")
    print(f"Unique URLs in SERPs: {total_urls}")
    print("\nTop domains:")
    for r in top_domains:
        print(f"  {r['domain']}: {r['c']} appearances")


if __name__ == "__main__":
    app()
