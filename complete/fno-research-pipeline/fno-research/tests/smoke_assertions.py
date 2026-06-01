"""Smoke-test assertions: 10 success criteria + a markdown report writer.

Each criterion returns (passed: bool, detail: str). The runner aggregates
them into output/smoke_report.md.
"""
from __future__ import annotations

import os
from datetime import datetime
from pathlib import Path
from typing import Callable, List, Tuple

from scrapers.common import OUTPUT_DIR, db_conn
from agents.question_miner import (
    get_cluster_representatives,
    question_quality_score,
    trim_to_question_core,
)


Criterion = Tuple[str, bool, str]


# ---------- Individual checks ----------

def check_gemini_key() -> Criterion:
    key = os.getenv("GEMINI_API_KEY", "").strip()
    if not key:
        return ("GEMINI_API_KEY set", False, "Missing from environment")
    if not key.startswith("AIza") or len(key) < 35:
        return ("GEMINI_API_KEY format", False, f"Key looks malformed (len={len(key)})")
    return ("GEMINI_API_KEY set", True, f"len={len(key)}, prefix=AIza…")


def check_db_schema() -> Criterion:
    required = {"sources", "claims", "questions", "pain_quotes", "canonical_qa",
                "draft_articles", "api_spend", "keywords", "youtube_videos"}
    with db_conn() as conn:
        rows = conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table'"
        ).fetchall()
    have = {r["name"] for r in rows}
    missing = required - have
    if missing:
        return ("DB schema complete", False, f"Missing tables: {sorted(missing)}")
    return ("DB schema complete", True, f"{len(have)} tables present")


def _count(table: str, where: str = "") -> int:
    sql = f"SELECT COUNT(*) c FROM {table}"
    if where:
        sql += f" WHERE {where}"
    with db_conn() as conn:
        return conn.execute(sql).fetchone()["c"]


def check_blog_scraped() -> Criterion:
    n = _count("sources", "source_type='blog' AND scrape_status='success'")
    return ("Blog scraped (>=1)", n >= 1, f"{n} blog sources stored")


def check_youtube_scraped() -> Criterion:
    n = _count("youtube_videos")
    return ("YouTube scraped (>=1)", n >= 1, f"{n} videos stored")


def check_claims_extracted() -> Criterion:
    n = _count("claims")
    return ("Claims extracted (>=1)", n >= 1, f"{n} claims")


def check_facts_checked() -> Criterion:
    n = _count("claims", "verified_status IS NOT NULL AND verified_status != 'unverified'")
    return ("Claims fact-checked (>=1)", n >= 1, f"{n} claims verified")


def check_questions_mined() -> Criterion:
    n = _count("questions")
    return ("Questions mined (>=1)", n >= 1, f"{n} questions extracted")


def check_top_question_quality() -> Criterion:
    with db_conn() as conn:
        row = conn.execute(
            "SELECT question_text FROM questions WHERE cluster_id IS NOT NULL ORDER BY frequency DESC, id ASC LIMIT 1"
        ).fetchone()
    if not row:
        return ("Top question quality", False, "No clustered question found")
    question = trim_to_question_core(row["question_text"])
    score = question_quality_score(question)
    if score < 6:
        return ("Top question quality", False, f"Low-signal question (score={score}): {question[:120]}")
    return ("Top question quality", True, f"score={score}: {question[:80]}")


def check_qa_generated() -> Criterion:
    n = _count("canonical_qa")
    return (f"Q&A generated (>=1)", n >= 1, f"{n} Q&A entries")


def check_article_drafted() -> Criterion:
    n = _count("draft_articles")
    return ("Article drafted (>=1)", n >= 1, f"{n} draft articles")


def check_no_unexpected_errors(error_log_path: Path) -> Criterion:
    if not error_log_path.exists():
        return ("No fatal tracebacks", True, "no error log produced")
    txt = error_log_path.read_text(errors="ignore")
    # Allow logged warnings; flag uncaught Python tracebacks
    tb_count = txt.count("Traceback (most recent call last)")
    if tb_count > 0:
        return ("No fatal tracebacks", False, f"{tb_count} traceback(s) in {error_log_path.name}")
    return ("No fatal tracebacks", True, "clean")


# ---------- Sample collection ----------

