"""
Question Miner.

Extracts question-shaped user demand from community sources, then clusters it
semantically to find the canonical set of questions traders are actually asking.

Important: this module should preserve the full corpus while being selective
about which lines get promoted into the `questions` table. The source material
still lives intact in `sources.cleaned_markdown`; the filtering here is only for
high-signal question extraction and downstream canonical question selection.

Usage:
  python -m agents.question_miner extract        # extract raw questions
  python -m agents.question_miner cluster        # cluster into canonical
  python -m agents.question_miner report         # generate top_questions.md
"""
from __future__ import annotations

import json
import re
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from typing import Optional

import typer
from loguru import logger

from scrapers.common import (
    OUTPUT_DIR, db_conn, init_db, setup_logging,
)

app = typer.Typer(help="Question miner")


# Default threshold for the narrow F&O audit/turnover/loss/ITR wedge we want
# downstream synthesis to prioritize.
DEFAULT_MIN_TOPIC_SCORE = 5


# Patterns that strongly signal a question. We intentionally cast a fairly wide
# net here, then trim + score candidates instead of losing source context.
QUESTION_PATTERNS = [
    re.compile(r"([^?]{12,260}\?)", re.MULTILINE),
    re.compile(r"((?:how|what|when|where|why|which|who|can|should|is|are|do|does|did|will|would|could)[^?]{5,220}\?)", re.IGNORECASE),
]

REQUEST_PATTERNS = [
    re.compile(r"\b(?:i want to know about|want to know about|share the details about|details about|please make (?:a )?video on|please do|let us know about)\s+([^.!?\n]{4,140})", re.IGNORECASE),
    re.compile(r"\b(?:explain|cover|make (?:a )?video on)\s+([^.!?\n]{4,140})", re.IGNORECASE),
]

QUESTION_WORD_RE = re.compile(
    r"^(?:how|what|when|where|why|which|who|can|should|is|are|do|does|did|will|would|could)\b",
    re.IGNORECASE,
)
QUESTION_WORD_ANYWHERE_RE = re.compile(
    r"\b(?:how|what|when|where|why|which|who|can|should|is|are|do|does|did|will|would|could)\b",
    re.IGNORECASE,
)
LEADING_FILLER_RE = re.compile(
    r"^(?:(?:so|and|but|now|then|also|okay|ok|right|well|basically|actually)\s+)+",
    re.IGNORECASE,
)

FNO_RE = re.compile(r"\b(?:f&o|fno|futures?\s+and\s+options?|futures?|options?)\b", re.IGNORECASE)
TURNOVER_RE = re.compile(r"\bturnover\b", re.IGNORECASE)
AUDIT_RE = re.compile(r"\b(?:tax audit|audit|44ab)\b", re.IGNORECASE)
LOSS_RE = re.compile(r"\b(?:loss|losses|carry\s*forward|set\s*off|setoff)\b", re.IGNORECASE)
ITR_RE = re.compile(r"\b(?:itr[- ]?3|itr[- ]?4|itr[- ]?1|itr[- ]?2|itr)\b", re.IGNORECASE)
PRESUMPTIVE_RE = re.compile(r"\b(?:presumptive|44ad(?:\(4\))?)\b", re.IGNORECASE)
NOTICE_RE = re.compile(r"\b(?:notice|penalt(?:y|ies)|139\(9\)|143\(1\)|ais|tis)\b", re.IGNORECASE)
BOOKS_RE = re.compile(r"\b(?:44aa|books?\s+of\s+account|balance\s+sheet|proprietor'?s?\s+fund)\b", re.IGNORECASE)
CLIENT_ACQ_RE = re.compile(r"\b(?:app\s+online\s+itr|online\s+itr|whatsapp|course|membership|enrollment)\b", re.IGNORECASE)

COMMUNITY_BLOG_DOMAINS = (
    "tradingqna.com",
    "madefortrade.in",
    "caclubindia.com",
    "taxtmi.com",
)

# Tax-relevance filter — question must mention at least one of these
TAX_KEYWORDS = [
    "tax", "itr", "44ab", "44ad", "audit", "f&o", "fno", "futures", "options",
    "carry forward", "set off", "speculative", "section 43", "section 44",
    "turnover", "presumptive", "deduction", "139(9)", "143(1)", "ais",
    "zerodha", "quicko", "cleartax", "tax2win", "taxbuddy", "advance tax",
    "ay 2026", "fy 2025", "form 3cd", "schedule cfl", "schedule bp", "itr-3",
]

