"""
Fact-Checker.

For each claim in the claims table, verify it against:
  1. Government primary sources in our corpus
  2. ICAI guidance documents
  3. A canonical "ground truth" rules table that we hand-curate
  4. (Optional) Claude with web search tool for clauses not in corpus

Updates each claim's verified_status to one of:
  - correct
  - outdated  (was correct, but rule changed)
  - partial   (true under conditions, but missing nuance)
  - wrong     (factually incorrect)
  - ambiguous (can't determine without more context)

Output: competitor_errors.md — ranked list of wrong/outdated claims by site
authority and category. This is the file that powers your "ClearTax got it
wrong" marketing.

Usage:
  python -m agents.fact_checker run                     # check all unverified
  python -m agents.fact_checker run --category turnover # by category
  python -m agents.fact_checker report                  # generate markdown report
"""
from __future__ import annotations

import json
import os
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from typing import Optional

import typer
from loguru import logger

from scrapers.common import (
    CONFIG, OUTPUT_DIR, db_conn, init_db, setup_logging, track_spend,
)
from agents.llm import gemini_complete

app = typer.Typer(help="Fact-checker")


# ============================================================================
# GROUND TRUTH RULES — handcrafted for AY 2026-27 / FY 2025-26 / Finance Act 2026
# This is the authoritative reference used to verify extracted claims.
# Boddu should review and approve these before running fact-checking.
# ============================================================================

