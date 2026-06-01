"""
Reddit harvester.

For each (subreddit, keyword) pair in config, pull all posts containing the
keyword. For each post: capture body, top N comments, scores, awards.

Uses PRAW (official Reddit API wrapper). Free, generous rate limits.

Usage:
  python -m scrapers.reddit_pull              # full pull
  python -m scrapers.reddit_pull --limit 50   # test
  python -m scrapers.reddit_pull --subreddit IndiaTax
"""
from __future__ import annotations

import json
import os
import time
from datetime import datetime, timezone
from typing import Optional

import typer
from loguru import logger

from scrapers.common import (
    CONFIG, db_conn, init_db, insert_entities, setup_logging, upsert_source,
)

app = typer.Typer(help="Reddit harvester")


def get_reddit():
    """Initialize PRAW client."""
    import praw

    client_id = os.getenv("REDDIT_CLIENT_ID")
    client_secret = os.getenv("REDDIT_CLIENT_SECRET")
    user_agent = os.getenv("REDDIT_USER_AGENT", "fno-research-bot:v1.0")
    if not (client_id and client_secret):
        raise SystemExit(
            "REDDIT_CLIENT_ID / REDDIT_CLIENT_SECRET missing in .env\n"
            "Create app at https://www.reddit.com/prefs/apps (script type)"
        )
    return praw.Reddit(
        client_id=client_id,
        client_secret=client_secret,
        user_agent=user_agent,
        ratelimit_seconds=600,
    )


def store_post(submission, subreddit: str) -> Optional[int]:
    """Persist a Reddit submission + top comments. Returns source id."""
    try:
        url = f"https://reddit.com{submission.permalink}"
        title = submission.title or ""
        body = submission.selftext or ""
        author = str(submission.author) if submission.author else "[deleted]"
        publish_date = datetime.fromtimestamp(submission.created_utc, tz=timezone.utc)

        # Fetch top comments (limit to keep API calls reasonable)
        submission.comments.replace_more(limit=0)  # don't expand "load more"
        max_comments = CONFIG["reddit"]["max_comments_per_post"]
        top_comments = []
        for c in submission.comments.list()[:max_comments]:
            try:
                top_comments.append({
                    "author": str(c.author) if c.author else "[deleted]",
                    "body": c.body or "",
                    "score": c.score,
                    "created": datetime.fromtimestamp(c.created_utc, tz=timezone.utc).isoformat(),
                })
            except Exception:
                continue

        # Build combined text for entity extraction
        combined = f"# {title}\n\n{body}\n\n" + "\n\n".join(
            f"**Comment by {c['author']} (score {c['score']})**: {c['body']}"
            for c in top_comments
        )

        source_id = upsert_source(
            source_type="reddit",
            url=url,
            title=title,
            author=author,
            publish_date=publish_date,
            cleaned_markdown=combined,
            engagement_score=submission.score + submission.num_comments,
            metadata={
                "subreddit": subreddit,
                "score": submission.score,
                "num_comments": submission.num_comments,
                "upvote_ratio": getattr(submission, "upvote_ratio", None),
                "flair": getattr(submission, "link_flair_text", None),
                "is_self": submission.is_self,
            },
        )

        # Persist reddit-specific data
        with db_conn() as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO reddit_posts
                    (source_id, reddit_id, subreddit, flair, score, num_comments,
                     upvote_ratio, is_self_post, top_comments)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    source_id,
                    submission.id,
                    subreddit,
                    getattr(submission, "link_flair_text", None),
                    submission.score,
                    submission.num_comments,
                    getattr(submission, "upvote_ratio", None),
                    submission.is_self,
                    json.dumps(top_comments),
                ),
            )

        insert_entities(source_id, combined)
        return source_id

    except Exception as e:
        logger.error(f"Failed to store {submission.id}: {e}")
        return None


