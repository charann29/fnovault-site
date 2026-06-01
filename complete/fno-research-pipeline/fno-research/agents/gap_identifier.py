"""
Gap Identifier.

Cross-references the top questions (from question_miner) against existing
answers in the corpus. Identifies gaps where:
  1. No good answer exists (highest opportunity)
  2. All existing answers are wrong/outdated (correction opportunity)
  3. Answers are scattered across many sources (consolidation opportunity)
  4. High question frequency × low quality answer = top priority

Output: content_gaps.md ranked by opportunity score
  opportunity = question_frequency × answer_quality_gap

This is the input to article_drafter — it tells you WHAT to write.

Usage:
  python -m agents.gap_identifier run
  python -m agents.gap_identifier report
"""
from __future__ import annotations

import json
import os
import re
from collections import defaultdict
from datetime import datetime
from typing import Optional

import typer
from loguru import logger

from scrapers.common import (
    OUTPUT_DIR, db_conn, init_db, setup_logging, track_spend,
)
from agents.llm import gemini_complete
from agents.question_miner import DEFAULT_MIN_TOPIC_SCORE, get_cluster_representatives

app = typer.Typer(help="Gap identifier")


def coerce_word_count(value: object, default: int = 2500) -> int:
    if isinstance(value, (int, float)):
        return int(value)
    if isinstance(value, str):
        numbers = [int(part) for part in re.findall(r"\d+", value)]
        if len(numbers) >= 2:
            return int(sum(numbers[:2]) / 2)
        if numbers:
            return numbers[0]
    return default


GAP_ANALYSIS_PROMPT = """\
You are analyzing the content gap for a specific user question against the
top blog answers currently ranking for it. Output JSON only.

USER QUESTION:
"{question}"

TOP 5 EXISTING BLOG ANSWERS (titles + first 1500 chars each):
{existing_answers}

KNOWN FACT-CHECK ISSUES IN EXISTING ANSWERS:
{known_errors}

Tasks:
1. Quality score 0-10 (avg quality of existing answers): how completely + correctly does the existing content answer this question?
2. Identify what's MISSING or WRONG.
3. What's the angle for a new article that would beat these?
4. Estimated opportunity: high/medium/low

Output JSON only:
{{
  "answer_quality_score": 0-10,
  "missing_elements": ["...", "..."],
  "wrong_elements": ["...", "..."],
  "winning_angle": "1-2 sentence article angle",
  "opportunity": "high"|"medium"|"low",
  "estimated_word_count": 1500-5000
}}
"""


