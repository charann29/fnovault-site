"""
YouTube harvester — keyless via yt-dlp.

Two modes:
  1. By keyword: ytsearch{N}:{query} → top N videos
  2. By channel: https://www.youtube.com/@{handle}/videos → all videos

For each video: title, description, view count, transcript (auto-subs via
yt-dlp), top comments.

No API key required. Uses yt-dlp under the hood — same library that powers
youtube-dl. Polite 2-5s delays between video fetches.

Usage:
  python -m scrapers.youtube_pull search                # search all configured keywords
  python -m scrapers.youtube_pull search --keyword "f&o tax"
  python -m scrapers.youtube_pull channels              # pull configured channels
  python -m scrapers.youtube_pull transcripts           # backfill missing transcripts
  python -m scrapers.youtube_pull single --video-id kQjyDMR-Ix4
"""
from __future__ import annotations

import json
import random
import re
import time
from datetime import datetime
from typing import Optional

import typer
from loguru import logger

from scrapers.common import (
    CONFIG, db_conn, init_db, insert_entities, setup_logging,
    track_spend, upsert_source,
)

app = typer.Typer(help="YouTube harvester (yt-dlp, keyless)")


# ---------- yt-dlp helpers ----------

def _ydl_opts(extra: Optional[dict] = None) -> dict:
    """Base yt-dlp options: quiet, no download, English subs."""
    opts = {
        "quiet": True,
        "no_warnings": True,
        "skip_download": True,
        "extract_flat": False,
        "writesubtitles": False,
        "writeautomaticsub": False,
        "subtitleslangs": ["en", "en-IN", "hi"],
        "ignoreerrors": True,
        "geo_bypass": True,
        "extractor_args": {"youtube": {"player_client": ["android", "web"]}},
    }
    if extra:
        opts.update(extra)
    return opts


def _polite_sleep():
    time.sleep(random.uniform(2.0, 5.0))


def search_videos(query: str, max_results: int = 50) -> list[dict]:
    """Search YouTube via ytsearch — returns lightweight video metadata."""
    from yt_dlp import YoutubeDL

    results: list[dict] = []
    search_url = f"ytsearch{max_results}:{query}"
    opts = _ydl_opts({"extract_flat": True})

    try:
        with YoutubeDL(opts) as ydl:
            info = ydl.extract_info(search_url, download=False)
        track_spend("youtube", "search", 0, 0)
        for item in (info or {}).get("entries", []) or []:
            if not item:
                continue
            results.append({
                "video_id": item.get("id"),
                "title": item.get("title") or "",
                "channel_id": item.get("channel_id") or item.get("uploader_id") or "",
                "channel_name": item.get("channel") or item.get("uploader") or "",
                "publish_date": None,  # only available on per-video extract
                "description": "",
            })
    except Exception as e:
        logger.error(f"Search failed for '{query}': {e}")

    return [r for r in results if r["video_id"]]


def extract_full(video_id: str, want_comments: int = 20) -> Optional[dict]:
    """Single full extraction: metadata + auto-subs + comments."""
    from yt_dlp import YoutubeDL

    url = f"https://www.youtube.com/watch?v={video_id}"
    extra = {
        "writeautomaticsub": True,
        "writesubtitles": True,
    }
    if want_comments > 0:
        extra["getcomments"] = True
        extra["extractor_args"] = {
            "youtube": {
                "player_client": ["android", "web"],
                # yt-dlp expects a single-element max_comments list here.
                # The older 4-tuple form silently returned zero comments.
                "max_comments": [str(want_comments)],
                "comment_sort": ["top"],
            }
        }
    opts = _ydl_opts(extra)
    try:
        with YoutubeDL(opts) as ydl:
            info = ydl.extract_info(url, download=False)
        track_spend("youtube", "extract", 0, 0)
        return info
    except Exception as e:
        logger.warning(f"  extract failed {video_id}: {e}")
        return None


def _subs_to_text(info: dict) -> Optional[str]:
    """Pick best subtitle track from info dict and convert to plain text."""
    import urllib.request

    candidates = info.get("subtitles") or {}
    auto = info.get("automatic_captions") or {}
    # Preference: manual en → auto en-IN → auto en → manual hi → auto hi
    for source in (candidates, auto):
        for lang in ("en", "en-IN", "en-US", "hi"):
            tracks = source.get(lang)
            if not tracks:
                continue
            # Pick a json3 or vtt track
            track = None
            for t in tracks:
                if t.get("ext") in ("json3", "srv3", "vtt"):
                    track = t
                    break
            track = track or tracks[0]
            url = track.get("url")
            if not url:
                continue
            try:
                with urllib.request.urlopen(url, timeout=15) as resp:
                    raw = resp.read().decode("utf-8", errors="ignore")
                return _parse_subtitle_payload(raw, track.get("ext"))
            except Exception as e:
                logger.debug(f"  sub fetch failed ({lang}/{track.get('ext')}): {e}")
                continue
    return None


