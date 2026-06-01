"""
Quora scraper using Playwright.

Quora has no public API. We use a headless browser to:
  1. Search for each configured query
  2. For each question result, navigate to the page
  3. Capture question + top N answers
  4. Persist to DB

Alternative: use Apify's Quora actor if APIFY_TOKEN is set.

Usage:
  python -m scrapers.quora_scrape                  # playwright default
  python -m scrapers.quora_scrape --backend apify  # if Apify token set
"""
from __future__ import annotations

import asyncio
import os
import time
from datetime import datetime
from typing import Optional

import typer
from loguru import logger

from scrapers.common import (
    CONFIG, db_conn, init_db, insert_entities, setup_logging, upsert_source,
)

app = typer.Typer(help="Quora scraper")


# --------------------------------------------------------------------------
# Apify backend (preferred, more reliable)
# --------------------------------------------------------------------------

def apify_quora_search(queries: list[str], max_answers: int = 5) -> int:
    """Use Apify's Quora actor. Recommended for production."""
    try:
        from apify_client import ApifyClient
    except ImportError:
        logger.error("apify-client not installed")
        return 0

    token = os.getenv("APIFY_TOKEN")
    if not token:
        logger.error("APIFY_TOKEN not set")
        return 0

    client = ApifyClient(token)
    actor_id = "epctex/quora-scraper"  # popular community actor

    run_input = {
        "startUrls": [
            {"url": f"https://www.quora.com/search?q={q.replace(' ', '+')}"}
            for q in queries
        ],
        "maxItems": len(queries) * 50,
        "maxAnswersPerQuestion": max_answers,
        "proxy": {"useApifyProxy": True, "apifyProxyGroups": ["RESIDENTIAL"]},
    }

    logger.info("Starting Apify Quora actor...")
    run = client.actor(actor_id).call(run_input=run_input)
    logger.info(f"Run completed: {run.get('id')}")

    stored = 0
    for item in client.dataset(run["defaultDatasetId"]).iterate_items():
        try:
            url = item.get("url") or item.get("questionUrl")
            question = item.get("question") or item.get("title")
            answers = item.get("answers", [])
            if not url or not question:
                continue
            combined = f"# {question}\n\n"
            for a in answers[:max_answers]:
                author = a.get("author", {}).get("name", "Anonymous")
                content = a.get("content") or a.get("text", "")
                upvotes = a.get("upvotes", 0)
                combined += f"\n## Answer by {author} ({upvotes} upvotes)\n{content}\n"
            source_id = upsert_source(
                source_type="quora",
                url=url,
                title=question,
                cleaned_markdown=combined,
                engagement_score=sum(a.get("upvotes", 0) for a in answers),
                metadata={"num_answers": len(answers)},
            )
            insert_entities(source_id, combined)
            stored += 1
        except Exception as e:
            logger.warning(f"Failed to store Quora item: {e}")

    return stored


# --------------------------------------------------------------------------
# Playwright backend (free, slower, more brittle)
# --------------------------------------------------------------------------

async def playwright_quora_search(queries: list[str], max_results_per_query: int = 20) -> int:
    """Scrape Quora via Playwright. Login-walled answers may not be visible."""
    try:
        from playwright.async_api import async_playwright
    except ImportError:
        logger.error("Playwright not installed")
        return 0

    stored = 0
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(
            user_agent=CONFIG["scraping"]["user_agents"][0],
            locale="en-IN",
            viewport={"width": 1280, "height": 800},
        )
        page = await context.new_page()

        for query in queries:
            logger.info(f"  Query: {query}")
            try:
                await page.goto(
                    f"https://www.quora.com/search?q={query.replace(' ', '+')}&type=question",
                    wait_until="domcontentloaded",
                    timeout=30000,
                )
                # Scroll to load more results
                for _ in range(3):
                    await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
                    await page.wait_for_timeout(2000)

                # Collect question links
                links = await page.eval_on_selector_all(
                    "a[href*='/']",
                    "els => els.map(e => e.href).filter(h => h.includes('quora.com/') && !h.includes('search') && !h.includes('profile') && !h.includes('topic'))",
                )
                unique_links = list(dict.fromkeys(links))[:max_results_per_query]
                logger.info(f"    Found {len(unique_links)} question links")

                for link in unique_links:
                    try:
                        await page.goto(link, wait_until="domcontentloaded", timeout=20000)
                        await page.wait_for_timeout(2000)

                        # Question text
                        question = await page.eval_on_selector(
                            "h1, .question_text",
                            "el => el.textContent",
                        )
                        # Answers (Quora's class names change; this is best-effort)
                        answers = await page.eval_on_selector_all(
                            ".q-text, .answer_text, [class*='Answer']",
                            "els => els.slice(0, 5).map(e => e.textContent).filter(t => t.length > 100)",
                        )

                        if not question or not answers:
                            continue

                        combined = f"# {question}\n\n"
                        for i, a in enumerate(answers):
                            combined += f"\n## Answer {i+1}\n{a}\n"

                        source_id = upsert_source(
                            source_type="quora",
                            url=link,
                            title=question[:200],
                            cleaned_markdown=combined,
                            metadata={"query": query, "num_answers": len(answers)},
                        )
                        insert_entities(source_id, combined)
                        stored += 1
                    except Exception as e:
                        logger.debug(f"    Failed {link}: {e}")
                        continue
                    await asyncio.sleep(2)
            except Exception as e:
                logger.error(f"Query '{query}' failed: {e}")
                continue

        await browser.close()
    return stored


@app.command()
def run(
    backend: str = typer.Option("auto", help="auto, apify, playwright"),
    max_per_query: int = typer.Option(20),
):
    """Scrape Quora."""
    setup_logging("quora_scrape")
    init_db()

    queries = CONFIG["quora"]["search_queries"]
    max_ans = CONFIG["quora"]["max_answers_per_question"]

    if backend == "auto":
        backend = "apify" if os.getenv("APIFY_TOKEN") else "playwright"

    logger.info(f"Backend: {backend}, {len(queries)} queries")

    if backend == "apify":
        n = apify_quora_search(queries, max_answers=max_ans)
    else:
        n = asyncio.run(playwright_quora_search(queries, max_results_per_query=max_per_query))

    logger.info(f"Stored {n} Q&A entries from Quora")


@app.command()
def stats():
    init_db()
    with db_conn() as conn:
        total = conn.execute(
            "SELECT COUNT(*) c FROM sources WHERE source_type='quora'"
        ).fetchone()["c"]
        avg_words = conn.execute(
            "SELECT AVG(word_count) w FROM sources WHERE source_type='quora'"
        ).fetchone()["w"]
    print(f"Total Quora Q&A: {total}, avg {avg_words:.0f} words")


if __name__ == "__main__":
    app()
