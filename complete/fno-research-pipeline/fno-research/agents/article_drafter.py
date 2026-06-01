"""
Article Drafter.

For each top content gap (from gap_identifier), draft a 2,000-4,000 word
article using:
  - ONLY verified-correct claims from the claims table
  - Direct quotes from primary sources (Income Tax Act, ICAI guidance, CBDT)
  - Real examples from Reddit threads (with attribution)
  - FAQ schema markup for AEO
  - Internal linking suggestions

Each article needs CA review before publishing (Boddu signs off).

Usage:
  python -m agents.article_drafter run --limit 10        # draft top 10
  python -m agents.article_drafter run --gap-id 1        # specific gap
  python -m agents.article_drafter export                # write to /output/draft_articles/
"""
from __future__ import annotations

import json
import os
import re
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

app = typer.Typer(help="Article drafter")


ARTICLE_DRAFTING_PROMPT = """\
You are a senior CA writing a 2026-correct, SEO-optimized article on Indian
F&O taxation. The article must be more accurate, complete, and useful than
every existing article on the web on this topic.

USER QUESTION (the article's target):
"{question}"

WINNING ANGLE:
{angle}

GROUND TRUTH (current rules — use these as your authoritative source):
{ground_truth}

KNOWN ERRORS in competitor content (point these out and correct them):
{wrong_elements}

MISSING ELEMENTS to cover:
{missing_elements}

VERBATIM PAIN QUOTES from real traders (use to inform tone + intro):
{pain_quotes}

REAL COMMUNITY EXAMPLES (use anonymized — paraphrase, don't quote verbatim):
{reddit_examples}

REQUIREMENTS:
- Word count: ~{word_count}
- Author voice: warm, technical, helper-not-salesperson (Naval-style compression)
- Indian English, INR amounts, mentions of relevant Section numbers + ICAI guidance
- Structure: H2 sections, short paragraphs, scannable
- Cite specific authorities (Section X, Circular Y, ICAI GN page Z) inline
- Include 1 worked example with real numbers
- Include 5-question FAQ section at end
- Include strict disclaimer: "Reviewed by CA Abhishek Boddu" at top + tax-advice caveat at bottom
- Lead with the most-incorrect competitor claim and immediately correct it
- DO NOT include any factual claim NOT backed by the GROUND TRUTH above
- DO NOT make up section numbers, dates, or amounts

Output in clean Markdown with frontmatter:

---
title: "..."
slug: "fno-..."
primary_keyword: "..."
secondary_keywords: ["...", "..."]
meta_description: "..." (155 chars max)
faq_schema:
  - q: "..."
    a: "..."
  - ...
reviewed_by: "CA Abhishek Boddu"
updated: "{today}"
---

# Title

[body]
"""


def slugify(text: str) -> str:
    s = re.sub(r"[^a-z0-9\s-]", "", text.lower())
    s = re.sub(r"\s+", "-", s.strip())
    return s[:80]


def draft_one_gap(gap: dict, model: str = "pro") -> Optional[dict]:
    """Draft a single article for a gap."""
    # Gather relevant pain quotes
    with db_conn() as conn:
        # Top 3 pain quotes loosely matching the question topic
        question_terms = [w for w in gap["question_text"].lower().split() if len(w) > 4][:3]
        if question_terms:
            like = " OR ".join(["LOWER(quote_text) LIKE ?"] * len(question_terms))
            params = [f"%{t}%" for t in question_terms]
            pain_rows = conn.execute(
                f"SELECT quote_text, pain_category FROM pain_quotes WHERE {like} LIMIT 5",
                params,
            ).fetchall()
        else:
            pain_rows = []

        # Top community examples on this topic. Prefer forums if Reddit is disabled.
        community_rows = conn.execute(
            """
            SELECT s.source_type, s.domain, s.title, s.cleaned_markdown
            FROM sources s
            WHERE (
                s.source_type IN ('reddit', 'quora', 'twitter', 'telegram')
                OR s.domain LIKE '%tradingqna.com%'
                OR s.domain LIKE '%madefortrade.in%'
                OR s.domain LIKE '%caclubindia.com%'
                OR s.domain LIKE '%taxtmi.com%'
            )
              AND LOWER(COALESCE(s.title, '')) LIKE ?
            LIMIT 3
            """,
            (f"%{question_terms[0]}%" if question_terms else "%fno%",),
        ).fetchall()

    pain_text = "\n".join(f"[{p['pain_category']}] \"{p['quote_text']}\"" for p in pain_rows) or "(none)"
    reddit_text = "\n\n".join(
        f"Community post ({r['source_type']}:{r['domain']}): {r['title']}\nSnippet: {(r['cleaned_markdown'] or '')[:500]}"
        for r in community_rows
    ) or "(none)"

    # Compact ground truth (full table is big; just pass relevant rules)
    gt_compact = {
        k: {"current_rule": v["current_rule"], "authority": v["authority"]}
        for k, v in GROUND_TRUTH.items()
    }

    prompt = ARTICLE_DRAFTING_PROMPT.format(
        question=gap["question_text"],
        angle=gap["winning_angle"],
        ground_truth=json.dumps(gt_compact, indent=2),
        wrong_elements=json.dumps(json.loads(gap["wrong_elements"] or "[]"), indent=2),
        missing_elements=json.dumps(json.loads(gap["missing_elements"] or "[]"), indent=2),
        pain_quotes=pain_text,
        reddit_examples=reddit_text,
        word_count=gap["estimated_word_count"] or 2500,
        today=datetime.utcnow().strftime("%Y-%m-%d"),
    )

    try:
        body = gemini_complete(
            prompt,
            model=model,
            max_tokens=8000,
            operation="draft_article",
        ).strip()

        # Extract title from frontmatter
        title_match = re.search(r'title:\s*"([^"]+)"', body)
        title = title_match.group(1) if title_match else gap["question_text"]
        slug = slugify(title)

        return {
            "title": title,
            "slug": slug,
            "body": body,
            "word_count": len(body.split()),
            "primary_keyword": gap["question_text"][:200],
        }
    except Exception as e:
        logger.error(f"Draft failed: {e}")
        return None


