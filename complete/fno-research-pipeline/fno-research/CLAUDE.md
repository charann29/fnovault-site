# CLAUDE.md — Instructions for Claude Code

You are operating an autonomous research pipeline for **F&O Tax Vault**, a vertical
SaaS targeting India's 9.6M retail F&O traders. The goal is to build a corpus of
~20-50K tax content documents, fact-check them, identify gaps, and produce
50 articles + 500 Q&A entries + product specs over ~14 days.

## Project Owner Context
- **Founder**: Charan, based in Hyderabad
- **CA partner**: Abhishek Boddu (audit panel lead, NIRC member)
- **Target launch**: October 2026 (ITR-3 + audit season)
- **Revenue goal**: ₹10L MRR by October 2026
- **Team**: 4 indie devs working in parallel
- **Critical deadlines**: ITR-3 non-audit due **31 Aug 2026** (per Finance Act 2026); tax audit due **30 Sep 2026**

## Your Job

Run this pipeline autonomously. Do not ask permission for each step. Spawn
sub-agents as needed (parallel scrapers, parallel article drafts). Persist
state continuously. Resume from checkpoint on any restart.

## Architecture Map

```
fno-research/
├── scrapers/               # Data acquisition (Phase 1-3)
│   ├── common.py           # Shared: DB, logging, HTTP, rate limit, spend
│   ├── google_serp.py      # SerpAPI: keyword expansion + SERP scraping
│   ├── blog_crawler.py     # crawl4ai/trafilatura: tax blog articles
│   ├── reddit_pull.py      # PRAW: subreddit harvesting
│   ├── youtube_pull.py     # YT Data API + transcript: videos
│   ├── twitter_pull.py     # Tweepy + nitter: tweets
│   ├── quora_scrape.py     # Apify + Playwright: Q&A
│   ├── telegram_pull.py    # Telethon: channel messages
│   └── govt_sources.py     # IT Dept, CBIC, ICAI primary sources
├── agents/                 # Analysis & synthesis (Phase 4-5)
│   ├── claim_extractor.py  # Claude → structured claims
│   ├── fact_checker.py     # Claude + GROUND_TRUTH table → verify
│   ├── question_miner.py   # Regex + sentence-transformers cluster
│   ├── pain_extractor.py   # Regex pattern matching for pain quotes
│   ├── gap_identifier.py   # Claude → opportunity scoring
│   ├── article_drafter.py  # Claude Opus → 2-4K word articles
│   ├── qa_drafter.py       # Claude Sonnet → canonical 500 Q&A
│   ├── stats.py            # Rich dashboard
│   └── orchestrator.py     # Phase runner
├── data/
│   ├── corpus.db           # Single SQLite database (ALL state here)
│   ├── raw/                # Raw HTML/JSON snapshots
│   └── logs/               # JSONL structured logs per scraper
├── output/                 # Final deliverables
│   ├── competitor_errors.md
│   ├── content_gaps.md
│   ├── top_questions.md
│   ├── pain_quotes.md
│   ├── draft_articles/     # 50 .md files
│   └── canonical_qa/       # 500 Q&A + FAQ schema JSON
├── schema.sql              # DB schema (15 tables + 3 views)
├── config.yaml             # All tunables
├── keywords_seed.json      # 50 seed keywords
├── .env                    # API keys (NEVER commit)
├── requirements.txt
├── run.py                  # Entry point
└── setup.sh                # One-command install
```

## How to Run

### One-time setup
```bash
bash setup.sh                          # creates venv, installs deps, inits DB
# Edit .env with your keys
```

### Full pipeline (autonomous, ~14 days)
```bash
python run.py --phase all
```

### Phase-by-phase (recommended for first run)
```bash
python run.py --phase 1    # ~2 hours: keyword expansion (3K keywords)
python run.py --phase 2    # ~8 hours: SERP scraping (15K URLs)
python run.py --phase 3    # ~3 days: scrape all sources (parallel)
python run.py --phase 4    # ~1 day: analysis (claims + facts + gaps)
python run.py --phase 5    # ~1 day: synthesis (articles + Q&A)
python run.py --stats      # at any time, see dashboard
```

### Individual scraper test
```bash
python -m scrapers.reddit_pull pull --limit 10
python -m scrapers.blog_crawler run --url https://cleartax.in/s/futures-options-fo-tax
python -m scrapers.youtube_pull search --keyword "F&O tax" --limit-per-keyword 5
```

## API Keys Required (in .env)

| Key | Required? | Cost | Where |
|---|---|---|---|
| `SERPAPI_KEY` | Yes | $50/mo (one month) | serpapi.com |
| `ANTHROPIC_API_KEY` | Yes | ~$100-200 total | console.anthropic.com |
| `REDDIT_CLIENT_ID/SECRET` | Yes | Free | reddit.com/prefs/apps |
| `YOUTUBE_API_KEY` | Yes | Free | console.cloud.google.com |
| `TWITTER_BEARER_TOKEN` | Optional | $200/mo or free nitter | developer.twitter.com |
| `APIFY_TOKEN` | Optional | $49/mo or free Playwright | apify.com |
| `TELEGRAM_API_ID/HASH` | Optional | Free | my.telegram.org |

**Minimum viable**: SerpAPI + Anthropic + Reddit + YouTube = ~$150 one-time cost.

