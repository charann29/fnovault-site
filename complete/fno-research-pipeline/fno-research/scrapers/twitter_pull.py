"""
Twitter/X harvester.

Two backends:
  1. Official API v2 (Bearer Token, $200/month Basic tier) — preferred
  2. nitter.net scraping fallback — free but unreliable, instances die often

For each (query OR handle) in config:
  - Pull tweets matching criteria (engagement, date)
  - Capture text, engagement metrics, replies

Usage:
  python -m scrapers.twitter_pull search    # search queries
  python -m scrapers.twitter_pull handles   # pull from handles
  python -m scrapers.twitter_pull --backend nitter   # use free fallback
"""
from __future__ import annotations

import asyncio
import json
import os
import time
from datetime import datetime
from typing import Optional
from urllib.parse import quote_plus

import typer
from loguru import logger

from scrapers.common import (
    CONFIG, db_conn, fetch_url, init_db, insert_entities,
    setup_logging, upsert_source,
)

app = typer.Typer(help="Twitter/X harvester")


# --------------------------------------------------------------------------
# Official API v2 backend
# --------------------------------------------------------------------------

def get_twitter_client():
    """Init tweepy client for API v2."""
    import tweepy

    token = os.getenv("TWITTER_BEARER_TOKEN")
    if not token:
        return None
    return tweepy.Client(bearer_token=token, wait_on_rate_limit=True)


def store_tweet(tweet, query_or_handle: str, source: str = "search") -> Optional[int]:
    """Persist a tweet to DB."""
    try:
        tweet_id = str(tweet.id)
        url = f"https://twitter.com/i/web/status/{tweet_id}"
        text = tweet.text or ""
        author = getattr(tweet, "author_id", "")
        created = tweet.created_at if isinstance(tweet.created_at, datetime) else datetime.utcnow()
        metrics = getattr(tweet, "public_metrics", {}) or {}

        source_id = upsert_source(
            source_type="twitter",
            url=url,
            title=text[:200],
            author=str(author),
            publish_date=created,
            cleaned_markdown=text,
            engagement_score=metrics.get("like_count", 0) + metrics.get("retweet_count", 0),
            metadata={
                "query_or_handle": query_or_handle,
                "metrics": metrics,
                "source": source,
            },
        )

        with db_conn() as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO twitter_posts
                    (source_id, tweet_id, handle, like_count, retweet_count,
                     reply_count, is_thread, thread_id, replies)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    source_id, tweet_id,
                    str(author),
                    metrics.get("like_count", 0),
                    metrics.get("retweet_count", 0),
                    metrics.get("reply_count", 0),
                    False,
                    None,
                    "[]",
                ),
            )

        insert_entities(source_id, text)
        return source_id
    except Exception as e:
        logger.error(f"Store tweet failed: {e}")
        return None


def api_search(client, query: str, max_results: int = 100, min_likes: int = 3):
    """Use API v2 recent search (last 7 days on Basic tier; full archive on Pro)."""
    if not client:
        return 0
    import tweepy

    stored = 0
    q = f"{query} lang:en -is:retweet min_faves:{min_likes}"
    try:
        paginator = tweepy.Paginator(
            client.search_recent_tweets,
            query=q,
            tweet_fields=["created_at", "public_metrics", "author_id", "lang", "conversation_id"],
            max_results=100,
        )
        for tweet in paginator.flatten(limit=max_results):
            if store_tweet(tweet, query):
                stored += 1
    except Exception as e:
        logger.error(f"API search failed for '{query}': {e}")
    return stored


def api_handle_timeline(client, handle: str, max_results: int = 1000) -> int:
    """Pull recent tweets from a handle."""
    if not client:
        return 0
    import tweepy

    stored = 0
    try:
        user = client.get_user(username=handle)
        if not user.data:
            logger.warning(f"Handle @{handle} not found")
            return 0
        uid = user.data.id

        paginator = tweepy.Paginator(
            client.get_users_tweets,
            id=uid,
            tweet_fields=["created_at", "public_metrics", "author_id", "lang"],
            max_results=100,
            exclude=["retweets", "replies"],
        )
        for tweet in paginator.flatten(limit=max_results):
            if store_tweet(tweet, handle, source="handle"):
                stored += 1
    except Exception as e:
        logger.error(f"Handle @{handle} failed: {e}")
    return stored


# --------------------------------------------------------------------------
# Nitter fallback (free)
# --------------------------------------------------------------------------

# Working nitter instances rotate; check status.d420.de or unofficial.nitter.it
NITTER_INSTANCES = [
    "https://nitter.poast.org",
    "https://nitter.privacydev.net",
    "https://nitter.cz",
    "https://nitter.unixfox.eu",
]


