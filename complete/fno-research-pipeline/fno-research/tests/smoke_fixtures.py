"""Smoke-test fixtures: minimal, hardcoded inputs to exercise the full pipeline end-to-end.

Live-URL verification was done on 2026-05-27 (returned HTTP 200 with content).
The YouTube fixture uses search (not a fixed video ID) so it stays resilient
to videos being removed/private.
"""

# Single keyword (no SerpAPI expansion needed — google_serp.enabled=false stores seeds only)
SMOKE_KEYWORD = "f&o turnover calculation"

# Two verified-live F&O tax blog URLs (both 200 OK on 2026-05-27)
SMOKE_BLOG_URLS = [
    "https://cleartax.in/s/fo-trader-return-filing",
    "https://taxguru.in/income-tax/tax-audit-requirement-f-o-transactions.html",
]

# YouTube smoke test uses search (resilient to videos being taken down).
# yt-dlp ytsearch1: returns whatever's currently top-ranked for the query.
SMOKE_YOUTUBE_QUERY = "F&O tax audit India ITR-3"
SMOKE_YOUTUBE_LIMIT = 1
