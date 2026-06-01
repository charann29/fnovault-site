"""
Claim Extractor.

For each source in the corpus, use Claude to extract structured factual claims
about F&O taxation. Each claim is categorized, linked to its referenced
section/circular, and stored for later fact-checking.

This is the most expensive Claude operation in the pipeline. ~$0.005/source
on Sonnet, ~$0.05/source on Opus. Budget accordingly.

Usage:
  python -m agents.claim_extractor                 # process all unextracted
  python -m agents.claim_extractor --limit 100     # test
  python -m agents.claim_extractor --domain cleartax.in   # one site
"""
from __future__ import annotations

import json
import os
from typing import Optional

import typer
from loguru import logger

from scrapers.common import (
    CONFIG, db_conn, init_db, setup_logging, track_spend,
)
from agents.llm import gemini_complete

app = typer.Typer(help="Claim extractor")


CLAIM_EXTRACTION_PROMPT = """\
You are a tax law expert analyzing Indian tax content. Extract every factual
claim about F&O (futures and options) taxation from the following article.

For each claim, output a JSON object with:
- "claim_text": the exact factual assertion (1-2 sentences)
- "category": one of [turnover, audit_applicability, itr_form, deduction,
   set_off, carry_forward, deadline, penalty, threshold_amount,
   presumptive_taxation, books_of_account, notice_response, other]
- "referenced_section": e.g. "44AB(e)" or "43(5)" or null
- "referenced_authority": "ICAI" | "CBDT" | "Income Tax Act" | "Finance Act" | null
- "confidence": 0.0 to 1.0 (how confident YOU are that this claim is presented as fact)
- "specific_number": any specific number (amount, percentage, year) mentioned, or null
- "is_outdated_signal": true if the claim mentions pre-2022 logic or pre-FA-2026 rules

ONLY extract assertions about Indian F&O taxation. Skip general statements,
marketing language, generic ITR advice, or non-F&O tax topics.

Output ONLY a JSON array. No prose, no markdown fences.

Source URL: {url}
Source title: {title}
Source published: {published}

Article content:
\"\"\"
{content}
\"\"\"
"""


def extract_claims_from_source(source: dict, model: str = "flash") -> list[dict]:
    """Run Gemini on a source, return list of claim dicts."""
    content = source["cleaned_markdown"] or ""
    # Cap content to avoid token bloat
    if len(content) > 20000:
        content = content[:20000] + "\n[...truncated...]"

    prompt = CLAIM_EXTRACTION_PROMPT.format(
        url=source["url"],
        title=source["title"] or "",
        published=source["publish_date"] or "unknown",
        content=content,
    )

    try:
        claims = gemini_complete(
            prompt,
            model=model,
            json_mode=True,
            max_tokens=4000,
            operation="claim_extract",
        )
        if not isinstance(claims, list):
            return []
        return claims
    except json.JSONDecodeError as e:
        logger.warning(f"  JSON parse failed for source {source['id']}: {e}")
        return []
    except Exception as e:
        logger.error(f"  Gemini call failed for source {source['id']}: {e}")
        return []


def store_claims(source_id: int, claims: list[dict]) -> None:
    """Persist extracted claims."""
    if not claims:
        return
    rows = []
    for c in claims:
        cat = c.get("category", "other")
        if isinstance(cat, list):
            cat = cat[0] if cat else "other"
        cat = str(cat)[:50] if cat else "other"

        sec = c.get("referenced_section")
        if isinstance(sec, list):
            sec = sec[0] if sec else None
        if sec is not None:
            sec = str(sec)[:100]

        auth = c.get("referenced_authority")
        if isinstance(auth, list):
            auth = auth[0] if auth else None
        if auth is not None:
            auth = str(auth)[:100]

        rows.append((
            source_id,
            str(c.get("claim_text", ""))[:2000],
            cat,
            sec,
            auth,
            float(c.get("confidence", 0.5) or 0.5),
            "unverified",
            json.dumps({
                "specific_number": c.get("specific_number"),
                "is_outdated_signal": c.get("is_outdated_signal", False),
            }),
        ))
    with db_conn() as conn:
        conn.executemany(
            """
            INSERT INTO claims
                (source_id, claim_text, claim_category, referenced_section,
                 referenced_authority, confidence_level, verified_status,
                 verification_notes)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            rows,
        )


@app.command()
def run(
    limit: int = typer.Option(0, help="Max sources to process (0 = all)"),
    domain: Optional[str] = typer.Option(None, help="Restrict to a domain"),
    source_type: Optional[str] = typer.Option(None, help="Restrict to a source type"),
    model: str = typer.Option("flash", help="Gemini model: flash | pro | flash-2"),
    min_words: int = typer.Option(200, help="Skip sources shorter than this"),
):
    """Extract claims from corpus sources."""
    setup_logging("claim_extractor")
    init_db()

    # Find sources not yet processed
    q = """
        SELECT s.id, s.url, s.title, s.publish_date, s.cleaned_markdown
        FROM sources s
        WHERE s.scrape_status = 'success'
          AND s.word_count >= ?
          AND s.id NOT IN (SELECT DISTINCT source_id FROM claims)
    """
    params: list = [min_words]
    if domain:
        q += " AND s.domain = ?"
        params.append(domain)
    if source_type:
        q += " AND s.source_type = ?"
        params.append(source_type)
    if limit > 0:
        q += f" LIMIT {limit}"

    with db_conn() as conn:
        sources = conn.execute(q, params).fetchall()

    logger.info(f"Extracting claims from {len(sources)} sources")

    total_claims = 0
    from concurrent.futures import ThreadPoolExecutor, as_completed
    max_workers = 10

    def process_one(idx, src):
        claims = extract_claims_from_source(dict(src), model=model)
        if claims:
            store_claims(src["id"], claims)
            return len(claims)
        return 0

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = {executor.submit(process_one, i, src): src for i, src in enumerate(sources)}
        for future in as_completed(futures):
            src = futures[future]
            try:
                n = future.result()
                total_claims += n
                logger.info(f"Processed: {src['url'][:80]} -> Stored {n} claims")
            except Exception as e:
                logger.error(f"Failed {src['url'][:80]}: {e}")

    logger.info(f"\nTotal claims extracted: {total_claims}")


@app.command()
def stats():
    init_db()
    with db_conn() as conn:
        total = conn.execute("SELECT COUNT(*) c FROM claims").fetchone()["c"]
        by_cat = conn.execute(
            "SELECT claim_category, COUNT(*) c FROM claims GROUP BY claim_category ORDER BY c DESC"
        ).fetchall()
        by_status = conn.execute(
            "SELECT verified_status, COUNT(*) c FROM claims GROUP BY verified_status"
        ).fetchall()
    print(f"Total claims: {total}")
    print("\nBy category:")
    for r in by_cat:
        print(f"  {r['claim_category']}: {r['c']}")
    print("\nBy verification status:")
    for r in by_status:
        print(f"  {r['verified_status']}: {r['c']}")


if __name__ == "__main__":
    app()