def _parse_subtitle_payload(raw: str, ext: Optional[str]) -> str:
    """Convert json3/vtt/srv3 payload to plain text."""
    if ext == "json3":
        try:
            data = json.loads(raw)
            lines = []
            for ev in data.get("events", []) or []:
                segs = ev.get("segs") or []
                text = "".join(s.get("utf8", "") for s in segs).strip()
                if text:
                    lines.append(text)
            return "\n".join(lines)
        except Exception:
            pass
    # VTT / SRT fallback: strip timestamps + cue numbers
    lines = []
    for line in raw.splitlines():
        line = line.strip()
        if not line or line.startswith("WEBVTT") or "-->" in line or line.isdigit():
            continue
        # Strip inline tags
        line = re.sub(r"<[^>]+>", "", line)
        lines.append(line)
    # Dedupe consecutive duplicates (auto-subs repeat rolling windows)
    out: list[str] = []
    for l in lines:
        if not out or out[-1] != l:
            out.append(l)
    return "\n".join(out)


def _extract_comments(info: dict, max_count: int) -> list[dict]:
    raw = info.get("comments") or []
    out = []
    for c in raw[:max_count]:
        out.append({
            "author": c.get("author") or "",
            "text": c.get("text") or "",
            "likes": int(c.get("like_count") or 0),
            "published": c.get("timestamp"),
        })
    return out


def get_transcript(video_id: str) -> Optional[str]:
    """Standalone transcript fetcher (for backfill command)."""
    info = extract_full(video_id, want_comments=0)
    if not info:
        return None
    return _subs_to_text(info)


# ---------- DB persistence ----------