@app.command()
def run(
    limit: int = typer.Option(10, help="Draft top N gaps (0 = unlimited, corpus-driven)"),
    gap_id: Optional[int] = typer.Option(None, help="Specific gap ID"),
    model: str = typer.Option("pro", help="Gemini model: 'pro' or 'flash'"),
    min_topic_score: int = typer.Option(
        DEFAULT_MIN_TOPIC_SCORE,
        help="Minimum topic score for focused article drafting",
    ),
    refresh_existing: bool = typer.Option(
        False,
        help="Redraft focused articles even if drafts already exist",
    ),
):
    """Draft articles for top content gaps."""
    setup_logging("article_drafter")
    init_db()

    # 0 = unlimited (corpus-driven). SQLite LIMIT -1 = no limit.
    sql_limit = -1 if limit == 0 else limit

    focused_questions = {
        row["question_text"]
        for row in get_cluster_representatives(min_topic_score=min_topic_score)
    }

    with db_conn() as conn:
        if focused_questions:
            placeholders = ",".join("?" * len(focused_questions))
            conn.execute(
                f"DELETE FROM draft_articles WHERE primary_keyword NOT IN ({placeholders})",
                tuple(focused_questions),
            )
            if refresh_existing:
                conn.execute(
                    f"DELETE FROM draft_articles WHERE primary_keyword IN ({placeholders})",
                    tuple(focused_questions),
                )
        else:
            conn.execute("DELETE FROM draft_articles")

        if gap_id:
            gaps = conn.execute(
                "SELECT * FROM content_gaps WHERE id = ?",
                (gap_id,),
            ).fetchall()
        else:
            # Skip gaps that already have drafts
            if focused_questions:
                placeholders = ",".join("?" * len(focused_questions))
                gaps = conn.execute(
                    f"""
                    SELECT g.* FROM content_gaps g
                    WHERE g.opportunity_score IS NOT NULL
                      AND g.question_text IN ({placeholders})
                      AND SUBSTR(g.question_text, 1, 200) NOT IN (
                        SELECT primary_keyword FROM draft_articles
                      )
                    ORDER BY g.opportunity_score DESC LIMIT ?
                    """,
                    (*focused_questions, sql_limit),
                ).fetchall()
            else:
                gaps = []
        if not gaps:
            # First-run fallback: just order by opportunity
            if gap_id:
                pass
            elif focused_questions:
                placeholders = ",".join("?" * len(focused_questions))
                gaps = conn.execute(
                    f"SELECT * FROM content_gaps WHERE question_text IN ({placeholders}) ORDER BY opportunity_score DESC LIMIT ?",
                    (*focused_questions, sql_limit),
                ).fetchall()
            else:
                gaps = []

    logger.info(f"Drafting {len(gaps)} articles with {model}")

    from concurrent.futures import ThreadPoolExecutor, as_completed
    max_workers = 5  # keep at 5 since Gemini Pro has stricter rate limits

    def draft_article_worker(gap):
        drafted = draft_one_gap(dict(gap), model=model)
        if drafted:
            with db_conn() as conn:
                conn.execute(
                    """
                    INSERT OR REPLACE INTO draft_articles
                        (title, slug, primary_keyword, word_count, body_markdown, review_status)
                    VALUES (?, ?, ?, ?, ?, 'draft')
                    """,
                    (drafted["title"], drafted["slug"], drafted["primary_keyword"],
                     drafted["word_count"], drafted["body"]),
                )
            return drafted["title"], drafted["word_count"]
        return None, 0

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = {executor.submit(draft_article_worker, gap): gap for gap in gaps}
        for future in as_completed(futures):
            gap = futures[future]
            try:
                title, wcount = future.result()
                if title:
                    logger.info(f"Drafted article: {title} ({wcount} words)")
                else:
                    logger.info(f"Failed to draft article for: {gap['question_text'][:80]}")
            except Exception as e:
                logger.error(f"Draft failed for {gap['question_text'][:80]}: {e}")


@app.command()
def export():
    """Export all drafts to /output/draft_articles/*.md"""
    init_db()
    out_dir = OUTPUT_DIR / "draft_articles"
    out_dir.mkdir(parents=True, exist_ok=True)

    with db_conn() as conn:
        rows = conn.execute("SELECT * FROM draft_articles ORDER BY created_at").fetchall()

    current_slugs = {r["slug"] for r in rows}
    for path in out_dir.glob("*.md"):
        if path.stem not in current_slugs:
            path.unlink()

    for r in rows:
        path = out_dir / f"{r['slug']}.md"
        path.write_text(r["body_markdown"])
        logger.info(f"  Exported: {path}")
    logger.info(f"Exported {len(rows)} articles to {out_dir}")


@app.command()
def stats():
    init_db()
    with db_conn() as conn:
        total = conn.execute("SELECT COUNT(*) c FROM draft_articles").fetchone()["c"]
        by_status = conn.execute(
            "SELECT review_status, COUNT(*) c FROM draft_articles GROUP BY review_status"
        ).fetchall()
        avg_words = conn.execute("SELECT AVG(word_count) w FROM draft_articles").fetchone()["w"]
    print(f"Total drafts: {total} ({avg_words:.0f} avg words)")
    for r in by_status:
        print(f"  {r['review_status']}: {r['c']}")


if __name__ == "__main__":
    app()
