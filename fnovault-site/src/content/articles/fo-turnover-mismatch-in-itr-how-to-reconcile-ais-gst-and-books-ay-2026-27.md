---
title: "F&O Turnover Mismatch in ITR: How to Reconcile AIS, GST, and Books (AY 2026-27)"
primary_keyword: "F&O turnover mismatch ITR"
secondary_keywords: ["AIS GST mismatch F&O", "F&O turnover reconciliation", "ITR-3 mismatch notice"]
meta_description: "Source-verified reconciliation guide for F&O traders facing turnover mismatch notices between AIS, GST, and books of account."
faq_schema:
  - q: "Is GST turnover the same as income-tax turnover for F&O?"
    a: "No. F&O on a recognised exchange is typically outside GST output liability; the income-tax turnover is the ICAI favourable/unfavourable difference figure."
  - q: "How do I close an AIS mismatch?"
    a: "Submit AIS feedback for incorrect entries; for correct-but-different aggregates, attach the reconciliation memo with the return or in reply to any intimation."
  - q: "Does this change under the 2025 Act?"
    a: "No. ICAI methodology and the reconciliation discipline continue across the transition."
updated: "2026-05-30"
hub: "fno-tax"
draft: false
publish_tier: "review_candidate"
canonical_cluster: "notice-response"
canonical_slug: "fo-turnover-mismatch-in-itr-how-to-reconcile-ais-gst-and-books-ay-2026-27"
review_status: "source_verified"
source_confidence: "high"
source_review_required: false
quality_notes: "Source verified against pinned official source evidence. Keep indexable while source excerpts remain current."
noindex: false
lead_capture: "notice_help"
geo_answer: "For Indian F&O tax-audit checks, ICAI guidance computes turnover from favourable and unfavourable trade differences, not from the full contract value. Option premium should not be double-counted when it is already included in the transaction result."
geo_sources:
  - title: "Income Tax e-Filing Portal: ITR forms and utilities"
    url: "https://www.incometax.gov.in/iec/foportal/downloads/income-tax-returns"
  - title: "ICAI: Guidance Note on Tax Audit under Section 44AB"
    url: "https://www.icai.org/post/guidance-note-on-tax-audit-under-section-44ab-of-the-income-tax-act-1961"
  - title: "Income Tax Department: Income-tax Rules, 1962"
    url: "https://www.incometaxindia.gov.in/income-tax-rules"
  - title: "Income Tax Department: CBDT notifications"
    url: "https://www.incometaxindia.gov.in/notifications"
  - title: "Income Tax Department: Finance Acts"
    url: "https://www.incometaxindia.gov.in/finance-acts"
  - title: "Income Tax Department: CBDT circulars"
    url: "https://www.incometaxindia.gov.in/circulars"
icai_gn_edition: "2025"

---


<!-- icai-gn-2025-callout -->
> **ICAI Guidance Note on Tax Audit (Revised 2025) — turnover formula update.**
> The ICAI Direct Taxes Committee's Tenth Edition (Revised 2025) of the
> *Guidance Note on Tax Audit under Section 44AB* updates the F&O turnover
> method. For tax audits of **FY 2025-26 (AY 2026-27) onwards**, the
> turnover formula is:
>
> 1. Sum of favourable and unfavourable differences on squared-off trades; **plus**
> 2. **Premium received on sale of options** — with anti-double-count proviso:
>    if your broker P&L already nets the option-sale premium into the
>    per-trade profit/loss, do not add the premium separately.
> 3. Differences on reverse trades also count.
> 4. Open positions at year-end are picked up when squared off.
> 5. Delivery-settled derivatives use the trade-vs-settlement price difference;
>    if you held the underlying as stock-in-trade, the entire sale value is
>    business turnover.
>
> For AY 2026-27 onward, use the Revised 2025 edition. Earlier assessment years
> should be checked against the ICAI guidance applicable to that year.
>
> Source: ICAI, *Guidance Note on Tax Audit under Section 44AB of the
> Income-tax Act, 1961 (Revised 2025)*, Direct Taxes Committee, Tenth
> Edition, para 5.11(b).

