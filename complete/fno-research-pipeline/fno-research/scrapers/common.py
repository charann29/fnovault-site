"""
Shared utilities for all scrapers.
Provides: database connection, structured logging, rate limiting, HTTP client,
spend tracking, job queue, content extraction helpers.
"""
from __future__ import annotations

import asyncio
import hashlib
import json
import os
import random
import re
import sqlite3
import time
from contextlib import contextmanager
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any, Iterable, Optional
from urllib.parse import urlparse

import httpx
import yaml
from dotenv import load_dotenv
from loguru import logger
from tenacity import (
    retry,
    retry_if_exception_type,
    stop_after_attempt,
    wait_exponential,
)

# --------------------------------------------------------------------------
# Project paths and config
# --------------------------------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
LOG_DIR = DATA_DIR / "logs"
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"
OUTPUT_DIR = PROJECT_ROOT / "output"
CONFIG_PATH = PROJECT_ROOT / "config.yaml"
DB_PATH = DATA_DIR / "corpus.db"

for d in (DATA_DIR, LOG_DIR, RAW_DIR, PROCESSED_DIR, OUTPUT_DIR):
    d.mkdir(parents=True, exist_ok=True)

load_dotenv(PROJECT_ROOT / ".env")


def load_config() -> dict:
    """Load config.yaml."""
    with open(CONFIG_PATH) as f:
        return yaml.safe_load(f)


CONFIG = load_config()


# --------------------------------------------------------------------------
# Logging — structured JSON to file, pretty to console
# --------------------------------------------------------------------------

def setup_logging(scraper_name: str) -> None:
    """Configure loguru: pretty console + structured JSON file."""
    log_file = LOG_DIR / f"{scraper_name}.jsonl"
    logger.remove()
    # Console
    logger.add(
        lambda msg: print(msg, end=""),
        level="INFO",
        format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | "
               "<cyan>{name}</cyan> - <level>{message}</level>",
        colorize=True,
    )
    # File (JSON Lines)
    logger.add(
        log_file,
        level="DEBUG",
        serialize=True,  # JSON output
        rotation="50 MB",
        retention="14 days",
    )


# --------------------------------------------------------------------------
# Database
# --------------------------------------------------------------------------

@contextmanager
def db_conn(path: Path = DB_PATH):
    """Context-managed SQLite connection."""
    conn = sqlite3.connect(str(path), timeout=30.0)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA journal_mode = WAL")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db() -> None:
    """Initialize database from schema.sql."""
    schema_path = PROJECT_ROOT / "schema.sql"
    with db_conn() as conn:
        conn.executescript(schema_path.read_text())
    logger.info(f"Database initialized at {DB_PATH}")


def upsert_source(
    *,
    source_type: str,
    url: str,
    title: Optional[str] = None,
    author: Optional[str] = None,
    publish_date: Optional[datetime] = None,
    raw_content: Optional[str] = None,
    cleaned_markdown: Optional[str] = None,
    word_count: Optional[int] = None,
    engagement_score: int = 0,
    metadata: Optional[dict] = None,
    scrape_status: str = "success",
) -> int:
    """Insert or update a source. Returns row id."""
    domain = urlparse(url).netloc.lower() if url else None
    if word_count is None and cleaned_markdown:
        word_count = len(cleaned_markdown.split())
    metadata_json = json.dumps(metadata or {})

    with db_conn() as conn:
        cur = conn.execute(
            """
            INSERT INTO sources
                (source_type, url, domain, title, author, publish_date,
                 raw_content, cleaned_markdown, word_count, engagement_score,
                 metadata, scrape_status, scraped_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
            ON CONFLICT(url) DO UPDATE SET
                title = excluded.title,
                author = excluded.author,
                publish_date = excluded.publish_date,
                raw_content = excluded.raw_content,
                cleaned_markdown = excluded.cleaned_markdown,
                word_count = excluded.word_count,
                engagement_score = excluded.engagement_score,
                metadata = excluded.metadata,
                scrape_status = excluded.scrape_status,
                scraped_at = CURRENT_TIMESTAMP
            """,
            (
                source_type, url, domain, title, author,
                publish_date.isoformat() if publish_date else None,
                raw_content, cleaned_markdown, word_count, engagement_score,
                metadata_json, scrape_status,
            ),
        )
        # Get id (lastrowid only set on INSERT, not UPDATE)
        if cur.lastrowid:
            return cur.lastrowid
        row = conn.execute("SELECT id FROM sources WHERE url = ?", (url,)).fetchone()
        return row["id"]


