"""
Canonical Q&A Drafter.

For the top N questions (from question_miner clusters), generate definitive
short answers suitable for:
  - AEO indexing (ChatGPT, Perplexity, Google AI Overview)
  - FAQ schema markup on articles
  - Knowledge base / help center
  - Twitter reply automation

Each Q&A entry:
  - Short answer (1-2 sentences, ~50 words) — for AEO snippets
  - Long answer (100-300 words) — for FAQ pages
  - Primary citation (section/circular)
  - Cross-link to relevant article in draft_articles

Usage:
  python -m agents.qa_drafter run --limit 500
  python -m agents.qa_drafter export
"""
from __future__ import annotations

import json
import os
from datetime import datetime
from pathlib import Path
from typing import Optional

import typer
from loguru import logger

from scrapers.common import (
    OUTPUT_DIR, db_conn, init_db, setup_logging, track_spend,
)
from agents.fact_checker import GROUND_TRUTH
from agents.llm import gemini_complete
from agents.question_miner import DEFAULT_MIN_TOPIC_SCORE, get_cluster_representatives

app = typer.Typer(help="Q&A drafter")


QA_DRAFTING_PROMPT = """\
You are a senior CA writing a canonical Q&A entry for a tax knowledge base.
Output JSON only.

USER QUESTION:
"{question}"

GROUND TRUTH (use ONLY these as your source of fact):
{ground_truth}

Tasks:
1. Write answer_short: 1-2 sentences, ~50 words, AEO-snippet-ready, leads with the direct answer
2. Write answer_long: 150-300 words, includes 1 example with numbers, references the exact section/authority
3. Identify section_referenced (e.g. "44AB(e)") and primary_citation (e.g. "ICAI 8th Ed GN, Aug 2022")

DO NOT speculate. If the GROUND TRUTH doesn't cover the question precisely, set both answers to "INSUFFICIENT_GROUND_TRUTH".

Output JSON only:
{{
  "answer_short": "...",
  "answer_long": "...",
  "section_referenced": "...",
  "primary_citation": "..."
}}
"""


@app.command()
def run(
    limit: int = typer.Option(500),
    model: str = typer.Option("flash", help="Gemini model: 'flash' or 'pro'"),
    min_topic_score: int = typer.Option(
        DEFAULT_MIN_TOPIC_SCORE,
        help="Minimum topic score for focused Q&A drafting",
    ),
    refresh_existing: bool = typer.Option(
        False,
        help="Redraft focused Q&A entries even if they already exist",
    ),
):
    """Generate canonical Q&A entries for top clustered questions."""
    setup_logging("qa_drafter")
    init_db()

    questions = get_cluster_representatives(limit=limit, min_topic_score=min_topic_score)
    focused_questions = {q["question_text"] for q in questions}

    with db_conn() as conn:
        if focused_questions:
            placeholders = ",".join("?" * len(focused_questions))
            conn.execute(
                f"DELETE FROM canonical_qa WHERE question NOT IN ({placeholders})",
                tuple(focused_questions),
            )
            if refresh_existing:
                conn.execute(
                    f"DELETE FROM canonical_qa WHERE question IN ({placeholders})",
                    tuple(focused_questions),
                )
        else:
            conn.execute("DELETE FROM canonical_qa")
        existing = set(r["question"] for r in conn.execute(
            "SELECT question FROM canonical_qa"
        ).fetchall())

    todo = [q for q in questions if q["question_text"] not in existing]
    logger.info(f"Drafting {len(todo)} Q&A entries")

    gt_compact = json.dumps({
        k: {"current_rule": v["current_rule"], "authority": v["authority"]}
        for k, v in GROUND_TRUTH.items()
    }, indent=2)

    from concurrent.futures import ThreadPoolExecutor, as_completed
    max_workers = 10

    def draft_one_qa(q):
        prompt = QA_DRAFTING_PROMPT.format(question=q["question_text"], ground_truth=gt_compact)
        result = gemini_complete(
            prompt,
            model=model,
            max_tokens=2000,
            json_mode=True,
            operation="qa_draft",
        )
        if isinstance(result, str):
            result = json.loads(result)
        if "INSUFFICIENT_GROUND_TRUTH" in (result.get("answer_short") or ""):
            return q["question_text"], None
        with db_conn() as conn:
            conn.execute(
                """
                INSERT INTO canonical_qa
                    (question, answer_short, answer_long, primary_citation, section_referenced)
                VALUES (?, ?, ?, ?, ?)
                """,
                (q["question_text"], result.get("answer_short"), result.get("answer_long"),
                 result.get("primary_citation"), result.get("section_referenced")),
            )
        return q["question_text"], result.get("answer_short")

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = {executor.submit(draft_one_qa, q): q for q in todo}
        for future in as_completed(futures):
            q = futures[future]
            try:
                qtext, ans = future.result()
                if ans:
                    logger.info(f"Drafted QA: {qtext[:60]} -> {ans[:60]}...")
                else:
                    logger.info(f"Skipped QA (insufficient truth): {qtext[:60]}")
            except Exception as e:
                logger.error(f"Draft QA failed for {q['question_text'][:60]}: {e}")


@app.command()
def export():
    """Export Q&A to /output/canonical_qa.md + JSON for AEO."""
    init_db()
    out_dir = OUTPUT_DIR / "canonical_qa"
    out_dir.mkdir(parents=True, exist_ok=True)
    with db_conn() as conn:
        rows = conn.execute("SELECT * FROM canonical_qa").fetchall()

    rank_order = {
        row["question_text"]: idx
        for idx, row in enumerate(get_cluster_representatives(min_topic_score=DEFAULT_MIN_TOPIC_SCORE))
    }
    rows = sorted(
        rows,
        key=lambda r: (rank_order.get(r["question"], 10**9), r["id"]),
    )

    # Markdown
    md_path = out_dir / "canonical_qa.md"
    with open(md_path, "w") as f:
        f.write("# Canonical F&O Tax Q&A Database\n\n")
        f.write(f"Generated: {datetime.utcnow().isoformat()}Z\n")
        f.write(f"Total: {len(rows)} entries\n\n---\n\n")
        for r in rows:
            f.write(f"## Q: {r['question']}\n\n")
            f.write(f"**Short answer**: {r['answer_short']}\n\n")
            f.write(f"**Full answer**: {r['answer_long']}\n\n")
            f.write(f"**Section**: {r['section_referenced'] or 'N/A'} | "
                    f"**Citation**: {r['primary_citation'] or 'N/A'}\n\n---\n\n")

    # JSON for schema.org FAQPage
    json_path = out_dir / "faq_schema.json"
    schema = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {
                "@type": "Question",
                "name": r["question"],
                "acceptedAnswer": {
                    "@type": "Answer",
                    "text": r["answer_long"] or r["answer_short"],
                },
            }
            for r in rows
        ],
    }
    json_path.write_text(json.dumps(schema, indent=2))

    logger.info(f"Exported {len(rows)} Q&A entries to {out_dir}")


@app.command()
def stats():
    init_db()
    with db_conn() as conn:
        total = conn.execute("SELECT COUNT(*) c FROM canonical_qa").fetchone()["c"]
    print(f"Total Q&A entries: {total}")


if __name__ == "__main__":
    app()
