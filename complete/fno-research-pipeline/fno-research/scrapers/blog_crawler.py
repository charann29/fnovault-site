"""
Blog/article crawler.

Consumes the blog_crawl job queue (populated by google_serp). For each URL:
  1. Fetches the page (httpx or Playwright for JS-heavy sites)
  2. Extracts clean markdown via trafilatura + fallbacks
  3. Pulls metadata (title, author, date, schema)
  4. Persists to sources table + extracts tax entities
  5. Saves raw HTML to data/raw/blog/

Special handling for known domains (Taxmann is JS-rendered, ClearTax has
structured schema, etc.).

Usage:
  python -m scrapers.blog_crawler                  # process queue
  python -m scrapers.blog_crawler --limit 50       # test batch
  python -m scrapers.blog_crawler --url https://...  # single URL
  python -m scrapers.blog_crawler --resume         # retry failed jobs
"""
from __future__ import annotations

import asyncio
import json
import re
from datetime import datetime
from typing import Optional
from urllib.parse import urlparse

import typer
from loguru import logger

from scrapers.common import (
    CONFIG,
    claim_pending_jobs, db_conn, enqueue_job, fetch_url,
    html_to_markdown, init_db, insert_entities, mark_job,
    save_raw, setup_logging, upsert_source,
)

app = typer.Typer(help="Blog/article crawler")

# Domains that need Playwright (JS-rendered SPAs)
JS_HEAVY_DOMAINS = {
    "taxmann.com",
    "www.taxmann.com",
    "incometaxindia.gov.in",
    "www.incometaxindia.gov.in",
}

# Domains we deliberately skip (paywalls, low quality, etc.)
SKIP_DOMAINS = {
    "youtube.com", "www.youtube.com",          # handled by youtube scraper
    "reddit.com", "www.reddit.com",            # handled by reddit scraper
    "twitter.com", "x.com",                    # handled by twitter scraper
    "quora.com",                               # handled by quora scraper
    "instagram.com", "www.instagram.com",
    "facebook.com", "www.facebook.com",
    "linkedin.com", "www.linkedin.com",
    "scribd.com",
    "academia.edu",
    "researchgate.net",
}

# File extensions we don't want
SKIP_EXTENSIONS = {".pdf", ".doc", ".docx", ".xls", ".xlsx", ".zip", ".rar"}

HIGH_SIGNAL_URL_TERMS = [
    "fno", "f-o", "futures-and-options", "futures-options", "futures-options-tax",
    "futures-and-options-tax", "futures", "options", "trader", "trading", "speculative",
    "non-speculative", "tax-audit", "audit", "44ab", "44ad", "44aa", "43-5", "43(5)",
    "itr-3", "itr3", "carry-forward", "carryforward", "set-off", "setoff", "turnover",
    "presumptive", "books-of-account", "schedule-cfl", "schedule-bp", "139-9", "143-1",
]

LOW_SIGNAL_URL_TERMS = [
    "elss", "mutual-fund", "mutualfund", "home-loan", "salary", "retirement", "kids",
    "education", "insurance", "gst", "msme", "bank-loan", "loan", "credit-card", "fd",
    "ulip", "sip", "nps", "ppf", "epf", "cpc", "pay-commission", "academy", "glossary",
    "course", "chartered-accountant", "ca-final", "ca-students", "exam", "admit-card",
    "results", "facebook", "wiki", "futuresfirst", "nifty", "premarkets",
    "44ada", "freelance", "freelancer", "doctor", "hospital", "professional", "hra", "aato",
]

STRICT_RELEVANCE_DOMAINS = {
    "tradingqna.com",
    "madefortrade.in",
    "groww.in",
    "taxguru.in",
    "taxmann.com",
    "taxbuddy.com",
    "indiafilings.com",
    "a2ztaxcorp.net",
    "patronaccounting.com",
    "casahuja.com",
    "fintaxpro.in",
    "vakiladda.com",
    "legaladda.com",
    "legalkamkaj.com",
    "dhan.co",
}

STRICT_FNO_URL_TERMS = [
    "fno", "f-o", "futures", "options", "stock-market", "trader", "trading",
]