# --------------------------------------------------------------------------
# Job queue (for resumable scraping)
# --------------------------------------------------------------------------

def enqueue_job(job_type: str, job_key: str) -> None:
    """Add a job to the queue. Idempotent."""
    with db_conn() as conn:
        conn.execute(
            """
            INSERT OR IGNORE INTO scrape_jobs (job_type, job_key, status)
            VALUES (?, ?, 'pending')
            """,
            (job_type, job_key),
        )


def claim_pending_jobs(job_type: str, limit: int = 100) -> list[str]:
    """Atomically claim pending jobs of a type. Returns job_keys."""
    with db_conn() as conn:
        rows = conn.execute(
            """
            SELECT id, job_key FROM scrape_jobs
            WHERE job_type = ? AND status = 'pending'
            ORDER BY created_at
            LIMIT ?
            """,
            (job_type, limit),
        ).fetchall()
        if not rows:
            return []
        ids = [r["id"] for r in rows]
        conn.executemany(
            "UPDATE scrape_jobs SET status='in_progress', started_at=CURRENT_TIMESTAMP "
            "WHERE id=?",
            [(i,) for i in ids],
        )
        return [r["job_key"] for r in rows]


def mark_job(job_type: str, job_key: str, status: str, error: Optional[str] = None) -> None:
    """Mark a job complete or failed."""
    with db_conn() as conn:
        conn.execute(
            """
            UPDATE scrape_jobs
            SET status = ?,
                last_error = ?,
                attempts = attempts + 1,
                completed_at = CASE WHEN ? IN ('success','dead') THEN CURRENT_TIMESTAMP ELSE NULL END
            WHERE job_type = ? AND job_key = ?
            """,
            (status, error, status, job_type, job_key),
        )


def job_stats() -> dict[str, dict[str, int]]:
    """Return per-job-type counts of statuses."""
    with db_conn() as conn:
        rows = conn.execute(
            "SELECT job_type, status, COUNT(*) c FROM scrape_jobs GROUP BY job_type, status"
        ).fetchall()
    stats: dict[str, dict[str, int]] = {}
    for r in rows:
        stats.setdefault(r["job_type"], {})[r["status"]] = r["c"]
    return stats


# --------------------------------------------------------------------------
# API spend tracking
# --------------------------------------------------------------------------

def track_spend(api_service: str, operation: str, units: float, cost_usd: float) -> None:
    """Record an API call's cost. Halts pipeline if MAX_SPEND_USD exceeded."""
    with db_conn() as conn:
        conn.execute(
            "INSERT INTO api_spend (api_service, operation, units_used, cost_usd) VALUES (?, ?, ?, ?)",
            (api_service, operation, units, cost_usd),
        )
        total = conn.execute("SELECT COALESCE(SUM(cost_usd), 0) t FROM api_spend").fetchone()["t"]
    cap = float(os.getenv("MAX_SPEND_USD", "500"))
    if total > cap:
        logger.error(f"Spend cap exceeded: ${total:.2f} > ${cap:.2f}. Halting.")
        raise SystemExit(1)
    if total > cap * 0.8:
        logger.warning(f"Spend at 80% of cap: ${total:.2f}/${cap:.2f}")


# --------------------------------------------------------------------------
# Rate limiting — per-domain async semaphores
# --------------------------------------------------------------------------

