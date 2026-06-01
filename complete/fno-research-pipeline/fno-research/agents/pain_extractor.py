"""
Pain Extractor.

Mines raw community data (Reddit, Twitter, YouTube comments) for verbatim
expressions of pain, frustration, or confusion. These quotes become the
foundation for:
  - Ad copy (Eugene Schwartz "the prospect's exact words" principle)
  - Landing page headlines
  - Email subject lines
  - Tweet hooks

Categories tracked:
  - tool_failure: "Zerodha P&L is wrong", "ClearTax doesn't handle this"
  - ca_failure: "my CA filed wrong ITR", "CA charged Rs 25K and made errors"
  - notice_received: "got 139(9) notice", "got 143(1) demand"
  - deadline_anxiety: "due date approaching", "audit deadline missed"
  - knowledge_gap: "totally confused about", "don't understand turnover"
  - financial_loss: "lost Rs X in carry forward", "paid extra tax because"

Usage:
  python -m agents.pain_extractor extract
  python -m agents.pain_extractor report --category tool_failure
"""
from __future__ import annotations

import re
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from typing import Optional

import typer
from loguru import logger

from scrapers.common import (
    OUTPUT_DIR, db_conn, init_db, setup_logging,
)

app = typer.Typer(help="Pain extractor")


COMMUNITY_BLOG_DOMAINS = (
    "tradingqna.com",
    "madefortrade.in",
    "caclubindia.com",
    "taxtmi.com",
)


def is_community_demand_source(source_type: str, domain: str) -> bool:
    domain = (domain or "").lower()
    return source_type in {"reddit", "twitter", "youtube", "quora", "telegram"} or any(
        community_domain in domain for community_domain in COMMUNITY_BLOG_DOMAINS
    )


# Regex patterns per pain category — keyword-driven, fast
PAIN_PATTERNS = {
    "tool_failure": [
        re.compile(r"([^.!?\n]{20,300}(?:cleartax|quicko|tax2win|taxbuddy|zerodha console)[^.!?\n]{0,200}(?:wrong|broken|doesn't work|incorrect|bug|error|fail|crash|missing)[^.!?\n]*[.!?])", re.IGNORECASE),
        re.compile(r"([^.!?\n]{20,300}(?:wrong|incorrect|broken|missing)[^.!?\n]{0,100}(?:cleartax|quicko|tax2win|taxbuddy|zerodha)[^.!?\n]*[.!?])", re.IGNORECASE),
    ],
    "ca_failure": [
        re.compile(r"([^.!?\n]{20,300}(?:my ca|chartered accountant)[^.!?\n]{0,200}(?:wrong|messed up|incorrect|mistake|charged|fee|expensive|refused|won't)[^.!?\n]*[.!?])", re.IGNORECASE),
        re.compile(r"([^.!?\n]{20,300}(?:filed wrong|wrong itr|incorrect filing)[^.!?\n]*[.!?])", re.IGNORECASE),
    ],
    "notice_received": [
        re.compile(r"([^.!?\n]{20,300}(?:got|received|came)[^.!?\n]{0,100}(?:139\(9\)|143\(1\)|notice|demand|defective|intimation)[^.!?\n]*[.!?])", re.IGNORECASE),
    ],
    "deadline_anxiety": [
        re.compile(r"([^.!?\n]{20,300}(?:deadline|due date|last date|missed|extension|31st july|31st aug|30th sep)[^.!?\n]{0,150}(?:itr|filing|audit|fno|f&o)[^.!?\n]*[.!?])", re.IGNORECASE),
    ],
    "knowledge_gap": [
        re.compile(r"([^.!?\n]{20,300}(?:confused|don't understand|no idea|can someone explain|please help)[^.!?\n]{0,150}(?:f&o|fno|turnover|44ab|44ad|itr-3|audit|carry forward)[^.!?\n]*[.!?])", re.IGNORECASE),
    ],
    "financial_loss": [
        re.compile(r"([^.!?\n]{20,300}(?:lost|forfeit|couldn't claim|paid extra|extra tax)[^.!?\n]{0,150}(?:carry forward|loss|deduction|refund)[^.!?\n]*[.!?])", re.IGNORECASE),
    ],
}