STRICT_TAX_URL_TERMS = [
    "44ab", "44ad", "44aa", "43-5", "43(5)", "itr-3", "itr3", "turnover",
    "audit", "tax-audit", "carry-forward", "carryforward", "set-off", "setoff",
    "loss", "presumptive", "271b", "139-9", "143-1", "books-of-account",
]

HIGH_SIGNAL_CONTENT_PATTERNS = [
    re.compile(r"\b(?:f&o|fno|futures?\s+and\s+options?)\b", re.IGNORECASE),
    re.compile(r"\b(?:44ab|44ad|44aa|43\(5\)|section\s+44ab|section\s+44ad|section\s+44aa|section\s+43\(5\))\b", re.IGNORECASE),
    re.compile(r"\b(?:itr[- ]?3|tax audit|turnover|carry\s*forward|set\s*off|non-speculative|presumptive)\b", re.IGNORECASE),
]

LOW_SIGNAL_CONTENT_PATTERNS = [
    re.compile(r"\b(?:elss|ulip|mutual fund|home loan|retirement|kids education|fixed deposit|gst council|7th pay commission)\b", re.IGNORECASE),
    re.compile(r"\b(?:44ada|freelancers?|doctors?|hospitals?|gst|professionals?|hra)\b", re.IGNORECASE),
]


def url_relevance_score(url: str) -> int:
    lower = (url or "").lower()
    score = 0
    for term in HIGH_SIGNAL_URL_TERMS:
        if term in lower:
            score += 3
    for term in LOW_SIGNAL_URL_TERMS:
        if term in lower:
            score -= 4

    # Heavy penalty for clear non-F&O topics to ensure they drop below threshold
    for term in ["44ada", "gst", "doctor", "hospital", "freelance", "freelancer", "hra", "aato"]:
        if term in lower:
            score -= 15

    if "futures" in lower and "options" in lower:
        score += 4
    if "tax" in lower and any(term in lower for term in ["fno", "f-o", "futures", "options", "trader", "44ab", "44ad", "itr-3", "turnover"]):
        score += 4
    if any(term in lower for term in ["44ab", "44ad", "44aa", "43(5)", "43-5", "itr-3", "turnover", "carry-forward", "set-off"]):
        # Do not treat 44ada as a match for 44ad here
        if "44ad" in term and "44ada" in lower:
            pass
        else:
            score += 3
    return score


def _url_term_present(lower_url: str, term: str) -> bool:
    if term == "44ad":
        return bool(re.search(r"(^|[^a-z0-9])44ad([^a-z0-9]|$)", lower_url))
    return term in lower_url


def requires_strict_url_match(url: str) -> bool:
    domain = urlparse(url).netloc.lower().removeprefix("www.")
    return domain in STRICT_RELEVANCE_DOMAINS


def passes_strict_url_match(url: str) -> bool:
    lower = (url or "").lower()
    fno_count = sum(1 for term in STRICT_FNO_URL_TERMS if _url_term_present(lower, term))
    tax_count = sum(1 for term in STRICT_TAX_URL_TERMS if _url_term_present(lower, term))
    return (fno_count >= 1 and tax_count >= 1) or tax_count >= 2


def is_relevant_blog_url(url: str, min_score: int = 3) -> bool:
    if url_relevance_score(url) < min_score:
        return False
    if requires_strict_url_match(url) and not passes_strict_url_match(url):
        return False
    return True


def content_relevance_score(text: str) -> int:
    score = 0
    for pattern in HIGH_SIGNAL_CONTENT_PATTERNS:
        if pattern.search(text):
            score += 4
    for pattern in LOW_SIGNAL_CONTENT_PATTERNS:
        if pattern.search(text):
            score -= 5
    return score


def is_relevant_blog_content(text: str, min_score: int = 4) -> bool:
    return content_relevance_score(text or "") >= min_score


def parse_target_domain(target: str) -> tuple[str, str]:
    raw = target if "://" in target else f"https://{target}"
    parsed = urlparse(raw)
    domain = parsed.netloc.lower()
    path_prefix = parsed.path.rstrip("/")
    return domain, path_prefix


