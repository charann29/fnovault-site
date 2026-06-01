"""
Pipeline Orchestrator.

Runs the full research pipeline end-to-end across all phases. Each phase
can also be run independently via run.py --phase N.

Designed to be resumable: every step persists state to SQLite, so killing
and restarting just picks up where it stopped.

Phase 1: Keyword expansion (Day 1)
Phase 2: SERP scraping (Day 2)
Phase 3: Corpus building — all scrapers in parallel (Day 3-7)
Phase 4: Analysis — claims, questions, gaps, pain (Day 8-10)
Phase 5: Synthesis — articles, Q&A (Day 11-13)
Phase 6: Final report (Day 14)
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from loguru import logger

from scrapers.common import CONFIG, PROJECT_ROOT, init_db, setup_logging


def _enabled(section: str) -> bool:
    """Check if a scraper section is enabled in config (defaults to True)."""
    return CONFIG.get(section, {}).get("enabled", True)


def run_cmd(args: list[str], description: str = "") -> bool:
    """Run a CLI command and stream output. Returns True on success."""
    logger.info(f"=== {description or ' '.join(args)} ===")
    try:
        result = subprocess.run(
            [sys.executable, "-m"] + args,
            cwd=PROJECT_ROOT,
            check=False,
        )
        return result.returncode == 0
    except Exception as e:
        logger.error(f"Command failed: {e}")
        return False


def phase_1_keyword_expansion():
    """Expand 50 seeds → ~3,000 keywords via Google Autocomplete + PAA + Related."""
    logger.info("\n" + "=" * 70 + "\nPHASE 1: KEYWORD EXPANSION\n" + "=" * 70)
    return run_cmd(["scrapers.google_serp", "expand"], "Keyword expansion (depth=2)")


def phase_2_serp_scraping():
    """Scrape SERPs for every keyword. Populates serp_results + blog_crawl queue."""
    logger.info("\n" + "=" * 70 + "\nPHASE 2: SERP SCRAPING\n" + "=" * 70)
    return run_cmd(
        ["scrapers.google_serp", "scrape", "--parallel", "3"],
        "SERP scraping (3 parallel)",
    )


def phase_3_corpus_building():
    """Run all enabled scrapers in series."""
    logger.info("\n" + "=" * 70 + "\nPHASE 3: CORPUS BUILDING\n" + "=" * 70)
    candidates = [
        ("blog",      ["scrapers.blog_crawler", "run", "--parallel", "5"], "Blog crawler"),
        ("reddit",    ["scrapers.reddit_pull", "pull"], "Reddit harvester"),
        ("youtube",   ["scrapers.youtube_pull", "search"], "YouTube keyword search"),
        ("youtube",   ["scrapers.youtube_pull", "channels"], "YouTube channel sweep"),
        ("twitter",   ["scrapers.twitter_pull", "search"], "Twitter search"),
        ("twitter",   ["scrapers.twitter_pull", "handles"], "Twitter handles"),
        ("quora",     ["scrapers.quora_scrape", "run"], "Quora scraper"),
        ("govt",      ["scrapers.govt_sources", "crawl"], "Government sources"),
        ("govt",      ["scrapers.govt_sources", "icai-guidance"], "ICAI guidance docs"),
        ("telegram",  ["scrapers.telegram_pull", "pull"], "Telegram channels"),
    ]
    failed = []
    skipped = []
    for section, cmd, desc in candidates:
        # govt + blog + quora default to enabled (no API key needed)
        if section in ("reddit", "twitter", "telegram", "youtube") and not _enabled(section):
            logger.info(f"  ⊘ {desc} skipped ({section}.enabled=false)")
            skipped.append(desc)
            continue
        if not run_cmd(cmd, desc):
            logger.warning(f"  ⚠ {desc} failed — continuing with other scrapers")
            failed.append(desc)
    if failed:
        logger.warning(f"\nPhase 3 completed with {len(failed)} failures: {failed}")
    if skipped:
        logger.info(f"Phase 3 skipped {len(skipped)} disabled scrapers: {skipped}")
    return True  # don't abort — partial corpus is still useful


def phase_4_analysis():
    """Extract claims, fact-check, mine questions/pain, identify gaps."""
    logger.info("\n" + "=" * 70 + "\nPHASE 4: ANALYSIS\n" + "=" * 70)
    steps = [
        (["agents.claim_extractor", "run"], "Claim extraction"),
        (["agents.fact_checker", "run"], "Fact checking"),
        (["agents.fact_checker", "report"], "Competitor errors report"),
        (["agents.question_miner", "extract"], "Question extraction"),
        (["agents.question_miner", "cluster"], "Question clustering"),
        (["agents.question_miner", "report"], "Top questions report"),
        (["agents.pain_extractor", "extract"], "Pain quote extraction"),
        (["agents.pain_extractor", "report"], "Pain quotes report"),
        (["agents.gap_identifier", "run", "--top-n", "0"], "Content gap analysis (ALL clusters)"),
        (["agents.gap_identifier", "report"], "Content gaps report"),
    ]
    for cmd, desc in steps:
        if not run_cmd(cmd, desc):
            logger.warning(f"  ⚠ {desc} failed")
    return True


def phase_5_synthesis():
    """Draft articles + Q&A."""
    logger.info("\n" + "=" * 70 + "\nPHASE 5: SYNTHESIS\n" + "=" * 70)
    steps = [
        # --limit 0 = unlimited; corpus-driven volume (no artificial caps)
        (["agents.article_drafter", "run", "--limit", "0"], "Draft ALL eligible articles (corpus-driven)"),
        (["agents.article_drafter", "export"], "Export articles"),
        (["agents.qa_drafter", "run", "--limit", "0"], "Draft ALL eligible Q&A entries (corpus-driven)"),
        (["agents.qa_drafter", "export"], "Export Q&A"),
    ]
    for cmd, desc in steps:
        if not run_cmd(cmd, desc):
            logger.warning(f"  ⚠ {desc} failed")
    return True


def phase_6_final_report():
    """Print final dashboard."""
    logger.info("\n" + "=" * 70 + "\nPHASE 6: FINAL REPORT\n" + "=" * 70)
    return run_cmd(["agents.stats"], "Final corpus dashboard")


def run_all():
    setup_logging("orchestrator")
    init_db()
    phases = [
        phase_1_keyword_expansion,
        phase_2_serp_scraping,
        phase_3_corpus_building,
        phase_4_analysis,
        phase_5_synthesis,
        phase_6_final_report,
    ]
    for i, phase in enumerate(phases, 1):
        try:
            phase()
        except KeyboardInterrupt:
            logger.error(f"Interrupted during phase {i}. Resume with: python run.py --phase {i}")
            sys.exit(1)
        except Exception as e:
            logger.error(f"Phase {i} crashed: {e}")
            logger.info(f"Resume with: python run.py --phase {i}")
            sys.exit(1)
    logger.info("\n🎉 Pipeline complete. Outputs in /output/")


def run_smoke_test() -> int:
    """End-to-end smoke test on a minimal fixture set.

    Stops at first hard failure (no auto-debug), writes output/smoke_report.md
    with criteria table + sample outputs inline. Returns process exit code.
    """
    import os
    import time
    from pathlib import Path
    from tests import smoke_fixtures, smoke_assertions

    setup_logging("smoke_test")
    init_db()
    start = time.time()

    error_log = Path("data/logs/smoke_test.errors.log")
    error_log.parent.mkdir(parents=True, exist_ok=True)
    error_log.write_text("")  # truncate

    if not os.getenv("GEMINI_API_KEY"):
        logger.error("GEMINI_API_KEY not set in environment. Aborting smoke test.")
        criteria = smoke_assertions.run_all_checks(error_log)
        path = smoke_assertions.write_report(criteria, {}, time.time() - start)
        logger.info(f"Report: {path}")
        return 1

    def _step(desc: str, args: list[str]) -> bool:
        logger.info(f"\n--- {desc} ---")
        ok = run_cmd(args, desc)
        if not ok:
            with open(error_log, "a") as f:
                f.write(f"STEP FAILED: {desc} :: args={args}\n")
            logger.error(f"  ✗ {desc} failed — stopping smoke test")
        return ok

    # Build minimal corpus
    steps = [
        ("Seed keyword load",       ["scrapers.google_serp", "expand"]),
        ("Blog crawl (fixture #1)", ["scrapers.blog_crawler", "run", "--url", smoke_fixtures.SMOKE_BLOG_URLS[0]]),
        ("Blog crawl (fixture #2)", ["scrapers.blog_crawler", "run", "--url", smoke_fixtures.SMOKE_BLOG_URLS[1]]),
        ("YouTube single video",    ["scrapers.youtube_pull", "search", "--keyword", smoke_fixtures.SMOKE_YOUTUBE_QUERY, "--limit-per-keyword", str(smoke_fixtures.SMOKE_YOUTUBE_LIMIT)]),
        ("Claim extraction",        ["agents.claim_extractor", "run", "--limit", "5"]),
        ("Fact checking",           ["agents.fact_checker", "run", "--limit", "5"]),
        ("Question mining",         ["agents.question_miner", "extract"]),
        ("Question clustering",     ["agents.question_miner", "cluster", "--min-cluster-size", "1"]),
        ("Pain extraction",         ["agents.pain_extractor", "extract"]),
        ("Gap analysis",            ["agents.gap_identifier", "run", "--top-n", "3"]),
        ("Q&A drafting",            ["agents.qa_drafter", "run", "--limit", "3"]),
        ("Article drafting",        ["agents.article_drafter", "run", "--limit", "1"]),
    ]

    for desc, args in steps:
        if not _step(desc, args):
            break  # stop-and-report on failure

    # Verdict
    criteria = smoke_assertions.run_all_checks(error_log)
    samples = smoke_assertions.collect_samples()
    elapsed = time.time() - start
    path = smoke_assertions.write_report(criteria, samples, elapsed)

    passed = sum(1 for _, ok, _ in criteria if ok)
    total = len(criteria)
    logger.info(f"\nSmoke test: {passed}/{total} criteria passed in {elapsed:.1f}s")
    logger.info(f"Report: {path}")
    return 0 if passed == total else 1


if __name__ == "__main__":
    run_all()