class RateLimiter:
    """Per-domain concurrency limiter + jittered delays."""

    def __init__(self, max_per_domain: int = 2, max_global: int = 10):
        self.max_per_domain = max_per_domain
        self.global_sem = asyncio.Semaphore(max_global)
        self.domain_sems: dict[str, asyncio.Semaphore] = {}
        self.last_request_per_domain: dict[str, float] = {}

    def _sem(self, domain: str) -> asyncio.Semaphore:
        if domain not in self.domain_sems:
            self.domain_sems[domain] = asyncio.Semaphore(self.max_per_domain)
        return self.domain_sems[domain]

    @contextmanager
    def _no_op(self):
        yield

    async def acquire(self, url: str):
        """Acquire both global + domain locks, with jittered delay."""
        domain = urlparse(url).netloc.lower()
        await self.global_sem.acquire()
        await self._sem(domain).acquire()
        # Polite delay
        min_d = float(os.getenv("REQUEST_DELAY_MIN", "1.0"))
        max_d = float(os.getenv("REQUEST_DELAY_MAX", "3.0"))
        last = self.last_request_per_domain.get(domain, 0.0)
        elapsed = time.time() - last
        if elapsed < min_d:
            await asyncio.sleep(min_d - elapsed + random.uniform(0, max_d - min_d))
        self.last_request_per_domain[domain] = time.time()

    def release(self, url: str):
        domain = urlparse(url).netloc.lower()
        self._sem(domain).release()
        self.global_sem.release()


_limiters_by_loop: dict[int, RateLimiter] = {}


def get_default_limiter() -> RateLimiter:
    loop = asyncio.get_running_loop()
    loop_id = id(loop)
    limiter = _limiters_by_loop.get(loop_id)
    if limiter is None:
        limiter = RateLimiter(
            max_per_domain=CONFIG["scraping"]["max_concurrent_per_domain"],
            max_global=CONFIG["scraping"]["max_concurrent_global"],
        )
        _limiters_by_loop[loop_id] = limiter
    return limiter


# --------------------------------------------------------------------------
# Async HTTP client with retries
# --------------------------------------------------------------------------

def pick_user_agent() -> str:
    return random.choice(CONFIG["scraping"]["user_agents"])


@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=2, min=2, max=30),
    retry=retry_if_exception_type((httpx.HTTPError, httpx.TimeoutException)),
    reraise=True,
)
async def fetch_url(
    url: str,
    *,
    timeout: float = 30.0,
    headers: Optional[dict] = None,
    follow_redirects: bool = True,
    limiter: Optional[RateLimiter] = None,
) -> tuple[int, str, dict]:
    """Polite, retried HTTP GET. Returns (status, text, headers)."""
    limiter = limiter or get_default_limiter()
    await limiter.acquire(url)
    try:
        req_headers = {
            "User-Agent": pick_user_agent(),
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "en-IN,en;q=0.9",
        }
        if headers:
            req_headers.update(headers)
        async with httpx.AsyncClient(
            timeout=timeout, follow_redirects=follow_redirects, http2=True
        ) as client:
            r = await client.get(url, headers=req_headers)
            return r.status_code, r.text, dict(r.headers)
    finally:
        limiter.release(url)


# --------------------------------------------------------------------------
# Content extraction helpers
# --------------------------------------------------------------------------

def html_to_markdown(html: str, url: str = "") -> tuple[str, dict]:
    """Convert HTML to clean markdown. Tries crawl4ai first, then trafilatura,
    then BeautifulSoup fallback. Returns (markdown, metadata)."""
    # Try trafilatura first — handles most blogs well
    try:
        import trafilatura
        from trafilatura.metadata import extract_metadata

        text = trafilatura.extract(
            html,
            include_comments=False,
            include_tables=True,
            include_links=True,
            output_format="markdown",
            url=url,
        )
        if text and len(text) > 200:
            meta = extract_metadata(html, default_url=url)
            return text, {
                "title": meta.title if meta else None,
                "author": meta.author if meta else None,
                "date": meta.date if meta else None,
                "extraction_method": "trafilatura",
            }
    except Exception as e:
        logger.debug(f"trafilatura failed for {url}: {e}")

    # Fallback to readability + BeautifulSoup
    try:
        from readability import Document
        from bs4 import BeautifulSoup

        doc = Document(html)
        title = doc.title()
        summary_html = doc.summary()
        soup = BeautifulSoup(summary_html, "lxml")
        text = soup.get_text("\n", strip=True)
        if text and len(text) > 200:
            return text, {"title": title, "extraction_method": "readability"}
    except Exception as e:
        logger.debug(f"readability failed for {url}: {e}")

    # Last resort
    try:
        from bs4 import BeautifulSoup
        soup = BeautifulSoup(html, "lxml")
        for tag in soup(["script", "style", "nav", "footer", "header"]):
            tag.decompose()
        text = soup.get_text("\n", strip=True)
        return text, {"extraction_method": "bs4_fallback"}
    except Exception:
        return "", {"extraction_method": "failed"}