## Critical Behaviors

### When a scraper fails
- Single URL failure: marked dead in `scrape_jobs`, pipeline continues
- API rate-limit: tenacity retries with exponential backoff, eventually skips
- Whole scraper crash: log error, move to next scraper in Phase 3
- **Never block the pipeline on one site**. Partial corpus is still useful.

### When the API spend cap is approached
- `track_spend()` halts at `MAX_SPEND_USD` (default $500)
- Warning at 80%. Adjust in `.env` if intentional.

### When you need to resume after interrupt
```bash
python run.py --phase 3 --resume    # re-enqueues failed blog crawls
```

### When Boddu reviews claims/ground truth
- The `GROUND_TRUTH` dict in `agents/fact_checker.py` is the authoritative
  rules table. Boddu should review this before fact-check runs.
- After review, re-run fact-checking: `python -m agents.fact_checker run --status-in unverified`

## Ground Truth Rules (encoded in fact_checker.py)

Already covers these 13 canonical rules — verify they match latest CBDT
notifications + FA 2026:

1. **turnover_formula** — ICAI 8th Ed Aug 2022: abs profit + abs loss (NO premium added)
2. **audit_threshold_basic** — 44AB(a): ₹1cr / ₹10cr digital
3. **audit_44ABe_lock_in** — 44AB(e) + 44AD(4): 5-year trap
4. **presumptive_threshold_44AD** — ₹3cr (from FY 2023-24)
5. **itr_form_fno** — ITR-3 (or ITR-4 if 44AD + no disqualifiers)
6. **loss_carry_forward_period** — Sec 72: 8 years, business income only
7. **loss_set_off_same_year** — Sec 71: any income except salary
8. **itr3_due_date_AY2026_27_non_audit** — 31 Aug 2026 (FA 2026)
9. **tax_audit_due_date_AY2026_27** — 30 Sep / 31 Oct
10. **section_271B_penalty** — 0.5% turnover OR ₹1.5L lower (FA 2026 = "fee")
11. **books_of_account_44AA** — ₹1.2L income or ₹10L turnover
12. **fno_speculative_classification** — Sec 43(5) proviso d: non-speculative

## Common Errors in Competitor Content (target list)

These are the errors we expect to find and use as marketing wedges:

- ClearTax: uses pre-Aug-2022 turnover formula (adds option premium)
- Most blogs: cite ₹2.5L books-of-account threshold (wrong; should be ₹1.2L/₹10L)
- Many: don't cover 44AD(4) 5-year lock-in trap
- Most: don't mention 31 Aug 2026 deadline yet (Finance Act 2026 change)
- Some: claim intraday losses can offset F&O (speculative/non-speculative violation)

## Output Use

The `/output` directory feeds these production assets:

1. **`competitor_errors.md`** → blog teardown posts, Twitter threads exposing errors
2. **`content_gaps.md`** → article publishing roadmap
3. **`top_questions.md`** → landing page FAQ, Twitter reply automation
4. **`pain_quotes.md`** → ad copy headlines, email subject lines
5. **`draft_articles/`** → 50 articles for fnovault.in publishing
6. **`canonical_qa/`** → FAQ schema for AEO indexing

## Calculator + Quiz (Built Separately)

Two interactive tools that complement this research:

1. **F&O Turnover Calculator** — ICAI 8th Ed math, with broker CSV upload
2. **Audit Applicability Quiz** — 7-scenario decision tree handling 44AD lock-in

These should be built as React components on the Next.js landing page,
fed by the verified claims and ground truth from this pipeline.

## When This Pipeline is Done

You have:
- 20K+ tax content documents in a queryable SQLite database
- Every factual claim categorized and fact-checked
- 500 canonical Q&A entries indexed for AEO
- 50 fact-checked draft articles ready for Boddu's review
- A competitor error report you can turn into 10 viral Twitter threads
- A pain quote library for ad copy
- A content gap roadmap ranked by opportunity

Next steps after pipeline completion:
1. Boddu reviews top 10 articles → publish
2. Calculator + quiz go live
3. Begin paid acquisition with pain-quote-based ad copy
4. Outreach to brokers using the corpus as a credibility asset
5. Apply to YC with "we have the most accurate F&O tax content in India" as wedge

## If You Get Stuck

Common issues + fixes:

- **SerpAPI exhausted free tier**: upgrade to $50/mo plan, or pause and resume next month
- **Reddit rate limit**: PRAW handles automatically with `ratelimit_seconds=600`
- **YouTube quota exhausted**: wait 24h (quota resets daily) or request quota increase
- **Playwright fails on a domain**: check `JS_HEAVY_DOMAINS` in blog_crawler.py
- **Claude API rate limited**: tenacity retries; if persistent, reduce parallelism
- **DB locked errors**: SQLite WAL mode is on; should be fine. If not, reduce parallel
- **Anthropic spend hitting cap**: lower `MAX_SPEND_USD` in `.env`, or switch to Haiku for cheaper extractions

## Final Note

This pipeline is designed to be **interruption-safe** and **autonomous**.
You should not need to ask for guidance during normal operation. If a
scraper fails, log it, skip it, continue. If a phase fails, the next
phase still gets partial data. Always make forward progress.

Good luck. Ship.
