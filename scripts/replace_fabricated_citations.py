#!/usr/bin/env python3
"""
Replace fabricated gov.in URLs in 66 source_verified articles with verified
CBDT landing pages and the real CBDT FAQs PDF. Truthful labels, no inventions.

Run from fnotax_audit/ root.
"""
import re
import sys
from pathlib import Path

ARTICLES = Path("fnovault-site/src/content/articles")

# (fabricated_url, fabricated_label_pattern, verified_url, verified_label)
# Order matters: replace label+URL pairs first to keep labels correct, then any
# bare URL leftovers.
REPLACEMENTS = [
    # 1. eGazette PDF (fake)  -> CBDT Income-tax Act 2025 landing
    (
        r"\[Income-tax Act, 2025 \(Act No\. 30 of 2025\) — eGazette\]\(https://egazette\.gov\.in/WriteReadData/2025/256711\.pdf\)",
        "[Income-tax Act, 2025 — CBDT (official landing)](https://www.incometaxindia.gov.in/income-tax-act-20251)",
    ),
    # 2. Section navigator PDF (fake) -> CBDT concordance utility page
    (
        r"\[CBDT Section Navigator: 1961 ↔ 2025 concordance\]\(https://incometaxindia\.gov\.in/Documents/it-act-2025-section-navigator\.pdf\)",
        "[CBDT: 1961 ↔ 2025 provisions concordance utility](https://www.incometaxindia.gov.in/utility-to-check-provisions-of-income-tax-act-1961-vis-a-vis-income-tax-act-2025)",
    ),
    # 3. Notification 22/2026 PDF (fake) -> CBDT Notifications index
    (
        r"\[Income-tax \(No\. 2\) Rules, 2026 — CBDT Notification 22/2026 / G\.S\.R\. 198\(E\)\]\(https://incometaxindia\.gov\.in/news/notification-no-22-2026\.pdf\)",
        "[CBDT Notifications (official index)](https://www.incometaxindia.gov.in/notifications)",
    ),
    # 4. CBDT FAQs PDF (fake path) -> real CBDT FAQs PDF
    (
        r"\[CBDT FAQs on Interplay & Transitions, Income-tax Act 2025\]\(https://incometaxindia\.gov\.in/news/cbdt-faq-it-act-2025\.pdf\)",
        "[CBDT FAQs on Interplay & Transitions — Income-tax Act 2025](https://www.incometaxindia.gov.in/documents/20117/43120/Updated-FQAs-on-Interplay%26Transitions.pdf)",
    ),
    # 5. Circular 15/2025 (fake) -> CBDT Circulars index
    (
        r"\[CBDT Circular 15/2025 dated 29 Oct 2025\]\(https://incometaxindia\.gov\.in/communications/circular/circular-no-15-2025\.pdf\)",
        "[CBDT Circulars (official index)](https://www.incometaxindia.gov.in/circulars)",
    ),
    # 6. Circular 6/2025 (fake) -> CBDT Income Tax Returns (notified forms)
    (
        r"\[CBDT Circular 6/2025 dated 27 May 2025\]\(https://incometaxindia\.gov\.in/communications/circular/circular-no-6-2025\.pdf\)",
        "[CBDT: Income Tax Returns (notified forms)](https://www.incometaxindia.gov.in/income-tax-returns)",
    ),
]

# Bare URL fallback (catches any stray uses, e.g., inside frontmatter geo_sources)
BARE_URL_MAP = {
    "https://egazette.gov.in/WriteReadData/2025/256711.pdf":
        "https://www.incometaxindia.gov.in/income-tax-act-20251",
    "https://incometaxindia.gov.in/Documents/it-act-2025-section-navigator.pdf":
        "https://www.incometaxindia.gov.in/utility-to-check-provisions-of-income-tax-act-1961-vis-a-vis-income-tax-act-2025",
    "https://incometaxindia.gov.in/news/notification-no-22-2026.pdf":
        "https://www.incometaxindia.gov.in/notifications",
    "https://incometaxindia.gov.in/news/cbdt-faq-it-act-2025.pdf":
        "https://www.incometaxindia.gov.in/documents/20117/43120/Updated-FQAs-on-Interplay%26Transitions.pdf",
    "https://incometaxindia.gov.in/communications/circular/circular-no-15-2025.pdf":
        "https://www.incometaxindia.gov.in/circulars",
    "https://incometaxindia.gov.in/communications/circular/circular-no-6-2025.pdf":
        "https://www.incometaxindia.gov.in/income-tax-returns",
}


def migrate(path: Path) -> tuple[int, int]:
    text = path.read_text(encoding="utf-8")
    original = text
    label_pair_hits = 0
    bare_hits = 0

    for pattern, replacement in REPLACEMENTS:
        new_text, n = re.subn(pattern, replacement, text)
        if n:
            text = new_text
            label_pair_hits += n

    for old, new in BARE_URL_MAP.items():
        if old in text:
            count = text.count(old)
            text = text.replace(old, new)
            bare_hits += count

    if text != original:
        path.write_text(text, encoding="utf-8")
    return label_pair_hits, bare_hits


def main() -> int:
    files = sorted(ARTICLES.glob("*.md"))
    total_files_changed = 0
    total_label = 0
    total_bare = 0
    for f in files:
        l, b = migrate(f)
        if l or b:
            total_files_changed += 1
            total_label += l
            total_bare += b
    print(f"Files changed: {total_files_changed}")
    print(f"Labelled link replacements: {total_label}")
    print(f"Bare URL replacements: {total_bare}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