# Generic spam patterns to skip
SKIP_PATTERNS = [
    re.compile(r"^(?:thanks|thank you|nice|cool|great|good|ok|yes|no)\W*\?", re.IGNORECASE),
    re.compile(r"^(?:hi|hello|hey)\W", re.IGNORECASE),
]

TRANSCRIPT_NOISE_PHRASES = [
    "you can see",
    "let's understand",
    "lets understand",
    "right so",
    "in this video",
    "do you want to be a person",
    "comment below",
    "like this video",
    "share this video",
    "normal parlance",
]

BAD_QUESTION_STARTS = [
    "is the meaning of",
    "will be the total",
    "can see that the",
    "is given first point",
    "what is given first point",
]


def is_tax_relevant(text: str) -> bool:
    lower = text.lower()
    return any(kw in lower for kw in TAX_KEYWORDS)


def normalize_question_text(text: str) -> str:
    text = (text or "").replace("\xa0", " ")
    text = re.sub(r"\b\d{1,2}:\d{2}\b", " ", text)
    text = re.sub(r"[^A-Za-z0-9&()/'.,? -]+", " ", text)
    text = re.sub(r"\s+", " ", text).strip(" -:\t\r\n")
    previous = None
    while text and text != previous:
        previous = text
        text = LEADING_FILLER_RE.sub("", text).strip(" -:\t")
    return text


def trim_to_question_core(text: str) -> str:
    text = normalize_question_text(text)
    matches = list(QUESTION_WORD_ANYWHERE_RE.finditer(text))
    if matches:
        # Prefer the first question word when it starts the sentence. Otherwise,
        # only trim to a later question word if it is clearly preceded by filler.
        first = matches[0]
        if first.start() == 0:
            candidate = text[first.start():].strip()
            if len(candidate) >= 12:
                text = candidate
        else:
            for m in reversed(matches):
                prefix = text[:m.start()].lower().strip()
                if prefix.endswith(("so", "right", "okay", "ok", "but", "and", ":", "-")):
                    candidate = text[m.start():].strip()
                    if len(candidate) >= 12:
                        text = candidate
                        break
    text = normalize_question_text(text)
    if text and not text.endswith("?"):
        text += "?"
    return text


def question_word_count(text: str) -> int:
    return len(re.findall(r"[A-Za-z0-9&()/-]+", text))


def starts_with_question_word(text: str) -> bool:
    return bool(QUESTION_WORD_RE.match(text.strip()))


def question_quality_score(text: str) -> int:
    text = trim_to_question_core(text)
    lower = text.lower()
    word_count = question_word_count(text)
    score = 0

    if text.endswith("?"):
        score += 1
    if starts_with_question_word(text):
        score += 3
    if is_tax_relevant(text):
        score += 3

    if 4 <= word_count <= 18:
        score += 2
    elif 19 <= word_count <= 28:
        score += 1
    else:
        score -= 2

    if any(phrase in lower for phrase in TRANSCRIPT_NOISE_PHRASES):
        score -= 4
    if re.search(r"\b(?:subscribe|comment below|like this video|share this video)\b", lower):
        score -= 5
    if any(lower.startswith(prefix) for prefix in BAD_QUESTION_STARTS):
        score -= 6
    if text.count("?") != 1:
        score -= 2
    if word_count < 4 or word_count > 32:
        score -= 3

    if starts_with_question_word(text):
        first_word = text.split()[0].lower()
        if first_word in {"is", "are", "will", "would", "could", "can", "do", "does", "did"} and word_count < 6:
            score -= 3

    return score


def question_topic_score(text: str) -> int:
    """Rank how well a question fits the product wedge we want to own."""
    text = trim_to_question_core(text)
    lower = text.lower()
    score = 0

    has_fno = bool(FNO_RE.search(text))
    has_turnover = bool(TURNOVER_RE.search(text))
    has_audit = bool(AUDIT_RE.search(text))
    has_loss = bool(LOSS_RE.search(text))
    has_itr = bool(ITR_RE.search(text))
    has_presumptive = bool(PRESUMPTIVE_RE.search(text))
    has_notice = bool(NOTICE_RE.search(text))
    has_books = bool(BOOKS_RE.search(text))

    if has_turnover:
        score += 8
    if has_audit:
        score += 8
    if has_loss:
        score += 7
    if has_itr:
        score += 4
    if has_fno:
        score += 4
    if has_presumptive:
        score += 3
    if has_notice:
        score += 5
    if has_books:
        score += 1

    # Combo bonuses for the core moat topics.
    if has_turnover and (has_fno or has_audit):
        score += 6
    if has_loss and (has_fno or has_itr or has_audit):
        score += 5
    if has_presumptive and (has_fno or has_loss or "44ad" in lower):
        score += 4
    if has_notice and has_itr:
        score += 3

    # Downweight adjacent or off-target demand without deleting it.
    if CLIENT_ACQ_RE.search(text):
        score -= 10
    if has_presumptive and not (has_fno or has_loss or has_audit or "44ad" in lower):
        score -= 2
    if has_books and not (has_fno or has_itr):
        score -= 1

    return score


