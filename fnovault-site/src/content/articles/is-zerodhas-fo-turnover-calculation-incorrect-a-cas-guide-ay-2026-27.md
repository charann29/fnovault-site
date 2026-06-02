---
title: "Is Zerodha's F&O Turnover Calculation Incorrect? AY 2026-27 Guide"
primary_keyword: "Zerodha F&O turnover calculation"
secondary_keywords: ["broker turnover report", "Tax P&L reconciliation", "ICAI vs broker turnover"]
meta_description: "Source-verified reconciliation guide for broker F&O turnover reports against the ICAI Revised 2025 method for AY 2026-27 filings."
faq_schema:
  - q: "Are broker turnover figures binding on the assessee?"
    a: "No. Statutory turnover is what the assessee can defend under ICAI methodology, not whatever a broker dashboard displays."
  - q: "Do brokers report turnover to the IT Department?"
    a: "Brokers report transactions through SFT/STT mechanisms, not a final ICAI-method turnover figure. Reconcile your AIS to your books before filing."
  - q: "Which broker report should I keep?"
    a: "Keep the Tax P&L, trade-wise report, contract notes, ledger and the charges report — at minimum."
updated: "2026-05-30"
hub: "fno-turnover"
draft: false
publish_tier: "review_candidate"
canonical_cluster: "broker-ais-reconciliation"
canonical_slug: "is-zerodhas-fo-turnover-calculation-incorrect-a-cas-guide-ay-2026-27"
review_status: "source_verified"
source_confidence: "high"
source_review_required: false
quality_notes: "Source verified against pinned official source evidence. Keep indexable while source excerpts remain current."
noindex: false
lead_capture: "consolidation_report"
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