async def nitter_search(query: str, max_pages: int = 5) -> list[dict]:
    """Scrape nitter search. Best-effort — instances are flaky."""
    from bs4 import BeautifulSoup

    results = []
    for instance in NITTER_INSTANCES:
        try:
            url = f"{instance}/search?f=tweets&q={quote_plus(query)}"
            status, html, _ = await fetch_url(url, timeout=20)
            if status != 200:
                continue
            soup = BeautifulSoup(html, "lxml")
            for tweet in soup.select(".timeline-item"):
                try:
                    user = tweet.select_one(".username")
                    text = tweet.select_one(".tweet-content")
                    date = tweet.select_one(".tweet-date a")
                    likes = tweet.select_one(".icon-heart")
                    rts = tweet.select_one(".icon-retweet")
                    link = tweet.select_one(".tweet-link")
                    if not text:
                        continue
                    results.append({
                        "handle": user.get_text(strip=True) if user else "",
                        "text": text.get_text(" ", strip=True),
                        "date": date.get("title") if date else None,
                        "likes": _parse_int(likes.parent.get_text(strip=True)) if likes else 0,
                        "retweets": _parse_int(rts.parent.get_text(strip=True)) if rts else 0,
                        "url": instance + link["href"] if link else "",
                    })
                except Exception:
                    continue
            if results:
                logger.info(f"  nitter@{instance}: {len(results)} tweets")
                return results
        except Exception as e:
            logger.debug(f"  nitter@{instance} failed: {e}")
            continue
    return results


def _parse_int(text: str) -> int:
    try:
        text = text.strip().replace(",", "")
        if text.endswith("K"):
            return int(float(text[:-1]) * 1000)
        if text.endswith("M"):
            return int(float(text[:-1]) * 1_000_000)
        return int(text) if text.isdigit() else 0
    except Exception:
        return 0


def store_nitter_tweet(t: dict, query: str) -> Optional[int]:
    """Persist a nitter-scraped tweet."""
    if not t.get("url"):
        return None
    try:
        created = None
        if t.get("date"):
            try:
                from dateutil.parser import parse
                created = parse(t["date"])
            except Exception:
                created = datetime.utcnow()
        source_id = upsert_source(
            source_type="twitter",
            url=t["url"],
            title=t["text"][:200],
            author=t["handle"],
            publish_date=created,
            cleaned_markdown=t["text"],
            engagement_score=t.get("likes", 0) + t.get("retweets", 0),
            metadata={"query": query, "backend": "nitter"},
        )
        insert_entities(source_id, t["text"])
        return source_id
    except Exception as e:
        logger.error(f"Store nitter tweet failed: {e}")
        return None


# --------------------------------------------------------------------------
# Commands
# --------------------------------------------------------------------------

@app.command()
def search(
    backend: str = typer.Option("auto", help="auto, api, nitter"),
    limit_per_query: int = typer.Option(200, help="Max tweets per query"),
    min_likes: int = typer.Option(3, help="Min like count filter"),
):
    """Search for tweets matching configured queries."""
    setup_logging("twitter_search")
    init_db()

    if backend == "auto":
        client = get_twitter_client()
        backend = "api" if client else "nitter"
    else:
        client = get_twitter_client() if backend == "api" else None

    queries = CONFIG["twitter"]["search_queries"]
    logger.info(f"Searching Twitter ({backend}) for {len(queries)} queries")
    total = 0

    for q in queries:
        logger.info(f"  Query: {q}")
        if backend == "api":
            n = api_search(client, q, max_results=limit_per_query, min_likes=min_likes)
        else:
            tweets = asyncio.run(nitter_search(q))
            n = sum(1 for t in tweets if store_nitter_tweet(t, q))
        logger.info(f"    Stored: {n}")
        total += n
        time.sleep(2)

    logger.info(f"\nTotal: {total} tweets")


@app.command()
def handles(
    backend: str = typer.Option("auto"),
    limit_per_handle: int = typer.Option(500),
):
    """Pull timelines from configured handles."""
    setup_logging("twitter_handles")
    init_db()

    if backend == "auto":
        client = get_twitter_client()
        backend = "api" if client else "nitter"
    else:
        client = get_twitter_client() if backend == "api" else None

    handles_list = CONFIG["twitter"]["follow_handles"]
    total = 0
    for h in handles_list:
        logger.info(f"  @{h}")
        if backend == "api":
            n = api_handle_timeline(client, h, max_results=limit_per_handle)
        else:
            tweets = asyncio.run(nitter_search(f"from:{h}"))
            n = sum(1 for t in tweets if store_nitter_tweet(t, h))
        logger.info(f"    Stored: {n}")
        total += n
        time.sleep(2)
    logger.info(f"\nTotal: {total} tweets")


@app.command()
def stats():
    init_db()
    with db_conn() as conn:
        total = conn.execute("SELECT COUNT(*) c FROM twitter_posts").fetchone()["c"]
        top_handles = conn.execute(
            "SELECT handle, COUNT(*) c, SUM(like_count) likes "
            "FROM twitter_posts GROUP BY handle ORDER BY likes DESC LIMIT 20"
        ).fetchall()
    print(f"Total tweets: {total}")
    print("\nTop handles by total likes:")
    for r in top_handles:
        print(f"  @{r['handle']}: {r['c']} tweets, {r['likes']:,} likes")


if __name__ == "__main__":
    app()