def _sample(sql: str, n: int = 1) -> list[dict]:
    with db_conn() as conn:
        rows = conn.execute(f"{sql} LIMIT {n}").fetchall()
    return [dict(r) for r in rows]


def collect_samples() -> dict:
    cluster_questions = [
        {"question_text": row["question_text"]}
        for row in get_cluster_representatives(limit=3)
    ]
    return {
        "blog":     _sample("SELECT url, title, word_count FROM sources WHERE source_type='blog' AND scrape_status='success'"),
        "youtube":  _sample("SELECT video_id, channel_name, view_count, LENGTH(transcript) tlen FROM youtube_videos"),
        "claim":    _sample("SELECT claim_text, verified_status, claim_category FROM claims", n=2),
        "question": cluster_questions,
        "qa":       _sample("SELECT question, answer_short FROM canonical_qa"),
        "article":  _sample("SELECT title, slug, word_count FROM draft_articles"),
        "spend":    _sample("SELECT api_service, SUM(cost_usd) total_usd, COUNT(*) calls FROM api_spend GROUP BY api_service", n=10),
    }


# ---------- Report writer ----------

def run_all_checks(error_log: Path) -> list[Criterion]:
    return [
        check_gemini_key(),
        check_db_schema(),
        check_blog_scraped(),
        check_youtube_scraped(),
        check_claims_extracted(),
        check_facts_checked(),
        check_questions_mined(),
        check_top_question_quality(),
        check_qa_generated(),
        check_article_drafted(),
        check_no_unexpected_errors(error_log),
    ]


def write_report(criteria: list[Criterion], samples: dict, elapsed_s: float) -> Path:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    path = OUTPUT_DIR / "smoke_report.md"
    passed = sum(1 for _, ok, _ in criteria if ok)
    total = len(criteria)
    verdict = "✅ PASS" if passed == total else f"❌ FAIL ({total - passed} failing)"

    lines = []
    lines.append(f"# F&O Pipeline — Smoke Test Report\n")
    lines.append(f"_Generated: {datetime.utcnow().isoformat()}Z · Runtime: {elapsed_s:.1f}s · Verdict: **{verdict}**_\n")
    lines.append(f"\n## Criteria ({passed}/{total} passed)\n")
    lines.append("| # | Check | Result | Detail |")
    lines.append("|---|-------|--------|--------|")
    for i, (name, ok, detail) in enumerate(criteria, 1):
        mark = "✅" if ok else "❌"
        lines.append(f"| {i} | {name} | {mark} | {detail} |")

    lines.append("\n## Sample Outputs\n")

    if samples.get("blog"):
        b = samples["blog"][0]
        lines.append(f"### Blog\n- **{b.get('title','')}** ({b.get('word_count',0)} words)\n- `{b.get('url','')}`\n")

    if samples.get("youtube"):
        y = samples["youtube"][0]
        lines.append(f"### YouTube\n- Video `{y.get('video_id','')}` ({y.get('channel_name','')})\n- Views: {y.get('view_count',0):,} · Transcript length: {y.get('tlen') or 0} chars\n")

    if samples.get("claim"):
        lines.append("### Claims\n")
        for c in samples["claim"]:
            lines.append(f"- _[{c.get('verified_status','?')}/{c.get('claim_category','?')}]_ {c.get('claim_text','')[:200]}")
        lines.append("")

    if samples.get("question"):
        lines.append("### Questions Mined\n")
        for q in samples["question"]:
            lines.append(f"- {q.get('question_text','')[:200]}")
        lines.append("")

    if samples.get("qa"):
        q = samples["qa"][0]
        lines.append(f"### Q&A Sample\n**Q:** {q.get('question','')}\n\n**A:** {q.get('answer_short','')}\n")

    if samples.get("article"):
        a = samples["article"][0]
        lines.append(f"### Article Draft\n- **{a.get('title','')}** ({a.get('word_count',0)} words) — slug `{a.get('slug','')}`\n")

    if samples.get("spend"):
        lines.append("### API Spend\n")
        for s in samples["spend"]:
            lines.append(f"- {s.get('api_service','?')}: ${(s.get('total_usd') or 0):.4f} across {s.get('calls',0)} calls")
        lines.append("")

    path.write_text("\n".join(lines))
    return path
