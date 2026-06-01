"""
Telegram channel scraper.

Uses Telethon (official MTProto client). For each configured public channel:
  1. Connect with API_ID + API_HASH
  2. Iterate channel messages back N days
  3. Filter to messages containing tax-related keywords
  4. Persist text + media references

Note: requires phone-number-based login on first run (one-time).

Usage:
  python -m scrapers.telegram_pull           # all configured channels
  python -m scrapers.telegram_pull --channel @SensibullTraders
"""
from __future__ import annotations

import asyncio
import os
from datetime import datetime, timedelta, timezone
from typing import Optional

import typer
from loguru import logger

from scrapers.common import (
    CONFIG, db_conn, init_db, insert_entities, setup_logging, upsert_source,
)

app = typer.Typer(help="Telegram scraper")

SESSION_FILE = "data/.telegram_session"


def get_client():
    """Initialize Telethon client."""
    from telethon import TelegramClient

    api_id = os.getenv("TELEGRAM_API_ID")
    api_hash = os.getenv("TELEGRAM_API_HASH")
    if not (api_id and api_hash):
        raise SystemExit(
            "TELEGRAM_API_ID / TELEGRAM_API_HASH missing\n"
            "Get them at https://my.telegram.org → API development tools"
        )
    return TelegramClient(SESSION_FILE, int(api_id), api_hash)


def has_tax_keyword(text: str) -> bool:
    """Quick filter to skip non-tax messages."""
    if not text:
        return False
    keywords = CONFIG["telegram"]["keywords"]
    lower = text.lower()
    return any(k.lower() in lower for k in keywords)


async def scrape_channel(client, channel_name: str, days_back: int = 730) -> int:
    """Scrape one channel's history."""
    stored = 0
    cutoff = datetime.now(timezone.utc) - timedelta(days=days_back)

    try:
        entity = await client.get_entity(channel_name)
        logger.info(f"  Resolved {channel_name} → {entity.title}")

        async for msg in client.iter_messages(entity, offset_date=None):
            if msg.date < cutoff:
                break
            text = msg.message or ""
            if not has_tax_keyword(text):
                continue
            if len(text) < 30:  # skip trivial
                continue

            url = f"https://t.me/{channel_name.lstrip('@')}/{msg.id}"
            try:
                source_id = upsert_source(
                    source_type="telegram",
                    url=url,
                    title=text[:200],
                    author=channel_name,
                    publish_date=msg.date,
                    cleaned_markdown=text,
                    engagement_score=getattr(msg, "views", 0) or 0,
                    metadata={
                        "channel": channel_name,
                        "views": getattr(msg, "views", 0),
                        "forwards": getattr(msg, "forwards", 0),
                    },
                )
                insert_entities(source_id, text)
                stored += 1
            except Exception as e:
                logger.debug(f"    Store failed: {e}")
                continue

            if stored % 50 == 0 and stored > 0:
                logger.info(f"    {stored} messages stored")

    except Exception as e:
        logger.error(f"Channel {channel_name} failed: {e}")

    return stored


@app.command()
def pull(
    channel: Optional[str] = typer.Option(None, help="Single channel"),
    days_back: int = typer.Option(730, help="How far back to scrape"),
):
    """Scrape configured Telegram channels."""
    setup_logging("telegram_pull")
    init_db()

    client = get_client()
    channels = [channel] if channel else CONFIG["telegram"]["channels"]

    async def run():
        await client.start()  # will prompt for phone+code on first run
        logger.info(f"Connected as: {(await client.get_me()).username}")
        total = 0
        for ch in channels:
            logger.info(f"\n=== {ch} ===")
            n = await scrape_channel(client, ch, days_back=days_back)
            logger.info(f"  Total: {n}")
            total += n
        logger.info(f"\nGrand total: {total} messages")
        await client.disconnect()

    asyncio.run(run())


@app.command()
def stats():
    init_db()
    with db_conn() as conn:
        total = conn.execute(
            "SELECT COUNT(*) c FROM sources WHERE source_type='telegram'"
        ).fetchone()["c"]
        by_ch = conn.execute(
            "SELECT author, COUNT(*) c FROM sources WHERE source_type='telegram' "
            "GROUP BY author ORDER BY c DESC"
        ).fetchall()
    print(f"Total Telegram messages: {total}")
    for r in by_ch:
        print(f"  {r['author']}: {r['c']}")


if __name__ == "__main__":
    app()