@app.command()
def run(
    top_n: int = typer.Option(100, help="Analyze top N questions"),
    model: str = typer.Option("flash", help="Gemini model: 'flash' or 'pro'"),
    min_topic_score: int = typer.Option(
        DEFAULT_MIN_TOPIC_SCORE,
        help="Minimum topic score for focused downstream gap analysis",
    ),
):
    """For top-N questions, find existing answers and score the gap."""
    setup_logging("gap_identifier")
    init_db()

    questions = get_cluster_representatives(limit=top_n, min_topic_score=min_topic_score)

    logger.info(f"Analyzing gaps for {len(questions)} top questions")

    # Create gaps table if not exists
    with db_conn() as conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS content_gaps (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                cluster_id INTEGER UNIQUE,
                question_text TEXT,
                question_frequency INTEGER,
                answer_quality_score REAL,
                opportunity TEXT,
                winning_angle TEXT,
                missing_elements JSON,
                wrong_elements JSON,
                estimated_word_count INTEGER,
                opportunity_score REAL,
                analyzed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """)
        cluster_ids = [q["cluster_id"] for q in questions]
        if cluster_ids:
            placeholders = ",".join("?" * len(cluster_ids))
            conn.execute(
                f"DELETE FROM content_gaps WHERE cluster_id NOT IN ({placeholders})",
                cluster_ids,
            )
        else:
            conn.execute("DELETE FROM content_gaps")

    for i, q in enumerate(questions):
        logger.info(f"[{i+1}/{len(questions)}] {q['question_text'][:80]}")

        # Find existing blog answers — keyword overlap with question
        keywords = [w for w in q["question_text"].lower().split() if len(w) > 4][:5]
        like_clauses = " OR ".join(["LOWER(cleaned_markdown) LIKE ?"] * len(keywords))
        params = [f"%{kw}%" for kw in keywords]

        with db_conn() as conn:
            answers = conn.execute(
                f"""
                SELECT id, url, title, SUBSTR(cleaned_markdown, 1, 1500) snippet
                FROM sources
                WHERE source_type = 'blog' AND scrape_status='success' AND ({like_clauses})
                ORDER BY word_count DESC LIMIT 5
                """,
                params,
            ).fetchall()

            # Get any known errors for these sources
            ans_ids = [a["id"] for a in answers]
            errors = []
            if ans_ids:
                err_rows = conn.execute(
                    f"""
                    SELECT s.url, c.claim_text, c.verified_status
                    FROM claims c JOIN sources s ON s.id = c.source_id
                    WHERE c.source_id IN ({','.join('?'*len(ans_ids))})
                      AND c.verified_status IN ('wrong', 'outdated', 'partial')
                    """,
                    ans_ids,
                ).fetchall()
                errors = [dict(e) for e in err_rows]

        existing_text = "\n\n".join(
            f"### {a['title']}\nURL: {a['url']}\n{a['snippet']}"
            for a in answers
        ) or "No existing answers found."

        errors_text = "\n".join(
            f"- [{e['verified_status']}] {e['claim_text']}"
            for e in errors[:10]
        ) or "None documented."

        prompt = GAP_ANALYSIS_PROMPT.format(
            question=q["question_text"],
            existing_answers=existing_text,
            known_errors=errors_text,
        )

        try:
            result = gemini_complete(
                prompt,
                model=model,
                max_tokens=2000,
                json_mode=True,
                operation="gap_analysis",
            )
            if isinstance(result, str):
                result = json.loads(result)

            quality = float(result.get("answer_quality_score", 5))
            opp_score = q["frequency"] * (10 - quality) + q["topic_score"]

            with db_conn() as conn:
                conn.execute(
                    """
                    INSERT OR REPLACE INTO content_gaps
                        (cluster_id, question_text, question_frequency, answer_quality_score,
                         opportunity, winning_angle, missing_elements, wrong_elements,
                         estimated_word_count, opportunity_score)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        q["cluster_id"], q["question_text"], q["frequency"], quality,
                        result.get("opportunity", "medium"),
                        result.get("winning_angle", ""),
                        json.dumps(result.get("missing_elements", [])),
                        json.dumps(result.get("wrong_elements", [])),
                        coerce_word_count(result.get("estimated_word_count", 2500)),
                        opp_score,
                    ),
                )
            logger.info(f"    Quality: {quality}, Opportunity: {opp_score:.0f}")

        except Exception as e:
            logger.warning(f"    Failed: {e}")


@app.command()
def report():
    """Generate content_gaps.md ranked by opportunity."""
    init_db()
    with db_conn() as conn:
        rows = conn.execute(
            "SELECT * FROM content_gaps ORDER BY opportunity_score DESC"
        ).fetchall()

    out_path = OUTPUT_DIR / "content_gaps.md"
    with open(out_path, "w") as f:
        f.write("# Content Gaps — Ranked by Opportunity\n\n")
        f.write(f"Generated: {datetime.utcnow().isoformat()}Z\n\n")
        f.write(f"Total gaps: {len(rows)}\n\n---\n\n")
        for i, r in enumerate(rows, 1):
            f.write(f"## {i}. {r['question_text']}\n\n")
            f.write(f"- **Opportunity Score**: {r['opportunity_score']:.0f} ({r['opportunity']})\n")
            f.write(f"- **Question Frequency**: {r['question_frequency']}\n")
            f.write(f"- **Existing Answer Quality**: {r['answer_quality_score']:.1f}/10\n")
            f.write(f"- **Estimated word count**: {r['estimated_word_count']}\n\n")
            f.write(f"**Winning Angle**: {r['winning_angle']}\n\n")
            missing = json.loads(r['missing_elements'] or '[]')
            wrong = json.loads(r['wrong_elements'] or '[]')
            if missing:
                f.write("**Missing in existing answers**:\n")
                for m in missing: f.write(f"- {m}\n")
                f.write("\n")
            if wrong:
                f.write("**Wrong in existing answers**:\n")
                for w in wrong: f.write(f"- {w}\n")
                f.write("\n")
            f.write("---\n\n")
    logger.info(f"Report written: {out_path}")


if __name__ == "__main__":
    app()