Official sources used: [Income-tax Act, 1961 (India Code consolidated PDF)](https://www.indiacode.nic.in/bitstream/123456789/2435/1/a1961-43.pdf); [Income-tax Act, 2025 — CBDT (official landing)](https://www.incometaxindia.gov.in/income-tax-act-20251); [CBDT: 1961 ↔ 2025 provisions concordance utility](https://www.incometaxindia.gov.in/utility-to-check-provisions-of-income-tax-act-1961-vis-a-vis-income-tax-act-2025); [CBDT Notifications (official index)](https://www.incometaxindia.gov.in/notifications); [CBDT FAQs on Interplay & Transitions — Income-tax Act 2025](https://www.incometaxindia.gov.in/documents/20117/43120/Updated-FQAs-on-Interplay%26Transitions.pdf); ICAI Guidance Note on Tax Audit under Section 44AB (Revised 2025), Direct Taxes Committee, Tenth Edition, para 5.11(b).

## Short answer

Broker Tax P&L reports (Zerodha, Groww, Upstox, Dhan, Angel One) are evidence sources, not statutory turnover figures. Reconcile them to the ICAI Revised 2025 turnover method before relying on the number for audit testing.

[F&O turnover](/fno-turnover/) is not the contract value and it is not profit after broker charges. For tax-audit turnover, the pinned ICAI method is built around favourable and unfavourable trade differences.

## The source-verified formula

The ICAI Guidance Note on Tax Audit under Section 44AB says derivatives, futures, and options are squared up by receipts or payments of differences. For these transactions, turnover is determined by taking the total of favourable and unfavourable differences.

Practical formula:

1. Add all favourable differences.
2. Add all unfavourable differences as positive numbers.
3. Do not use the full contract value.
4. Keep brokerage, STT, GST, exchange charges, stamp duty, and other broker debits separate from the turnover figure.

## Option premium without double-counting

ICAI says premium received on sale of options is to be included in turnover. It also says that where the premium received is included for determining net profit, such net profit should not be separately included.

The safest practical reading for retail F&O reports is: do not count the same option premium twice. If your broker tax P&L already computes the option transaction result with premium included, reconcile that result to the ICAI favourable/unfavourable difference method instead of adding another premium line mechanically.

## Worked example

Assume these three F&O results before charges:

1. Nifty option profit: Rs. 12,000.
2. Bank Nifty option loss: Rs. 7,500.
3. Stock future profit: Rs. 2,000.

The source-verified turnover is Rs. 21,500. That is Rs. 12,000 plus Rs. 7,500 plus Rs. 2,000. If brokerage and taxes are Rs. 1,200, they affect the profit-and-loss computation, but they do not reduce this turnover number.

## Broker reports change; the ICAI method does not

Broker P&L formats are updated frequently and may include or exclude option premium differently across years. The defensible practice is to keep your own ICAI working paper and treat the broker file as input data, not the final answer.

## The audit threshold that is safe to state

**Under the 1961 Act (AY 2025-26 and earlier), s.44AB(a)** starts with the general rule: a person carrying on business must get accounts audited when total sales, turnover, or gross receipts in business exceed Rs. 1 crore in the previous year. The applicable ICAI guidance quotes the s.44AB(a) cash-condition proviso: where aggregate cash receipts and aggregate cash payments each do not exceed 5% of the relevant totals, the clause works as if "one crore rupees" were substituted by "ten crore rupees".

**Under the 2025 Act (AY 2026-27 onwards), s.63(1)** carries the same thresholds — ₹1 crore base, ₹10 crore where both cash tests are satisfied, ₹50 lakh for profession — into the new statute. Form 3CA/3CB/3CD is replaced by **Form 26** under the Income-tax (No. 2) Rules, 2026, and the first audit cycle under the new Act covers TY 2026-27 with a 30 Sep 2027 specified date.

That is why the Rs. 10 crore number should never be written as a blanket exemption. It depends on the cash receipt and cash payment conditions, and the underlying statutory anchor changes from s.44AB to s.63 from 1 Apr 2026. Listed F&O trades normally settle through broker and banking systems, but the filing position should still be checked from the ledger and books, not assumed from a headline.

> **Pinned official sources for the points above:** [CBDT Circulars (official index)](https://www.incometaxindia.gov.in/circulars); [CBDT: Income Tax Returns (notified forms)](https://www.incometaxindia.gov.in/income-tax-returns); [Income Tax e-Filing Portal: ITR downloads](https://www.incometax.gov.in/iec/foportal/downloads/income-tax-returns); [Income Tax e-Filing Portal: individual business/profession help](https://www.incometax.gov.in/iec/foportal/help/individual-business-profession).

## What to preserve before filing

Keep the broker tax P&L, trade-wise report, contract notes, ledger, bank statement, and a reconciliation between the broker result and your turnover working. The source-verified point is narrow but important: turnover is a compliance metric; taxable income is computed separately.

## Dual-citation framing (AY 2025-26 vs AY 2026-27)

This guide cites two statutes side-by-side because India is mid-transition.

- **AY 2025-26 (TY 2024-25) and earlier:** the **Income-tax Act, 1961** applies. Returns filed in 2025 follow 1961-Act section numbers (43(5), 44AA, 44AB, 44AD, 71, 72, 73, 74, 80, 139, 143, 271B).
- **AY 2026-27 (TY 2026-27) onwards:** the **Income-tax Act, 2025** (Act No. 30 of 2025, assented 21 Aug 2025, commenced 1 Apr 2026 per s.1(3)) applies, with the 1961 Act repealed by s.536. Successor section numbers are 2(31), 2(33), 58, 62, 63, 110, 111, 112, 113, 117, 263, 270, 408, 428. Forms move from 3CA/3CB/3CD to **Form 26** under the Income-tax (No. 2) Rules, 2026 (CBDT Notification 22/2026, in force 1 Apr 2026).

When a calendar date is not pinned to a CBDT circular below, treat the date as indicative and reconcile with the e-Filing utility before relying on it.

## FAQ

**1. Are broker turnover figures binding on the assessee?**
No. Statutory turnover is what the assessee can defend under ICAI methodology, not whatever a broker dashboard displays.

**2. Do brokers report turnover to the IT Department?**
Brokers report transactions through SFT/STT mechanisms, not a final ICAI-method turnover figure. Reconcile your AIS to your books before filing.

**3. Which broker report should I keep?**
Keep the Tax P&L, trade-wise report, contract notes, ledger and the charges report — at minimum.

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