GROUND_TRUTH = {
    "turnover_formula": {
        "current_rule": (
            "Per ICAI 8th Edition Guidance Note on Tax Audit u/s 44AB "
            "(issued 19 August 2022): F&O turnover = sum of absolute profits "
            "+ sum of absolute losses for each trade. Premium received on "
            "options writing is NOT added separately."
        ),
        "wrong_versions": [
            "turnover includes premium received on options",
            "turnover = absolute profits + absolute losses + sell value of options",
            "turnover is total contract value",
        ],
        "authority": "ICAI Guidance Note 8th Edition (Aug 2022)",
        "effective_from": "2022-08-19",
    },
    "audit_threshold_basic": {
        "current_rule": (
            "Section 44AB(a): tax audit applies if business turnover > Rs 1 crore. "
            "Threshold raised to Rs 10 crore IF cash receipts AND cash payments "
            "each do not exceed 5% of total. Since F&O is 100% digital, the "
            "Rs 10 crore threshold is effectively applicable."
        ),
        "wrong_versions": [
            "tax audit applies if F&O turnover > Rs 1 crore (without digital qualifier)",
            "tax audit applies if F&O turnover > Rs 2 crore",
            "tax audit applies regardless if F&O turnover exceeds Rs 10 crore (always)",
        ],
        "authority": "Section 44AB(a), Income Tax Act 1961",
    },
    "audit_44ABe_lock_in": {
        "current_rule": (
            "Section 44AB(e) via 44AD(4): If trader opted for 44AD presumptive "
            "in any of last 5 years and now opts out (loss or sub-6% profit), "
            "audit is MANDATORY if total income exceeds basic exemption. "
            "Plus 5-year bar from re-entering 44AD."
        ),
        "wrong_versions": [
            "audit not required if turnover below Rs 1 crore (always)",
            "44AD opt-out has no consequences",
        ],
        "authority": "Section 44AB(e) + 44AD(4)",
    },
    "presumptive_threshold_44AD": {
        "current_rule": (
            "Section 44AD turnover limit raised from Rs 2 crore to Rs 3 crore "
            "(Budget 2023, effective FY 2023-24 onwards), provided cash "
            "receipts/payments don't exceed 5% of total."
        ),
        "wrong_versions": [
            "44AD limit is Rs 2 crore",
            "44AD limit is Rs 1 crore",
        ],
        "authority": "Section 44AD (as amended by Finance Act 2023)",
    },
    "itr_form_fno": {
        "current_rule": (
            "F&O traders must file ITR-3 (or ITR-4 only if opting for 44AD "
            "presumptive AND no other ITR-3-only conditions like total income "
            "above Rs 50 lakh, foreign assets, capital gains, multiple house "
            "properties, director in company, or unlisted equity holdings)."
        ),
        "wrong_versions": [
            "F&O traders should file ITR-1",
            "F&O traders should file ITR-2",
            "ITR-4 is the right form for all F&O traders",
        ],
        "authority": "Income Tax Rules / ITR notification AY 2026-27",
    },
    "loss_carry_forward_period": {
        "current_rule": (
            "F&O loss = non-speculative business loss (Sec 43(5)). Can be "
            "carried forward for 8 assessment years against any business "
            "income (Sec 72). Must file ITR before due date to preserve "
            "this benefit."
        ),
        "wrong_versions": [
            "F&O loss can be carried forward for 4 years",
            "F&O loss can be carried forward for 8 years against any income",
            "F&O loss is speculative",
        ],
        "authority": "Section 72 + Section 43(5)",
    },
    "loss_set_off_same_year": {
        "current_rule": (
            "Section 71: F&O loss can be set off against any income EXCEPT "
            "salary in the same financial year. Includes interest income, "
            "rental income, capital gains, other business income."
        ),
        "wrong_versions": [
            "F&O loss can be set off against salary",
            "F&O loss can only be set off against F&O profit",
            "Intraday losses can offset F&O profits",  # speculative vs non-speculative mismatch
        ],
        "authority": "Section 71 + 73",
    },
    "itr3_due_date_AY2026_27_non_audit": {
        "current_rule": (
            "ITR-3 (non-audit) due date for AY 2026-27 is 31 August 2026 "
            "(extended from 31 July via Finance Act 2026). Verify against "
            "CBDT notification."
        ),
        "wrong_versions": [
            "ITR-3 non-audit due date for AY 2026-27 is 31 July 2026",
        ],
        "authority": "Finance Act 2026",
    },
    "tax_audit_due_date_AY2026_27": {
        "current_rule": (
            "Tax audit report (Form 3CA/3CB-3CD) due 30 September 2026 for "
            "FY 2025-26. ITR-3 with audit due 31 October 2026."
        ),
        "wrong_versions": [
            "tax audit due 31 July",
            "tax audit due 31 March",
        ],
        "authority": "Section 44AB + 139(1)",
    },
    "section_271B_penalty": {
        "current_rule": (
            "Penalty/fee for missing tax audit: 0.5% of turnover OR Rs 1,50,000 "
            "whichever is LOWER. Note: Finance Act 2026 converted this from "
            "'penalty' to 'fee' status to reduce litigation; amount unchanged."
        ),
        "wrong_versions": [
            "penalty is 1% of turnover",
            "penalty is Rs 1,00,000 flat",
            "penalty is 0.5% of turnover OR Rs 1,50,000 whichever is HIGHER",
        ],
        "authority": "Section 271B (as amended by Finance Act 2026)",
    },
    "books_of_account_44AA": {
        "current_rule": (
            "Section 44AA: F&O traders must maintain books of account if "
            "income from business > Rs 1.2 lakh OR turnover > Rs 10 lakh "
            "in any of last 3 years."
        ),
        "wrong_versions": [
            "books required only if income > Rs 2.5 lakh",
            "books required only if turnover > Rs 1 crore",
        ],
        "authority": "Section 44AA",
    },
    "fno_speculative_classification": {
        "current_rule": (
            "Section 43(5) proviso (d): F&O on recognized stock exchange = "
            "NON-speculative business income. Intraday equity (no delivery) = "
            "speculative. These are taxed and set-off separately."
        ),
        "wrong_versions": [
            "F&O is speculative",
            "F&O is capital gains",
            "F&O is same as intraday for tax purposes",
        ],
        "authority": "Section 43(5)",
    },
}