def search_subreddit(reddit, subreddit_name: str, keyword: str, limit: int = 100) -> int:
    """Search a subreddit for posts matching keyword. Returns count stored."""
    logger.info(f"  Searching r/{subreddit_name} for '{keyword}' (limit={limit})")
    stored = 0
    try:
        sub = reddit.subreddit(subreddit_name)
        for submission in sub.search(keyword, limit=limit, sort="relevance", time_filter="all"):
            if store_post(submission, subreddit_name):
                stored += 1
            if stored % 20 == 0 and stored > 0:
                logger.info(f"    ...{stored} posts stored so far")
        return stored
    except Exception as e:
        logger.error(f"  Search failed: {e}")
        return stored


@app.command()
def pull(
    limit: int = typer.Option(0, help="Max posts per (sub, keyword) combo (0 = use config)"),
    subreddit: Optional[str] = typer.Option(None, help="Restrict to one subreddit"),
    keyword: Optional[str] = typer.Option(None, help="Restrict to one keyword"),
):
    """Pull Reddit posts matching configured keywords from configured subreddits."""
    setup_logging("reddit_pull")
    init_db()

    reddit = get_reddit()
    subreddits = [subreddit] if subreddit else CONFIG["reddit"]["subreddits"]
    keywords = [keyword] if keyword else CONFIG["reddit"]["keywords"]
    per_query_limit = limit if limit > 0 else 200

    logger.info(f"Pulling from {len(subreddits)} subreddits × {len(keywords)} keywords")
    total_stored = 0

    for sub in subreddits:
        logger.info(f"\n=== r/{sub} ===")
        for kw in keywords:
            n = search_subreddit(reddit, sub, kw, limit=per_query_limit)
            total_stored += n
            # Polite pause
            time.sleep(1)

    logger.info(f"\nTotal posts stored: {total_stored}")

    # Stats
    with db_conn() as conn:
        rows = conn.execute(
            "SELECT subreddit, COUNT(*) c FROM reddit_posts GROUP BY subreddit ORDER BY c DESC"
        ).fetchall()
    print("\nPosts per subreddit:")
    for r in rows:
        print(f"  r/{r['subreddit']}: {r['c']}")


@app.command()
def pull_top(
    subreddit: str = typer.Argument(..., help="Subreddit name"),
    limit: int = typer.Option(500, help="Top posts to pull"),
    time_filter: str = typer.Option("year", help="hour, day, week, month, year, all"),
):
    """Pull top posts from a subreddit (in addition to keyword search)."""
    setup_logging("reddit_top")
    init_db()
    reddit = get_reddit()
    stored = 0
    logger.info(f"Pulling top {limit} posts from r/{subreddit} ({time_filter})")
    for submission in reddit.subreddit(subreddit).top(time_filter=time_filter, limit=limit):
        if store_post(submission, subreddit):
            stored += 1
        if stored % 25 == 0:
            logger.info(f"  {stored} stored")
    logger.info(f"Total: {stored}")


@app.command()
def stats():
    """Show Reddit corpus stats."""
    init_db()
    with db_conn() as conn:
        total = conn.execute("SELECT COUNT(*) c FROM reddit_posts").fetchone()["c"]
        by_sub = conn.execute(
            "SELECT subreddit, COUNT(*) c, AVG(score) avg_score FROM reddit_posts GROUP BY subreddit ORDER BY c DESC"
        ).fetchall()
        engagement = conn.execute(
            "SELECT title, score, num_comments FROM reddit_posts "
            "JOIN sources ON sources.id = reddit_posts.source_id "
            "ORDER BY score DESC LIMIT 10"
        ).fetchall()
    print(f"Total Reddit posts: {total}")
    print("\nBy subreddit:")
    for r in by_sub:
        print(f"  r/{r['subreddit']}: {r['c']} posts, avg score {r['avg_score']:.1f}")
    print("\nTop 10 by score:")
    for r in engagement:
        print(f"  [{r['score']:>5}] {r['title'][:80]}")


if __name__ == "__main__":
    app()