async def discover_sitemap_urls(target: str) -> list[str]:
    from bs4 import BeautifulSoup

    domain, path_prefix = parse_target_domain(target)

    candidates = [
        f"https://{domain}/sitemap.xml",
        f"https://{domain}/sitemap_index.xml",
        f"https://www.{domain}/sitemap.xml",
        f"https://www.{domain}/sitemap_index.xml",
    ]
    all_urls: set[str] = set()

    for sm_url in candidates:
        try:
            status, text, _ = await fetch_url(sm_url, timeout=20)
            if status != 200 or not text:
                continue
            soup = BeautifulSoup(text, "xml")
            nested_sitemaps = [loc.text for loc in soup.find_all("loc") if loc and loc.text]
            if soup.find("sitemap"):
                for sub_url in nested_sitemaps[:50]:
                    try:
                        sub_status, sub_text, _ = await fetch_url(sub_url, timeout=20)
                        if sub_status != 200 or not sub_text:
                            continue
                        sub_soup = BeautifulSoup(sub_text, "xml")
                        for u in sub_soup.find_all("url"):
                            loc = u.find("loc")
                            if loc and loc.text:
                                all_urls.add(loc.text)
                    except Exception:
                        continue
            else:
                for u in soup.find_all("url"):
                    loc = u.find("loc")
                    if loc and loc.text:
                        all_urls.add(loc.text)
            if all_urls:
                break
        except Exception:
            continue

    relevant = [u for u in all_urls if is_relevant_blog_url(u)]
    if path_prefix:
        relevant = [u for u in relevant if urlparse(u).path.startswith(path_prefix)]
    return sorted(dict.fromkeys(relevant))


async def seed_target_domain_jobs() -> int:
    discovered = 0
    target_domains = CONFIG.get("target_domains", {})
    seen_domains = []
    for group in target_domains.values():
        for target in group:
            target = target.strip()
            if not target or target in seen_domains:
                continue
            seen_domains.append(target)
            urls = await discover_sitemap_urls(target)
            for url in urls:
                enqueue_job("blog_crawl", url)
            discovered += len(urls)
            logger.info(f"Seeded {len(urls)} sitemap URLs for {target}")
    return discovered


def target_sitemaps_already_seeded() -> bool:
    with db_conn() as conn:
        row = conn.execute(
            "SELECT 1 FROM scrape_jobs WHERE job_type = 'target_sitemap_seed' AND job_key = 'complete' LIMIT 1"
        ).fetchone()
    return bool(row)


def mark_target_sitemaps_seeded() -> None:
    with db_conn() as conn:
        conn.execute(
            "INSERT OR IGNORE INTO scrape_jobs (job_type, job_key, status, completed_at) VALUES ('target_sitemap_seed', 'complete', 'success', CURRENT_TIMESTAMP)"
        )


def should_skip(url: str) -> tuple[bool, str]:
    """Return (skip, reason)."""
    parsed = urlparse(url)
    domain = parsed.netloc.lower()
    if domain in SKIP_DOMAINS:
        return True, f"skip_domain:{domain}"
    if any(parsed.path.lower().endswith(ext) for ext in SKIP_EXTENSIONS):
        return True, "skip_extension"
    if not is_relevant_blog_url(url):
        return True, "low_relevance_url"
    return False, ""


async def fetch_with_playwright(url: str) -> tuple[int, str]:
    """For JS-heavy sites. Slower but works on SPAs."""
    try:
        from playwright.async_api import async_playwright
    except ImportError:
        logger.error("Playwright not installed; install with: pip install playwright && playwright install chromium")
        return 0, ""

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        try:
            context = await browser.new_context(
                user_agent=CONFIG["scraping"]["user_agents"][0],
                locale="en-IN",
            )
            page = await context.new_page()
            await page.goto(url, wait_until="networkidle", timeout=45000)
            # Give SPAs time to render
            await page.wait_for_timeout(2000)
            html = await page.content()
            return 200, html
        except Exception as e:
            logger.warning(f"Playwright failed for {url}: {e}")
            return 0, ""
        finally:
            await browser.close()