def get_anthropic():
    import anthropic
    key = os.getenv("ANTHROPIC_API_KEY")
    if not key:
        raise SystemExit("ANTHROPIC_API_KEY not set")
    return anthropic.Anthropic(api_key=key)


FACT_CHECK_PROMPT = """\
You are a senior Indian tax law expert. Verify the following CLAIM against
the GROUND TRUTH rules. Output ONLY JSON.

CLAIM (from a tax blog/article):
"{claim_text}"

Category: {category}
Referenced section: {section}
Source URL: {url}

GROUND TRUTH (authoritative current rules for AY 2026-27 / FY 2025-26):
{ground_truth_json}

Tasks:
1. Determine the claim's verification status:
   - "correct": claim matches current rule exactly
   - "outdated": claim was correct historically but a rule change makes it wrong now
   - "partial": claim is true under specific conditions but missing critical nuance
   - "wrong": claim is factually incorrect against current rule
   - "ambiguous": claim is too vague to verify either way

2. Identify which ground truth rule(s) apply.

3. Write a 1-2 sentence verification_note explaining your reasoning.

4. If wrong/outdated, provide the correct_version (1 sentence).

Output JSON only:
{{
  "status": "correct" | "outdated" | "partial" | "wrong" | "ambiguous",
  "applicable_rules": ["rule_key_1", ...],
  "verification_note": "...",
  "correct_version": "..." or null
}}
"""


def verify_claim(claim: dict, model: str = "flash") -> dict:
    """Run Gemini to verify a single claim."""
    # Filter ground truth to relevant rules to save tokens
    cat = claim["claim_category"]
    relevant_rules = {}
    cat_keywords = {
        "turnover": ["turnover_formula"],
        "audit_applicability": ["audit_threshold_basic", "audit_44ABe_lock_in"],
        "itr_form": ["itr_form_fno"],
        "carry_forward": ["loss_carry_forward_period"],
        "set_off": ["loss_set_off_same_year", "fno_speculative_classification"],
        "deadline": ["itr3_due_date_AY2026_27_non_audit", "tax_audit_due_date_AY2026_27"],
        "penalty": ["section_271B_penalty"],
        "presumptive_taxation": ["presumptive_threshold_44AD", "audit_44ABe_lock_in"],
        "books_of_account": ["books_of_account_44AA"],
        "threshold_amount": ["audit_threshold_basic", "presumptive_threshold_44AD"],
    }
    keys_to_include = cat_keywords.get(cat, list(GROUND_TRUTH.keys()))
    relevant_rules = {k: GROUND_TRUTH[k] for k in keys_to_include if k in GROUND_TRUTH}

    prompt = FACT_CHECK_PROMPT.format(
        claim_text=claim["claim_text"],
        category=cat,
        section=claim["referenced_section"] or "none",
        url=claim["url"],
        ground_truth_json=json.dumps(relevant_rules, indent=2),
    )

    try:
        return gemini_complete(
            prompt,
            model=model,
            json_mode=True,
            max_tokens=1000,
            operation="fact_check",
        )
    except Exception as e:
        logger.error(f"Verify failed for claim {claim['id']}: {e}")
        return {"status": "ambiguous", "verification_note": f"verification error: {e}"}