def is_skippable(text: str) -> bool:
    text = trim_to_question_core(text)
    return any(p.match(text) for p in SKIP_PATTERNS) or question_quality_score(text) < 4


def extract_questions_from_text(text: str) -> list[str]:
    """Extract question-shaped sentences from a blob of text."""
    if not text:
        return []
    found: set[str] = set()
    for pattern in QUESTION_PATTERNS:
        for match in pattern.findall(text):
            q = trim_to_question_core(match)
            if 12 <= len(q) <= 220 and is_tax_relevant(q) and not is_skippable(q):
                found.add(q)

    lower_text = (text or "").replace("\xa0", " ")
    for pattern in REQUEST_PATTERNS:
        for match in pattern.findall(lower_text):
            topic = normalize_question_text(match)
            if not topic:
                continue
            topic = re.sub(r"^(?:the|a|an)\s+", "", topic, flags=re.IGNORECASE)
            topic = re.sub(r"\b(?:also|as well|please|thank you|thanks)\b", " ", topic, flags=re.IGNORECASE)
            topic = re.sub(r"\bvideos?\b", " ", topic, flags=re.IGNORECASE)
            topic = re.sub(r"\bas early as possible\b", " ", topic, flags=re.IGNORECASE)
            topic = normalize_question_text(topic)
            candidate = f"What is {topic}?"
            candidate = normalize_question_text(candidate)
            if 12 <= len(candidate) <= 220 and is_tax_relevant(candidate) and not is_skippable(candidate):
                found.add(candidate)
    return list(found)


def extract_questions_from_youtube_comments(source_id: int) -> list[str]:
    """Mine questions only from stored YouTube comments, never from transcript text."""
    with db_conn() as conn:
        row = conn.execute(
            "SELECT top_comments FROM youtube_videos WHERE source_id = ?",
            (source_id,),
        ).fetchone()
    if not row or not row["top_comments"]:
        return []
    try:
        comments = json.loads(row["top_comments"])
    except Exception:
        return []

    found: set[str] = set()
    for comment in comments:
        text = (comment or {}).get("text") or ""
        for question in extract_questions_from_text(text):
            found.add(question)
    return list(found)


def is_community_demand_source(source_type: str, domain: str) -> bool:
    domain = (domain or "").lower()
    return source_type in {"reddit", "quora", "twitter", "youtube", "telegram"} or any(
        community_domain in domain for community_domain in COMMUNITY_BLOG_DOMAINS
    )


def canonicalize(q: str) -> str:
    """Light normalization to help dedup before semantic clustering."""
    q = trim_to_question_core(q).rstrip("?").strip()
    q = re.sub(r"\s+", " ", q)
    q = q.lower()
    q = re.sub(r"\b(?:so|and|but|now|then|also|okay|ok|right|well|basically|actually)\b", " ", q)
    # Remove personal pronouns to dedup "my F&O loss" vs "his F&O loss"
    q = re.sub(r"\b(my|his|her|their|your|our|i'm|i am|i have|i had)\b", "", q)
    q = re.sub(r"\s+", " ", q).strip()
    return q


def choose_best_question_text(questions: list[str]) -> str:
    """Pick the cleanest question text from a cluster without dropping raw context."""
    if not questions:
        return ""

    def rank(text: str) -> tuple[int, int, int, int]:
        cleaned = trim_to_question_core(text)
        words = question_word_count(cleaned)
        return (
            question_quality_score(cleaned),
            int(starts_with_question_word(cleaned)),
            -abs(words - 10),
            -len(cleaned),
        )

    return max((trim_to_question_core(q) for q in questions if q), key=rank)


def representative_question_key(text: str) -> str:
    return normalize_question_text(trim_to_question_core(text)).lower()