def parse_schema_jsonld(html: str) -> dict:
    """Pull JSON-LD schema for richer metadata."""
    try:
        from bs4 import BeautifulSoup
        soup = BeautifulSoup(html, "lxml")
        scripts = soup.find_all("script", type="application/ld+json")
        for s in scripts:
            try:
                data = json.loads(s.string or "")
                if isinstance(data, list):
                    data = data[0]
                if isinstance(data, dict) and "@type" in data:
                    return data
            except (json.JSONDecodeError, TypeError):
                continue
    except Exception:
        pass
    return {}


def parse_publish_date(html: str, schema: dict) -> Optional[datetime]:
    """Best-effort date extraction from schema → meta → first date in text."""
    # 1. From schema
    for k in ("datePublished", "dateCreated", "publishedDate"):
        if v := schema.get(k):
            try:
                from dateutil.parser import parse
                return parse(str(v))
            except Exception:
                pass
    # 2. From meta tags
    try:
        from bs4 import BeautifulSoup
        soup = BeautifulSoup(html, "lxml")
        for prop in ("article:published_time", "og:published_time", "publish_date"):
            tag = soup.find("meta", attrs={"property": prop}) or soup.find("meta", attrs={"name": prop})
            if tag and tag.get("content"):
                from dateutil.parser import parse
                return parse(tag["content"])
    except Exception:
        pass
    # 3. From text (e.g. "Updated on: Mar 16th, 2026")
    m = re.search(r"(?:Updated on|Published|Posted on)[:\s]+([A-Z][a-z]+\s+\d{1,2}[a-z]{0,2},?\s+\d{4})", html)
    if m:
        try:
            from dateutil.parser import parse
            return parse(m.group(1))
        except Exception:
            pass
    return None


def parse_author(schema: dict, html: str) -> Optional[str]:
    """Extract author from schema or byline patterns."""
    if author := schema.get("author"):
        if isinstance(author, dict):
            return author.get("name")
        if isinstance(author, list) and author:
            return author[0].get("name") if isinstance(author[0], dict) else str(author[0])
        return str(author)
    # Common byline pattern
    m = re.search(r"By\s+(CA\s+[\w\s]+|[\w\s]+,\s*CA)", html[:2000])
    if m:
        return m.group(1).strip()
    return None


async def crawl_url(url: str) -> bool:
    """Crawl a single URL. Returns True on success."""
    skip, reason = should_skip(url)
    if skip:
        logger.debug(f"Skipping {url}: {reason}")
        mark_job("blog_crawl", url, "dead", error=reason)
        return False

    domain = urlparse(url).netloc.lower()

    try:
        # Choose fetcher
        if domain in JS_HEAVY_DOMAINS:
            status, html = await fetch_with_playwright(url)
        else:
            status, html, _ = await fetch_url(url, timeout=30)

        if status != 200 or not html:
            mark_job("blog_crawl", url, "failed", error=f"http_{status}")
            return False

        # Save raw HTML
        save_raw(html, url, "blog")

        # Extract content + metadata
        markdown, meta = html_to_markdown(html, url)
        if not markdown or len(markdown) < 300:
            mark_job("blog_crawl", url, "dead", error="content_too_short")
            return False
        if not is_relevant_blog_content(markdown):
            mark_job("blog_crawl", url, "dead", error="low_relevance_content")
            return False

        schema = parse_schema_jsonld(html)
        publish_date = parse_publish_date(html, schema) or meta.get("date")
        author = parse_author(schema, html) or meta.get("author")
        title = schema.get("headline") or meta.get("title") or ""

        source_id = upsert_source(
            source_type="blog",
            url=url,
            title=title,
            author=author,
            publish_date=publish_date if isinstance(publish_date, datetime) else None,
            raw_content=html[:100000],  # cap to avoid bloat
            cleaned_markdown=markdown,
            metadata={
                "schema": {k: v for k, v in schema.items() if not isinstance(v, (dict, list))},
                "extraction_method": meta.get("extraction_method"),
                "domain": domain,
            },
        )

        # Extract tax entities (sections, circulars, etc.)
        insert_entities(source_id, markdown)

        mark_job("blog_crawl", url, "success")
        return True

    except Exception as e:
        logger.error(f"Crawl exception for {url}: {e}")
        mark_job("blog_crawl", url, "failed", error=str(e)[:500])
        return False