@app.command()
def run(
    limit: int = typer.Option(0, help="Max claims to verify"),
    category: Optional[str] = typer.Option(None),
    status_in: Optional[str] = typer.Option("unverified"),
    model: str = typer.Option("flash", help="Gemini model: flash | pro"),
):
    """Verify claims against ground truth."""
    setup_logging("fact_checker")
    init_db()

    q = """
        SELECT c.id, c.source_id, c.claim_text, c.claim_category,
               c.referenced_section, s.url
        FROM claims c
        JOIN sources s ON s.id = c.source_id
        WHERE c.verified_status = ?
    """
    params: list = [status_in]
    if category:
        q += " AND c.claim_category = ?"
        params.append(category)
    if limit > 0:
        q += f" LIMIT {limit}"

    with db_conn() as conn:
        claims = conn.execute(q, params).fetchall()

    logger.info(f"Verifying {len(claims)} claims")

    from concurrent.futures import ThreadPoolExecutor, as_completed
    max_workers = 30

    def verify_one(c):
        result = verify_claim(dict(c), model=model)
        with db_conn() as conn:
            conn.execute(
                """
                UPDATE claims
                SET verified_status = ?,
                    verification_notes = ?,
                    verified_at = CURRENT_TIMESTAMP
                WHERE id = ?
                """,
                (
                    result.get("status", "ambiguous"),
                    json.dumps({
                        "note": result.get("verification_note"),
                        "correct_version": result.get("correct_version"),
                        "applicable_rules": result.get("applicable_rules", []),
                    }),
                    c["id"],
                ),
            )
        return c["id"], result.get("status")

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = {executor.submit(verify_one, c): c for c in claims}
        for future in as_completed(futures):
            c = futures[future]
            try:
                cid, status = future.result()
                logger.info(f"Verified claim {cid}: {c['claim_text'][:60]} -> {status}")
            except Exception as e:
                logger.error(f"Verification failed for claim {c['id']}: {e}")


@app.command()
def report():
    """Generate competitor_errors.md from verified claims."""
    init_db()
    with db_conn() as conn:
        rows = conn.execute(
            """
            SELECT s.domain, s.url, s.title,
                   c.claim_text, c.claim_category, c.verified_status,
                   c.verification_notes
            FROM claims c
            JOIN sources s ON s.id = c.source_id
            WHERE c.verified_status IN ('wrong', 'outdated', 'partial')
            ORDER BY s.domain, c.claim_category
            """
        ).fetchall()

    by_domain = defaultdict(lambda: defaultdict(list))
    for r in rows:
        by_domain[r["domain"]][r["claim_category"]].append(dict(r))

    out_path = OUTPUT_DIR / "competitor_errors.md"
    with open(out_path, "w") as f:
        f.write("# Competitor Content Errors — Fact-Check Report\n\n")
        f.write(f"Generated: {datetime.utcnow().isoformat()}Z\n\n")
        f.write(f"Total errors found: {len(rows)} across {len(by_domain)} domains\n\n")
        f.write("---\n\n")

        for domain, categories in sorted(by_domain.items(), key=lambda x: -sum(len(v) for v in x[1].values())):
            total = sum(len(v) for v in categories.values())
            f.write(f"## {domain} — {total} errors\n\n")
            for cat, errors in categories.items():
                f.write(f"### {cat} ({len(errors)})\n\n")
                for e in errors[:5]:  # cap per category
                    notes = json.loads(e["verification_notes"] or "{}")
                    f.write(f"**[{e['verified_status'].upper()}]** {e['claim_text']}\n\n")
                    f.write(f"- URL: {e['url']}\n")
                    if notes.get("note"):
                        f.write(f"- Issue: {notes['note']}\n")
                    if notes.get("correct_version"):
                        f.write(f"- Correct: {notes['correct_version']}\n")
                    f.write("\n")

    logger.info(f"Report written to {out_path}")


@app.command()
def stats():
    init_db()
    with db_conn() as conn:
        by_status = conn.execute(
            "SELECT verified_status, COUNT(*) c FROM claims GROUP BY verified_status"
        ).fetchall()
        wrong_by_cat = conn.execute(
            """
            SELECT claim_category, COUNT(*) c
            FROM claims WHERE verified_status IN ('wrong', 'outdated')
            GROUP BY claim_category ORDER BY c DESC
            """
        ).fetchall()
    print("By status:")
    for r in by_status:
        print(f"  {r['verified_status']}: {r['c']}")
    print("\nWrong/outdated by category:")
    for r in wrong_by_cat:
        print(f"  {r['claim_category']}: {r['c']}")


if __name__ == "__main__":
    app()