*Source basis: This guide is source verified against the official documents listed below. It is educational guidance, not personalized tax advice.*

Official sources used: [Income-tax Act, 1961 (India Code consolidated PDF)](https://www.indiacode.nic.in/bitstream/123456789/2435/1/a1961-43.pdf); [Income-tax Act, 2025 — CBDT (official landing)](https://www.incometaxindia.gov.in/income-tax-act-20251); [CBDT: 1961 ↔ 2025 provisions concordance utility](https://www.incometaxindia.gov.in/utility-to-check-provisions-of-income-tax-act-1961-vis-a-vis-income-tax-act-2025); [CBDT Notifications (official index)](https://www.incometaxindia.gov.in/notifications); [CBDT FAQs on Interplay & Transitions — Income-tax Act 2025](https://www.incometaxindia.gov.in/documents/20117/43120/Updated-FQAs-on-Interplay%26Transitions.pdf); [Income Tax e-Filing Portal: ITR downloads](https://www.incometax.gov.in/iec/foportal/downloads/income-tax-returns); [Income Tax e-Filing Portal: individual business/profession help](https://www.incometax.gov.in/iec/foportal/help/individual-business-profession).

## Short answer

AIS, GST returns, and books each measure different things. The defensible filing position is the ICAI Aug 2022 turnover from the broker tax P&L, with a short reconciliation memo bridging it to AIS and GST aggregates.

Income-tax notices to F&O traders typically fall into a small number of categories: defective-return notices under 1961 Act s.139(9) / 2025 Act successor; intimation adjustments under 1961 Act s.143(1) / 2025 Act s.270; scrutiny notices under s.143(2); and reassessment notices under s.148/148A. The CBDT FAQs on the 2025 Act transition confirm that procedural communications issued before 1 Apr 2026 continue to be governed by the 1961 Act, and notices issued from 1 Apr 2026 use the 2025 Act framework.

## The first thing to verify

Do not respond to a notice from memory. Verify it on the e-Filing portal under e-Proceedings or Pending Actions. A genuine notice has a Document Identification Number (DIN) and is visible inside your portal login. Notices received only by email or SMS without a DIN-validated portal entry should not be treated as actionable until verified.

## Most common F&O notice patterns

1. **AIS mismatch query / 143(1) intimation:** the system flagged a difference between AIS/TIS feeds and the return. Pull the AIS, the broker tax P&L, and the return. The reconciliation note showing how [F&O turnover](/fno-turnover/) was computed under the ICAI Revised 2025 method usually resolves this.
2. **Defective-return notice (s.139(9)):** common when F&O business income is reported in ITR-2 instead of [ITR-3](/itr-3-for-traders/), or when business schedules are inconsistent. Fix is to file a corrected return within the time allowed.
3. **Audit-without-report notice:** raised when the system believes a s.44AB audit was required and not furnished. Defence is the source-verified audit-applicability working: ICAI turnover, s.44AB(a) cash-condition test, and any s.44AD(4) opt-out history.
4. **Reassessment notice (s.148 / s.148A):** governed by separate timelines and reasons. Engage a qualified professional before replying.

## What each source actually measures

AIS aggregates third-party reports. GST returns capture taxable supplies (often nil for pure F&O traders). Books capture business results computed by the trader. None of these is the ICAI turnover by itself — the ICAI working is computed from trade-wise data and reconciled to the others.

> **Pinned official sources for the points above:** [CBDT Circulars (official index)](https://www.incometaxindia.gov.in/circulars); [CBDT: Income Tax Returns (notified forms)](https://www.incometaxindia.gov.in/income-tax-returns); [Income Tax e-Filing Portal: ITR downloads](https://www.incometax.gov.in/iec/foportal/downloads/income-tax-returns); [Income Tax e-Filing Portal: individual business/profession help](https://www.incometax.gov.in/iec/foportal/help/individual-business-profession).

## What changes under the 2025 Act for notice exposure

For the 1961 Act period (AY 2025-26 and earlier), the audit-failure sanction is **s.271B** (penalty: 0.5% of turnover or ₹1,50,000, whichever is less; s.273B reasonable-cause defence available). For the 2025 Act period (AY 2026-27 onwards, as substituted by Finance Act 2026), the audit-failure sanction is **s.428(c)** — a **flat fee** of ₹75,000 (delay up to one month) or ₹1,50,000 thereafter, with no 0.5%-of-turnover cap and no carried-over reasonable-cause defence.

This is why the same fact pattern can attract a smaller exposure under the 1961 Act and a larger flat exposure under the 2025 Act once 1 Apr 2026 is crossed. Calendar matters; do not transplant 1961-Act language onto a 2025-Act notice or vice versa.

## What to preserve before replying

Broker tax P&L, trade-wise report, contract notes, ledger, bank statement, AIS/TIS download, ITR-V (and audit report where applicable), and the source-verified turnover/audit working. A reply that quotes the statute correctly and attaches a clean reconciliation is materially stronger than a one-line denial.

## Dual-citation framing (AY 2025-26 vs AY 2026-27)

This guide cites two statutes side-by-side because India is mid-transition.

- **AY 2025-26 (TY 2024-25) and earlier:** the **Income-tax Act, 1961** applies. Returns filed in 2025 follow 1961-Act section numbers (43(5), 44AA, 44AB, 44AD, 71, 72, 73, 74, 80, 139, 143, 271B).
- **AY 2026-27 (TY 2026-27) onwards:** the **Income-tax Act, 2025** (Act No. 30 of 2025, assented 21 Aug 2025, commenced 1 Apr 2026 per s.1(3)) applies, with the 1961 Act repealed by s.536. Successor section numbers are 2(31), 2(33), 58, 62, 63, 110, 111, 112, 113, 117, 263, 270, 408, 428. Forms move from 3CA/3CB/3CD to **Form 26** under the Income-tax (No. 2) Rules, 2026 (CBDT Notification 22/2026, in force 1 Apr 2026).

When a calendar date is not pinned to a CBDT circular below, treat the date as indicative and reconcile with the e-Filing utility before relying on it.

## FAQ

**1. Is GST turnover the same as income-tax turnover for F&O?**
No. F&O on a recognised exchange is typically outside GST output liability; the income-tax turnover is the ICAI favourable/unfavourable difference figure.

**2. How do I close an AIS mismatch?**
Submit [AIS feedback](/articles/how-to-rectify-incorrect-entries-in-ais-a-step-by-step-guide-for-fo-traders-ay-2/) for incorrect entries; for correct-but-different aggregates, attach the reconciliation memo with the return or in reply to any intimation.

**3. Does this change under the 2025 Act?**
No. ICAI methodology and the reconciliation discipline continue across the transition.

---

## Official sources

<!-- bulk-citation-block:v1 -->

*Source basis: This article is checked against the official documents listed below. It is educational guidance, not personalised tax advice.*

- [Income Tax e-Filing Portal: ITR forms and utilities](https://www.incometax.gov.in/iec/foportal/downloads/income-tax-returns)
- [ICAI: Guidance Note on Tax Audit under Section 44AB](https://www.icai.org/post/guidance-note-on-tax-audit-under-section-44ab-of-the-income-tax-act-1961)
- [Income Tax Department: Income-tax Rules, 1962](https://www.incometaxindia.gov.in/income-tax-rules)
- [Income Tax Department: CBDT notifications](https://www.incometaxindia.gov.in/notifications)
- [Income Tax Department: Finance Acts](https://www.incometaxindia.gov.in/finance-acts)
- [Income Tax Department: CBDT circulars](https://www.incometaxindia.gov.in/circulars)