async def process_queue(limit: int, parallel: int) -> None:
    """Drain the blog_crawl queue."""
    total_done = 0
    total_failed = 0

    while True:
        batch_size = min(parallel * 3, limit - total_done if limit else 100)
        if batch_size <= 0:
            break
        urls = claim_pending_jobs("blog_crawl", limit=batch_size)
        if not urls:
            logger.info("Queue empty.")
            break

        logger.info(f"Processing batch of {len(urls)} URLs (parallel={parallel})")
        sem = asyncio.Semaphore(parallel)

        async def one(u):
            async with sem:
                ok = await crawl_url(u)
                return ok

        results = await asyncio.gather(*[one(u) for u in urls], return_exceptions=True)
        for r in results:
            if r is True:
                total_done += 1
            else:
                total_failed += 1

        logger.info(f"Progress: {total_done} done, {total_failed} failed")
        if limit and total_done >= limit:
            break

    logger.info(f"Done. {total_done} successful, {total_failed} failed")


@app.command()
def run(
    limit: int = typer.Option(0, help="Max URLs to crawl (0 = no limit)"),
    parallel: int = typer.Option(5, help="Concurrent requests"),
    url: Optional[str] = typer.Option(None, help="Crawl a single URL (test mode)"),
    resume: bool = typer.Option(False, help="Re-enqueue failed jobs and retry"),
):
    """Run the blog crawler."""
    setup_logging("blog_crawler")
    init_db()

    if url:
        logger.info(f"Test mode: crawling {url}")
        result = asyncio.run(crawl_url(url))
        logger.info(f"Result: {result}")
        return

    if resume:
        with db_conn() as conn:
            n = conn.execute(
                """
                UPDATE scrape_jobs
                SET status = 'pending', attempts = attempts
                WHERE job_type = 'blog_crawl' AND status = 'failed' AND attempts < 3
                """
            ).rowcount
        logger.info(f"Re-queued {n} failed jobs")

    # Also seed the queue from any unprocessed serp_results URLs
    with db_conn() as conn:
        n = conn.execute(
            """
            INSERT OR IGNORE INTO scrape_jobs (job_type, job_key, status)
            SELECT 'blog_crawl', url, 'pending' FROM serp_results
            WHERE url NOT IN (SELECT url FROM sources WHERE source_type='blog')
            """
        ).rowcount
    logger.info(f"Seeded {n} new URLs into queue from serp_results")

    if n == 0 and not target_sitemaps_already_seeded():
        discovered = asyncio.run(seed_target_domain_jobs())
        mark_target_sitemaps_seeded()
        logger.info(f"Seeded {discovered} new URLs into queue from target domain sitemaps")
    elif n == 0:
        logger.info("Target domain sitemaps already seeded earlier; skipping reseed")

    asyncio.run(process_queue(limit, parallel))


@app.command()
def crawl_domain(
    domain: str = typer.Argument(..., help="Domain to crawl exhaustively (e.g. cleartax.in)"),
    sitemap: Optional[str] = typer.Option(None, help="Sitemap URL (auto-detected if not given)"),
):
    """Crawl all URLs in a domain's sitemap. Use for deep coverage of key sites."""
    setup_logging("blog_crawler_domain")
    init_db()

    if not sitemap:
        # Common sitemap locations
        candidates = [
            f"https://{domain}/sitemap.xml",
            f"https://{domain}/sitemap_index.xml",
            f"https://www.{domain}/sitemap.xml",
            f"https://www.{domain}/sitemap_index.xml",
        ]
    else:
        candidates = [sitemap]

    async def discover():
        from bs4 import BeautifulSoup
        all_urls = set()
        for sm_url in candidates:
            try:
                status, text, _ = await fetch_url(sm_url, timeout=20)
                if status != 200:
                    continue
                soup = BeautifulSoup(text, "xml")
                # If it's a sitemap index, recurse
                for sm in soup.find_all("sitemap"):
                    sub_url = sm.find("loc").text
                    sub_status, sub_text, _ = await fetch_url(sub_url, timeout=20)
                    sub_soup = BeautifulSoup(sub_text, "xml")
                    for u in sub_soup.find_all("url"):
                        all_urls.add(u.find("loc").text)
                # Direct URLs
                for u in soup.find_all("url"):
                    all_urls.add(u.find("loc").text)
                if all_urls:
                    break
            except Exception as e:
                logger.warning(f"Sitemap fetch failed for {sm_url}: {e}")
                continue

        relevant = [u for u in all_urls if is_relevant_blog_url(u)]
        logger.info(f"Sitemap had {len(all_urls)} URLs, {len(relevant)} tax-relevant")
        return relevant

    urls = asyncio.run(discover())
    for u in urls:
        enqueue_job("blog_crawl", u)
    logger.info(f"Enqueued {len(urls)} URLs for {domain}")


