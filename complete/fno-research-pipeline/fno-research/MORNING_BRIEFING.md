# Morning Briefing — Full-Power Run

**Started:** 2026-05-29 01:47 AM
**PID file:** `data/logs/full-run.pid`
**Main log:** `data/logs/fullpower-run-20260529-014754.log`

## What Changed Tonight

### Models (best available)
- **Articles:** `gemini-3.1-pro-preview` (Gemini 3.1 Pro Preview — best reasoning model)
- **Q&A / claim extraction / fact-check / gaps:** `gemini-3.5-flash` (high throughput)
- Fallback alias `pro-2` → `gemini-2.5-pro` if 3.1 Pro hits quota

### Caps removed
- `generate_articles`: was 50 → **unlimited (corpus-driven)**
- `generate_qa_entries`: was 500 → **unlimited (corpus-driven)**
- `gap_identifier --top-n`: was 100 → **0 (all clusters)**
- `DEFAULT_MIN_TOPIC_SCORE`: was 15 → **5** (broader synthesis universe)
- `MAX_SPEND_USD`: was 10 → **500** (track_spend never blocks)
- `SERPAPI_MAX_SEARCHES`: 200 → **240** (free tier ceiling)

### Seed universe
- Was 50 → **90 keywords** (+40 strategic long-tail / edge-case / broker / scenario seeds)

### Keyword universe (live)
- Pre-tonight: 401
- After prior partial run: 791
- **Now: 2,392** (89 seed + 962 autocomplete + 541 paa + 800 related)

## Morning Verification

```bash
cd /Users/charan/Desktop/fnotax_audit/complete/fno-research-pipeline/fno-research

# Is it still running?
ps -p $(cat data/logs/full-run.pid) -o pid,etime,%cpu,rss

# Phase progress
tail -30 data/logs/fullpower-run-*.log
tail -20 data/logs/orchestrator.jsonl | python3 -c "import sys,json
for l in sys.stdin:
    r=json.loads(l).get('record',{})
    print(r.get('time',{}).get('repr','')[:19], r.get('message','')[:140])"

# Corpus stats
./venv/bin/python run.py --stats

# Output volume
ls output/draft_articles/ | wc -l
ls output/canonical_qa/ 2>/dev/null
```

## Next Actions Tomorrow

1. **Upgrade SerpAPI** to Developer ($75/mo, 5,000 searches) at
   `https://serpapi.com/manage-account` → set `SERPAPI_MAX_SEARCHES=4500` → rerun phases 1,2.
2. **Add Reddit creds** at `https://reddit.com/prefs/apps` → script app →
   set `REDDIT_CLIENT_ID/SECRET/USER_AGENT` in `.env` → flip `reddit.enabled: true` in config.yaml →
   `./venv/bin/python -m scrapers.reddit_pull pull` → rerun phases 4,5.
3. **Plug output into Astro site** at `/Users/charan/Desktop/fnotax_audit/fnovault-site/`:
   - `output/draft_articles/*.md` → Astro hub spoke pages
   - `output/canonical_qa/faq_schema.json` → FAQ components
   - `output/competitor_errors.md` → comparison teardown pages
4. Build 4 calculator UIs (Astro islands).
5. Deploy `fnovault-site/` to Cloudflare Pages / Vercel.

## Rollback (if something is wrong)

```bash
# Backups timestamped 20260529-014517
cp data/corpus.db.before-fullpower-20260529-014517 data/corpus.db
rm -rf output && cp -r output.before-fullpower-20260529-014517 output
```

---

## Corpus Evidence Snapshot (03:04, mid-run)

Full report: `fnovault-site/public/research/corpus_evidence.md`

**Validation of business thesis (sources mentioning each pain pattern):**

| Pain Pattern | Sources | Whitespace? |
|---|---|---|
| Tax Audit F&O confusion | 160 | Covered (ClearTax, Quicko, TaxGuru) |
| Loss Carry-Forward | 161 | Covered |
| ITR-3 Confusion | 126 | Covered |
| F&O Turnover Calculation | 68 | Covered |
| 44AD F&O Trap | 58 | Partially covered |
| **Defective Return 139(9)** | **6** | **WHITESPACE** |
| **AIS vs Broker Mismatch** | **4** | **WHITESPACE** |
| **Multi-Broker Consolidation** | **4** | **WHITESPACE** |

**Strategic confirmation:** the three differentiators we picked (Multi-Broker Consolidation, AIS Recon, Defective Return Prevention) are exactly the topics existing players have ignored. 4-6 mentions in 495 sources = real moat.

**Audience confirmation:** trader questions in corpus are overwhelmingly Hinglish/transactional ("kya CA mujhse...", "fno loss hua...", "new regime me loss carry forward hota ha?"). Build for that voice, not formal English tax-speak.

**Pipeline status at snapshot:** PID 36391 still in Phase 1 keyword expansion (~300/1108 seeds), SerpAPI 429-throttled, falling to Bing/DDG. Sources count 495 likely to grow to 800-1200 by morning before Phase 5 articles begin.