def url_hash(url: str) -> str:
    """Stable hash of a URL for filename use."""
    return hashlib.sha256(url.encode()).hexdigest()[:16]


def save_raw(content: str, url: str, subdir: str = "html") -> Path:
    """Save raw scraped content under data/raw/{subdir}/{hash}.txt"""
    d = RAW_DIR / subdir
    d.mkdir(parents=True, exist_ok=True)
    p = d / f"{url_hash(url)}.txt"
    p.write_text(content)
    return p


# --------------------------------------------------------------------------
# Tax-domain regexes (used by claim extraction later)
# --------------------------------------------------------------------------

SECTION_PATTERN = re.compile(
    r"\bSection\s+(\d+[A-Z]{0,3}(?:\(\w+\))?)\b", re.IGNORECASE
)
CIRCULAR_PATTERN = re.compile(
    r"\bCircular\s+(?:No\.?\s*)?(\d+/\d{4})\b", re.IGNORECASE
)
NOTIFICATION_PATTERN = re.compile(
    r"\bNotification\s+(?:No\.?\s*)?(\d+/\d{4})\b", re.IGNORECASE
)
FORM_PATTERN = re.compile(
    r"\b(ITR[-\s]?\d|Form\s+\d+[A-Z]{0,3}|3C[ABD])\b"
)
TURNOVER_AMOUNT_PATTERN = re.compile(
    r"(?:Rs\.?|₹|INR)\s*([\d,]+(?:\.\d+)?)\s*(crore|lakh|cr|lac)?", re.IGNORECASE
)


def extract_tax_entities(text: str) -> dict[str, list[str]]:
    """Extract sections, circulars, notifications, forms from text."""
    return {
        "sections": list(set(SECTION_PATTERN.findall(text))),
        "circulars": list(set(CIRCULAR_PATTERN.findall(text))),
        "notifications": list(set(NOTIFICATION_PATTERN.findall(text))),
        "forms": list(set(FORM_PATTERN.findall(text))),
    }


def insert_entities(source_id: int, text: str) -> None:
    """Extract and persist tax entities found in source text."""
    found = extract_tax_entities(text)
    rows = []
    for kind, items in found.items():
        for item in items:
            rows.append((source_id, kind.rstrip("s"), item, ""))
    if rows:
        with db_conn() as conn:
            conn.executemany(
                "INSERT INTO entities (source_id, entity_type, entity_name, context_snippet) "
                "VALUES (?, ?, ?, ?)",
                rows,
            )


# --------------------------------------------------------------------------
# Utility
# --------------------------------------------------------------------------

def chunked(iterable: Iterable, n: int):
    """Yield successive n-sized chunks from iterable."""
    batch = []
    for item in iterable:
        batch.append(item)
        if len(batch) == n:
            yield batch
            batch = []
    if batch:
        yield batch


def parse_date(value: Any) -> Optional[datetime]:
    """Best-effort date parsing."""
    if not value:
        return None
    if isinstance(value, datetime):
        return value
    try:
        from dateutil.parser import parse as date_parse
        return date_parse(str(value))
    except Exception:
        return None


@dataclass
class ScrapeResult:
    """Standard return type from any scraper."""
    success: bool
    source_id: Optional[int] = None
    url: Optional[str] = None
    error: Optional[str] = None
    metadata: dict = field(default_factory=dict)


if __name__ == "__main__":
    # Quick sanity check
    setup_logging("common_test")
    init_db()
    logger.info("Common module OK")
    logger.info(f"Database: {DB_PATH}")
    logger.info(f"Config keys: {list(CONFIG.keys())}")