@app.command()
def extract(
    limit: int = typer.Option(0),
    source_type: Optional[str] = typer.Option(None),
):
    """Extract pain quotes from community sources."""
    setup_logging("pain_extractor")
    init_db()

    q = """
        SELECT id, source_type, domain, url, publish_date, cleaned_markdown
        FROM sources
        WHERE scrape_status = 'success'
    """
    params: list = []
    if source_type:
        q += " AND source_type = ?"
        params.append(source_type)
    if limit > 0:
        q += f" LIMIT {limit}"

    with db_conn() as conn:
        conn.execute("DELETE FROM pain_quotes")
        sources = conn.execute(q, params).fetchall()

    logger.info(f"Mining pain quotes from {len(sources)} sources")

    total_quotes = 0
    for i, src in enumerate(sources):
        if not is_community_demand_source(src["source_type"], src["domain"]):
            continue
        text = src["cleaned_markdown"] or ""
        if not text:
            continue
        for category, patterns in PAIN_PATTERNS.items():
            for pattern in patterns:
                for match in pattern.findall(text):
                    quote = match.strip()
                    if 30 <= len(quote) <= 500:
                        with db_conn() as conn:
                            conn.execute(
                                """
                                INSERT INTO pain_quotes
                                    (source_id, quote_text, pain_category, sentiment_score)
                                VALUES (?, ?, ?, ?)
                                """,
                                (src["id"], quote, category, -0.7),
                            )
                        total_quotes += 1

        if (i + 1) % 200 == 0:
            logger.info(f"  Processed {i+1} sources, {total_quotes} quotes extracted")

    logger.info(f"Total pain quotes extracted: {total_quotes}")


@app.command()
def report(
    category: Optional[str] = typer.Option(None),
    top_n: int = typer.Option(100),
):
    """Generate pain_quotes.md grouped by category."""
    init_db()
    where = ""
    params: list = []
    if category:
        where = "WHERE p.pain_category = ?"
        params.append(category)

    with db_conn() as conn:
        rows = conn.execute(
            f"""
            SELECT p.pain_category, p.quote_text, s.url, s.source_type, s.publish_date
            FROM pain_quotes p
            JOIN sources s ON s.id = p.source_id
            {where}
            ORDER BY p.pain_category, s.publish_date DESC
            """,
            params,
        ).fetchall()

    by_cat = defaultdict(list)
    for r in rows:
        by_cat[r["pain_category"]].append(dict(r))

    out_path = OUTPUT_DIR / "pain_quotes.md"
    with open(out_path, "w") as f:
        f.write("# Verbatim Pain Quotes — For Ad Copy & Landing Pages\n\n")
        f.write(f"Generated: {datetime.utcnow().isoformat()}Z\n\n---\n\n")
        for cat, quotes in by_cat.items():
            f.write(f"## {cat.replace('_', ' ').title()} ({len(quotes)} quotes)\n\n")
            for q in quotes[:top_n]:
                f.write(f"> {q['quote_text']}\n")
                f.write(f">\n> — {q['source_type']} via {q['url']}\n\n")
    logger.info(f"Report written: {out_path}")


@app.command()
def stats():
    init_db()
    with db_conn() as conn:
        total = conn.execute("SELECT COUNT(*) c FROM pain_quotes").fetchone()["c"]
        by_cat = conn.execute(
            "SELECT pain_category, COUNT(*) c FROM pain_quotes GROUP BY pain_category ORDER BY c DESC"
        ).fetchall()
    print(f"Total pain quotes: {total}")
    for r in by_cat:
        print(f"  {r['pain_category']}: {r['c']}")


if __name__ == "__main__":
    app()
