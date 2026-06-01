"""
Corpus Statistics Dashboard.

Prints a comprehensive overview of the pipeline state — useful for
monitoring during long runs.

Usage:
  python -m agents.stats
"""
from __future__ import annotations

import typer
from loguru import logger
from rich.console import Console
from rich.table import Table

from scrapers.common import db_conn, init_db

app = typer.Typer()
console = Console()


@app.command()
def show():
    """Print full corpus dashboard."""
    init_db()
    with db_conn() as conn:
        # Sources
        sources = conn.execute(
            """
            SELECT source_type, COUNT(*) c, SUM(word_count) words, AVG(word_count) avg_words
            FROM sources WHERE scrape_status = 'success'
            GROUP BY source_type ORDER BY c DESC
            """
        ).fetchall()
        total_sources = sum(r["c"] for r in sources)
        total_words = sum(r["words"] or 0 for r in sources)

        t = Table(title=f"Corpus: {total_sources:,} sources, {total_words:,} words")
        t.add_column("Source Type")
        t.add_column("Count", justify="right")
        t.add_column("Total Words", justify="right")
        t.add_column("Avg Words", justify="right")
        for r in sources:
            t.add_row(
                r["source_type"], f"{r['c']:,}",
                f"{r['words'] or 0:,}", f"{r['avg_words'] or 0:.0f}",
            )
        console.print(t)

        # Top domains
        domains = conn.execute(
            """
            SELECT domain, COUNT(*) c FROM sources
            WHERE source_type='blog' AND scrape_status='success'
            GROUP BY domain ORDER BY c DESC LIMIT 15
            """
        ).fetchall()
        t = Table(title="Top Blog Domains")
        t.add_column("Domain"); t.add_column("Articles", justify="right")
        for r in domains: t.add_row(r["domain"] or "?", f"{r['c']:,}")
        console.print(t)

        # Keywords
        kw_total = conn.execute("SELECT COUNT(*) c FROM keywords").fetchone()["c"]
        kw_scraped = conn.execute("SELECT COUNT(*) c FROM keywords WHERE serp_scraped=TRUE").fetchone()["c"]
        console.print(f"\n[bold]Keywords[/bold]: {kw_total:,} total, {kw_scraped:,} SERPs scraped")

        # Job queue
        jobs = conn.execute(
            "SELECT job_type, status, COUNT(*) c FROM scrape_jobs GROUP BY job_type, status"
        ).fetchall()
        if jobs:
            t = Table(title="Job Queue")
            t.add_column("Type"); t.add_column("Status"); t.add_column("Count", justify="right")
            for r in jobs: t.add_row(r["job_type"], r["status"], f"{r['c']:,}")
            console.print(t)

        # Claims
        claims = conn.execute(
            "SELECT verified_status, COUNT(*) c FROM claims GROUP BY verified_status"
        ).fetchall()
        if claims:
            t = Table(title="Claims (Fact-Check)")
            t.add_column("Status"); t.add_column("Count", justify="right")
            for r in claims: t.add_row(r["verified_status"], f"{r['c']:,}")
            console.print(t)

        # Questions
        q_total = conn.execute("SELECT COUNT(*) c FROM questions").fetchone()["c"]
        q_clustered = conn.execute(
            "SELECT COUNT(DISTINCT cluster_id) c FROM questions WHERE cluster_id IS NOT NULL"
        ).fetchone()["c"]
        console.print(f"\n[bold]Questions[/bold]: {q_total:,} raw, {q_clustered:,} unique clusters")

        # Pain quotes
        pain = conn.execute("SELECT COUNT(*) c FROM pain_quotes").fetchone()["c"]
        console.print(f"[bold]Pain Quotes[/bold]: {pain:,}")

        # Drafts
        drafts = conn.execute("SELECT COUNT(*) c FROM draft_articles").fetchone()["c"]
        qa = conn.execute("SELECT COUNT(*) c FROM canonical_qa").fetchone()["c"]
        console.print(f"[bold]Output[/bold]: {drafts:,} article drafts, {qa:,} canonical Q&A entries")

        # Spend
        spend = conn.execute(
            "SELECT api_service, SUM(cost_usd) total FROM api_spend GROUP BY api_service"
        ).fetchall()
        total_spend = sum(r["total"] or 0 for r in spend)
        if spend:
            t = Table(title=f"API Spend (${total_spend:.2f} total)")
            t.add_column("Service"); t.add_column("USD", justify="right")
            for r in spend: t.add_row(r["api_service"], f"${r['total'] or 0:.2f}")
            console.print(t)


if __name__ == "__main__":
    app()