def get_cluster_representatives(limit: int = 0, min_topic_score: Optional[int] = None) -> list[dict]:
    """Return one best representative question per cluster for downstream use."""
    with db_conn() as conn:
        rows = conn.execute(
            "SELECT cluster_id, question_text, frequency, primary_source_id FROM questions WHERE cluster_id IS NOT NULL"
        ).fetchall()

    grouped: dict[int, list[dict]] = defaultdict(list)
    for row in rows:
        grouped[int(row["cluster_id"])] .append(dict(row))

    representatives = []
    for cluster_id, group in grouped.items():
        best_question = choose_best_question_text([r["question_text"] for r in group])
        representatives.append({
            "cluster_id": cluster_id,
            "question_text": best_question,
            "frequency": max((r["frequency"] or 0) for r in group) or len(group),
            "unique_sources": len({r["primary_source_id"] for r in group if r["primary_source_id"] is not None}),
            "quality_score": question_quality_score(best_question),
            "topic_score": question_topic_score(best_question),
            "_source_ids": {r["primary_source_id"] for r in group if r["primary_source_id"] is not None},
        })

    merged: dict[str, dict] = {}
    for row in representatives:
        key = representative_question_key(row["question_text"])
        existing = merged.get(key)
        if existing is None:
            merged[key] = row
            continue

        existing["frequency"] += row["frequency"]
        existing["_source_ids"].update(row["_source_ids"])
        existing["unique_sources"] = len(existing["_source_ids"])

        current_rank = (
            existing["quality_score"],
            existing["topic_score"],
            existing["unique_sources"],
            existing["frequency"],
            -len(existing["question_text"]),
        )
        candidate_rank = (
            row["quality_score"],
            row["topic_score"],
            row["unique_sources"],
            row["frequency"],
            -len(row["question_text"]),
        )
        if candidate_rank > current_rank:
            existing["cluster_id"] = row["cluster_id"]
            existing["question_text"] = row["question_text"]
            existing["quality_score"] = row["quality_score"]
            existing["topic_score"] = row["topic_score"]

    representatives = list(merged.values())

    for row in representatives:
        row["unique_sources"] = len(row.pop("_source_ids"))
        row["rank_score"] = (
            row["topic_score"] * 10
            + row["frequency"] * 3
            + row["unique_sources"] * 2
            + row["quality_score"]
        )

    if min_topic_score is not None:
        representatives = [r for r in representatives if r["topic_score"] >= min_topic_score]

    representatives.sort(
        key=lambda r: (-r["rank_score"], -r["topic_score"], -r["frequency"], -r["unique_sources"], -r["quality_score"], len(r["question_text"]))
    )
    return representatives[:limit] if limit > 0 else representatives


@app.command()
def extract(
    limit: int = typer.Option(0, help="Max sources to process"),
    source_type: Optional[str] = typer.Option(None, help="Restrict to reddit/quora/youtube/twitter"),
):
    """Extract questions from community sources."""
    setup_logging("question_miner_extract")
    init_db()

    q = """
        SELECT id, url, source_type, domain, publish_date, cleaned_markdown
        FROM sources
        WHERE scrape_status = 'success'
    """
    params: list = []
    if source_type:
        q += " AND source_type = ?"
        params.append(source_type)
    if limit > 0:
        q += f" LIMIT {limit}"

    with db_conn() as conn:
        conn.execute("DELETE FROM question_appearances")
        conn.execute("DELETE FROM questions")
        sources = conn.execute(q, params).fetchall()

    logger.info(f"Mining questions from {len(sources)} community sources")

    total_questions = 0
    for i, src in enumerate(sources):
        if not is_community_demand_source(src["source_type"], src["domain"]):
            continue
        if src["source_type"] == "youtube":
            questions = extract_questions_from_youtube_comments(src["id"])
        else:
            text = src["cleaned_markdown"] or ""
            questions = extract_questions_from_text(text)
        if not questions:
            continue
        with db_conn() as conn:
            for q_text in questions:
                # Insert as appearance (will be deduped/clustered later)
                cur = conn.execute(
                    "INSERT INTO questions (question_text, canonical_form, frequency, primary_source_id, first_seen_date, last_seen_date) "
                    "VALUES (?, ?, 1, ?, ?, ?)",
                    (q_text, canonicalize(q_text), src["id"], src["publish_date"], src["publish_date"])
                )
                qid = cur.lastrowid
                conn.execute(
                    "INSERT INTO question_appearances (question_id, source_id, verbatim_text, appeared_at) "
                    "VALUES (?, ?, ?, ?)",
                    (qid, src["id"], q_text, src["publish_date"])
                )
                total_questions += 1
        if (i + 1) % 100 == 0:
            logger.info(f"  Processed {i+1} sources, {total_questions} questions extracted")

    logger.info(f"Total questions extracted: {total_questions}")