def store_video(info: dict, transcript: Optional[str], comments: list[dict]) -> int:
    """Persist a video to DB from a yt-dlp info dict."""
    video_id = info.get("id")
    url = f"https://www.youtube.com/watch?v={video_id}"

    # Parse publish date (yt-dlp gives upload_date as YYYYMMDD)
    publish_date = None
    upload_date = info.get("upload_date")
    if upload_date and len(upload_date) == 8:
        try:
            publish_date = datetime.strptime(upload_date, "%Y%m%d")
        except Exception:
            publish_date = None

    title = info.get("title") or ""
    description = info.get("description") or ""
    channel_name = info.get("channel") or info.get("uploader") or ""
    channel_id = info.get("channel_id") or info.get("uploader_id") or ""
    view_count = int(info.get("view_count") or 0)
    like_count = int(info.get("like_count") or 0)
    comment_count = int(info.get("comment_count") or len(comments))
    duration_seconds = int(info.get("duration") or 0)
    tags = info.get("tags") or []

    parts = [
        f"# {title}",
        f"Channel: {channel_name}",
        f"\nDescription:\n{description}",
    ]
    if transcript:
        parts.append(f"\nTranscript:\n{transcript}")
    if comments:
        parts.append("\nTop Comments:")
        for c in comments[:15]:
            parts.append(f"- [{c['likes']} likes] {c['author']}: {c['text']}")
    combined = "\n\n".join(parts)

    source_id = upsert_source(
        source_type="youtube",
        url=url,
        title=title,
        author=channel_name,
        publish_date=publish_date,
        cleaned_markdown=combined,
        engagement_score=view_count,
        metadata={
            "channel_id": channel_id,
            "view_count": view_count,
            "like_count": like_count,
            "has_transcript": bool(transcript),
            "duration_seconds": duration_seconds,
        },
    )

    with db_conn() as conn:
        conn.execute(
            """
            INSERT OR REPLACE INTO youtube_videos
                (source_id, video_id, channel_id, channel_name, view_count, like_count,
                 comment_count, duration_seconds, transcript, top_comments, tags)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                source_id,
                video_id,
                channel_id,
                channel_name,
                view_count,
                like_count,
                comment_count,
                duration_seconds,
                transcript,
                json.dumps(comments),
                json.dumps(tags),
            ),
        )

    insert_entities(source_id, combined)
    return source_id


# ---------- Commands ----------

@app.command()
def search(
    limit_per_keyword: int = typer.Option(50, help="Max videos per keyword"),
    keyword: Optional[str] = typer.Option(None, help="Single keyword (test)"),
):
    """Search YouTube for all configured keywords (keyless via yt-dlp)."""
    setup_logging("youtube_search")
    init_db()

    keywords = [keyword] if keyword else CONFIG["youtube"]["search_keywords"]
    pull_transcripts = CONFIG["youtube"].get("pull_transcripts", True)
    pull_comments = CONFIG["youtube"].get("pull_top_comments", 20)

    total_stored = 0
    for kw in keywords:
        logger.info(f"\n=== Searching: {kw} ===")
        videos = search_videos(kw, max_results=limit_per_keyword)
        logger.info(f"  Found {len(videos)} videos")

        for v in videos:
            vid = v["video_id"]
            try:
                info = extract_full(vid, want_comments=pull_comments if pull_comments else 0)
                if not info:
                    continue
                transcript = _subs_to_text(info) if pull_transcripts else None
                comments = _extract_comments(info, pull_comments) if pull_comments else []
                store_video(info, transcript, comments)
                total_stored += 1
            except Exception as e:
                logger.warning(f"  Failed {vid}: {e}")
            _polite_sleep()

    logger.info(f"\nTotal videos stored: {total_stored}")


@app.command()
def channels():
    """Pull all videos from configured target channels via yt-dlp."""
    from yt_dlp import YoutubeDL

    setup_logging("youtube_channels")
    init_db()

    target_channels = CONFIG["youtube"].get("target_channels", [])
    pull_transcripts = CONFIG["youtube"].get("pull_transcripts", True)
    pull_comments = CONFIG["youtube"].get("pull_top_comments", 20)

    for handle in target_channels:
        handle = handle.lstrip("@")
        url = f"https://www.youtube.com/@{handle}/videos"
        logger.info(f"\n=== Channel: @{handle} ===")
        try:
            opts = _ydl_opts({"extract_flat": True, "playlistend": 200})
            with YoutubeDL(opts) as ydl:
                info = ydl.extract_info(url, download=False)
            entries = (info or {}).get("entries", []) or []
            video_ids = [e.get("id") for e in entries if e and e.get("id")]
            logger.info(f"  Channel has {len(video_ids)} videos")

            for vid in video_ids:
                try:
                    full = extract_full(vid, want_comments=pull_comments if pull_comments else 0)
                    if not full:
                        continue
                    transcript = _subs_to_text(full) if pull_transcripts else None
                    comments = _extract_comments(full, pull_comments) if pull_comments else []
                    store_video(full, transcript, comments)
                except Exception as e:
                    logger.warning(f"  Failed {vid}: {e}")
                _polite_sleep()
        except Exception as e:
            logger.error(f"Channel @{handle} failed: {e}")


@app.command()
def single(
    video_id: str = typer.Option(..., help="YouTube video ID"),
    pull_comments: int = typer.Option(20),
):
    """Pull a single video by ID (used by smoke test)."""
    setup_logging("youtube_single")
    init_db()
    info = extract_full(video_id, want_comments=pull_comments)
    if not info:
        raise SystemExit(f"Could not extract {video_id}")
    transcript = _subs_to_text(info)
    comments = _extract_comments(info, pull_comments)
    sid = store_video(info, transcript, comments)
    logger.info(f"Stored {video_id} as source_id={sid} (transcript={'yes' if transcript else 'no'}, comments={len(comments)})")


@app.command()
def transcripts():
    """Backfill transcripts for videos in DB without one."""
    setup_logging("youtube_transcripts")
    init_db()
    with db_conn() as conn:
        rows = conn.execute(
            "SELECT video_id FROM youtube_videos WHERE transcript IS NULL OR transcript = ''"
        ).fetchall()
    logger.info(f"{len(rows)} videos need transcripts")
    n = 0
    for r in rows:
        tr = get_transcript(r["video_id"])
        if tr:
            with db_conn() as conn:
                conn.execute(
                    "UPDATE youtube_videos SET transcript = ? WHERE video_id = ?",
                    (tr, r["video_id"]),
                )
            n += 1
        _polite_sleep()
    logger.info(f"Filled in {n} transcripts")


@app.command()
def stats():
    """Show YouTube corpus stats."""
    init_db()
    with db_conn() as conn:
        total = conn.execute("SELECT COUNT(*) c FROM youtube_videos").fetchone()["c"]
        with_tr = conn.execute(
            "SELECT COUNT(*) c FROM youtube_videos WHERE transcript IS NOT NULL AND transcript != ''"
        ).fetchone()["c"]
        by_ch = conn.execute(
            "SELECT channel_name, COUNT(*) c, SUM(view_count) v "
            "FROM youtube_videos GROUP BY channel_name ORDER BY v DESC LIMIT 20"
        ).fetchall()
    print(f"Total videos: {total} ({with_tr} with transcripts)")
    print("\nTop channels by total views:")
    for r in by_ch:
        print(f"  {r['channel_name']}: {r['c']} videos, {(r['v'] or 0):,} total views")


if __name__ == "__main__":
    app()
