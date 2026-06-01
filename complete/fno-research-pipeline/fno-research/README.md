# F&O Tax Research Pipeline

Autonomous research system to build a comprehensive corpus of Indian F&O tax + ITR + audit content,
analyze it for errors and gaps, and produce fact-checked content + tool specs.

## Architecture

```
fno-research/
├── scrapers/           # Data acquisition layer
│   ├── common.py       # Shared utilities (rate limiting, DB, logging)
│   ├── google_serp.py  # Google SERP via SerpAPI (with autocomplete + PAA)
│   ├── blog_crawler.py # Crawls tax blog domains using crawl4ai
│   ├── reddit_pull.py  # PRAW-based Reddit harvester
│   ├── youtube_pull.py # YouTube Data API + transcript extraction
│   ├── twitter_pull.py # Twitter API v2 + nitter fallback
│   ├── quora_scrape.py # Playwright-based Quora scraper
│   ├── telegram_pull.py# Telethon-based channel scraper
│   └── govt_sources.py # Government primary source crawler
├── agents/             # Analysis & synthesis layer
│   ├── orchestrator.py # Master orchestrator
│   ├── keyword_expander.py
│   ├── claim_extractor.py
│   ├── fact_checker.py
│   ├── gap_identifier.py
│   └── article_drafter.py
├── data/
│   ├── raw/            # Raw scraped content
│   ├── processed/      # Cleaned markdown
│   ├── corpus.db       # SQLite database
│   └── logs/           # Structured JSON logs
├── output/             # Final deliverables
│   ├── canonical_qa/
│   ├── draft_articles/
│   ├── tool_specs/
│   └── reports/
├── config.yaml         # Configuration
├── .env.example        # API key template
├── requirements.txt    # Python dependencies
├── schema.sql          # SQLite schema
├── keywords_seed.json  # 50 seed keywords
└── run.py              # Main entry point
```

## Setup (10 minutes)

```bash
# 1. Install dependencies
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
playwright install chromium

# 2. Set up API keys
cp .env.example .env
# Edit .env with your keys (see below)

# 3. Initialize database
python -c "import sqlite3; sqlite3.connect('data/corpus.db').executescript(open('schema.sql').read())"

# 4. Run a single scraper (test)
python -m scrapers.reddit_pull --limit 50

# 5. Run the full pipeline
python run.py --phase all
```

## API Keys Required

| Service | Cost | Where to get | Required for |
|---|---|---|---|
| SerpAPI | $50/mo or free 100 searches | serpapi.com | Google SERP, autocomplete |
| Reddit | Free | reddit.com/prefs/apps | Reddit data |
| YouTube Data API | Free (10K units/day) | console.cloud.google.com | YouTube metadata |
| Twitter API | $200/mo (optional) | developer.twitter.com | Twitter data |
| Apify | $49/mo (optional) | apify.com | Quora, Instagram |
| Anthropic API | ~$100-200 for project | console.anthropic.com | Analysis + drafting |
| Telegram | Free | my.telegram.org | Channel data |

**Minimum viable cost: $50 SerpAPI + ~$100 Anthropic = $150 total**

## Phases

| Phase | Days | What it does |
|---|---|---|
| 1 | Day 1 | Expand 50 seeds → ~3,000 keywords |
| 2 | Day 2 | SERP scrape → ~15,000 unique URLs |
| 3 | Day 3-7 | Crawl blogs, YouTube, Reddit, Twitter, Quora, Telegram, govt |
| 4 | Day 8-10 | Extract claims, fact-check, find gaps |
| 5 | Day 11-13 | Draft articles, Q&A, tool specs |
| 6 | Day 14 | Final report |

## Resume from Checkpoint

Every scraper persists state. If interrupted, just rerun — it picks up where it stopped.

```bash
python run.py --phase 3 --resume
```

## Monitoring

```bash
# Live log tail
tail -f data/logs/*.jsonl | jq '.'

# Corpus stats
python -m agents.stats

# Progress dashboard (optional)
python -m agents.dashboard
```