@app.command()
def cluster(
    min_cluster_size: int = typer.Option(2, help="Min appearances to keep a cluster"),
    similarity_threshold: float = typer.Option(0.82, help="Cosine sim threshold for grouping"),
):
    """Semantic clustering of questions to find canonical forms."""
    setup_logging("question_miner_cluster")
    init_db()

    try:
        from sentence_transformers import SentenceTransformer
        import numpy as np
        from sklearn.cluster import AgglomerativeClustering
    except ImportError:
        logger.error("Install: pip install sentence-transformers scikit-learn")
        return

    with db_conn() as conn:
        rows = conn.execute(
            "SELECT id, canonical_form FROM questions WHERE cluster_id IS NULL"
        ).fetchall()

    if not rows:
        logger.info("Nothing to cluster.")
        return

    logger.info(f"Clustering {len(rows)} questions...")
    model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
    texts = [r["canonical_form"] for r in rows]
    embeddings = model.encode(texts, show_progress_bar=True, batch_size=64)

    # Agglomerative clustering with cosine distance
    clusterer = AgglomerativeClustering(
        n_clusters=None,
        distance_threshold=1.0 - similarity_threshold,
        metric="cosine",
        linkage="average",
    )
    labels = clusterer.fit_predict(embeddings)

    # Map back to DB
    cluster_groups: dict[int, list[int]] = defaultdict(list)
    for q_id, label in zip([r["id"] for r in rows], labels):
        cluster_groups[int(label)].append(q_id)

    logger.info(f"Found {len(cluster_groups)} clusters")
    kept = 0
    with db_conn() as conn:
        for cluster_id, q_ids in cluster_groups.items():
            if len(q_ids) < min_cluster_size:
                continue
            # Use the shortest question as the canonical
            qs = conn.execute(
                f"SELECT id, question_text FROM questions WHERE id IN ({','.join('?'*len(q_ids))})",
                q_ids,
            ).fetchall()
            canonical_q = choose_best_question_text([q["question_text"] for q in qs])
            for qid in q_ids:
                conn.execute(
                    "UPDATE questions SET cluster_id = ?, frequency = ? WHERE id = ?",
                    (cluster_id, len(q_ids), qid)
                )
            kept += 1

    logger.info(f"Kept {kept} clusters with size >= {min_cluster_size}")


@app.command()
def report(
    top_n: int = typer.Option(500, help="Top N questions to include"),
    min_topic_score: int = typer.Option(
        DEFAULT_MIN_TOPIC_SCORE,
        help="Minimum topic score for focused F&O questions",
    ),
):
    """Generate top_questions.md ranked by focused demand."""
    init_db()
    rows = get_cluster_representatives(limit=top_n, min_topic_score=min_topic_score)

    out_path = OUTPUT_DIR / "top_questions.md"
    with open(out_path, "w") as f:
        f.write("# Top Questions Traders Are Asking\n\n")
        f.write(f"Generated: {datetime.utcnow().isoformat()}Z\n")
        f.write(f"Top {len(rows)} canonical questions by topic fit and demand\n\n---\n\n")
        for i, r in enumerate(rows, 1):
            f.write(f"## {i}. {r['question_text']}\n\n")
            f.write(f"- Frequency: **{r['frequency']}** appearances\n")
            f.write(f"- Unique sources: {r['unique_sources']}\n\n")
            f.write(f"- Topic score: {r['topic_score']}\n\n")
    logger.info(f"Report written: {out_path}")


@app.command()
def stats():
    init_db()
    with db_conn() as conn:
        total = conn.execute("SELECT COUNT(*) c FROM questions").fetchone()["c"]
        clustered = conn.execute(
            "SELECT COUNT(*) c FROM questions WHERE cluster_id IS NOT NULL"
        ).fetchone()["c"]
        n_clusters = conn.execute(
            "SELECT COUNT(DISTINCT cluster_id) c FROM questions WHERE cluster_id IS NOT NULL"
        ).fetchone()["c"]
    print(f"Total questions: {total}")
    print(f"Clustered: {clustered}")
    print(f"Unique clusters: {n_clusters}")


if __name__ == "__main__":
    app()