@app.command()
def prune_queue(
    min_score: int = typer.Option(3, help="Minimum URL relevance score to keep pending crawl jobs"),
):
    """Prune pending blog crawl jobs down to the F&O tax wedge."""
    setup_logging("blog_crawler_prune")
    init_db()

    with db_conn() as conn:
        pending = conn.execute(
            "SELECT job_key FROM scrape_jobs WHERE job_type='blog_crawl' AND status='pending'"
        ).fetchall()
        to_delete = [
            row["job_key"]
            for row in pending
            if not is_relevant_blog_url(row["job_key"], min_score=min_score)
        ]
        if to_delete:
            conn.executemany(
                "DELETE FROM scrape_jobs WHERE job_type='blog_crawl' AND status='pending' AND job_key = ?",
                [(url,) for url in to_delete],
            )

    logger.info(f"Pruned {len(to_delete)} low-relevance pending blog URLs")


@app.command()
def prune_corpus(
    min_score: int = typer.Option(3, help="Minimum URL relevance score to keep already-crawled blog sources"),
):
    """Delete already-crawled low-relevance blog sources and their derived rows."""
    setup_logging("blog_crawler_prune_corpus")
    init_db()

    with db_conn() as conn:
        rows = conn.execute(
            "SELECT id, url, title, cleaned_markdown FROM sources WHERE source_type='blog'"
        ).fetchall()

        to_delete = []
        for row in rows:
            title = row["title"] or ""
            content = row["cleaned_markdown"] or ""
            if not is_relevant_blog_url(row["url"], min_score=min_score):
                to_delete.append((row["id"], row["url"]))
                continue
            if requires_strict_url_match(row["url"]) and not is_relevant_blog_content(f"{title}\n\n{content[:4000]}"):
                to_delete.append((row["id"], row["url"]))

        source_ids = [sid for sid, _ in to_delete]
        urls = [url for _, url in to_delete]
        if source_ids:
            placeholders = ",".join("?" * len(source_ids))
            conn.execute(f"DELETE FROM entities WHERE source_id IN ({placeholders})", source_ids)
            conn.execute(f"DELETE FROM claims WHERE source_id IN ({placeholders})", source_ids)
            conn.execute(f"DELETE FROM pain_quotes WHERE source_id IN ({placeholders})", source_ids)
            conn.execute(f"DELETE FROM question_appearances WHERE source_id IN ({placeholders})", source_ids)
            conn.execute(f"DELETE FROM reddit_posts WHERE source_id IN ({placeholders})", source_ids)
            conn.execute(f"DELETE FROM youtube_videos WHERE source_id IN ({placeholders})", source_ids)
            conn.execute(f"DELETE FROM twitter_posts WHERE source_id IN ({placeholders})", source_ids)
            conn.execute(f"DELETE FROM sources WHERE id IN ({placeholders})", source_ids)

        if urls:
            conn.executemany(
                "DELETE FROM scrape_jobs WHERE job_type='blog_crawl' AND status='success' AND job_key = ?",
                [(url,) for url in urls],
            )

    logger.info(f"Pruned {len(to_delete)} low-relevance crawled blog sources")


if __name__ == "__main__":
    app()
