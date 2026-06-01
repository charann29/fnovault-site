#!/usr/bin/env python
"""
F&O Research Pipeline — Entry Point.

Usage:
  python run.py                          # run all phases end-to-end
  python run.py --phase all              # same
  python run.py --phase 1                # only phase 1 (keyword expansion)
  python run.py --phase 1,2              # phases 1 and 2
  python run.py --phase 3 --resume       # resume phase 3 from checkpoint
  python run.py --stats                  # just show dashboard, no work
  python run.py --init-db                # initialize/reset database

Phase reference:
  1: Keyword expansion (Google Autocomplete + PAA + Related → ~3K keywords)
  2: SERP scraping (top 30 results per keyword → ~15K URLs)
  3: Corpus building (all scrapers: blog, reddit, youtube, twitter, quora, govt)
  4: Analysis (claim extraction, fact-check, question mining, pain, gaps)
  5: Synthesis (50 articles + 500 Q&A entries)
  6: Final report
"""
from __future__ import annotations

import sys

import typer
from loguru import logger

from scrapers.common import init_db, setup_logging

app = typer.Typer(help="F&O Tax Research Pipeline")


PHASE_MAP = {
    "1": "phase_1_keyword_expansion",
    "2": "phase_2_serp_scraping",
    "3": "phase_3_corpus_building",
    "4": "phase_4_analysis",
    "5": "phase_5_synthesis",
    "6": "phase_6_final_report",
}


@app.command()
def main(
    phase: str = typer.Option("all", help="Phase to run: all, 1, 2, 3, 4, 5, 6, or comma list"),
    resume: bool = typer.Option(False, help="Resume in-progress jobs"),
    stats: bool = typer.Option(False, help="Just show dashboard"),
    init: bool = typer.Option(False, "--init-db", help="Initialize database"),
    smoke_test: bool = typer.Option(False, "--smoke-test", help="Run minimal end-to-end smoke test"),
):
    setup_logging("pipeline")

    if init:
        init_db()
        logger.info("Database initialized.")
        return

    if stats:
        from agents.stats import show
        show()
        return

    if smoke_test:
        from agents import orchestrator
        rc = orchestrator.run_smoke_test()
        sys.exit(rc)

    init_db()  # always safe; idempotent

    from agents import orchestrator

    if phase == "all":
        orchestrator.run_all()
        return

    # Parse phase list
    phase_nums = [p.strip() for p in phase.split(",")]
    for p in phase_nums:
        if p not in PHASE_MAP:
            logger.error(f"Unknown phase: {p}. Valid: {list(PHASE_MAP.keys())} or 'all'")
            sys.exit(1)
        func = getattr(orchestrator, PHASE_MAP[p])
        try:
            func()
        except KeyboardInterrupt:
            logger.error(f"Interrupted in phase {p}. Resume with: python run.py --phase {p}")
            sys.exit(1)


if __name__ == "__main__":
    app()
