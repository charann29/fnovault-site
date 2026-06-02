---
title: "AIS Offline Transfer for F&O Traders: How to Report Off-Market Share Transfers (AY 2026-27)"
primary_keyword: "AIS offline transfer F&O"
secondary_keywords: ["off-market transfer AIS", "AIS feedback F&O", "ITR-3 AIS reconciliation"]
meta_description: "Source-verified guide to reconciling AIS off-market/offline transfer entries with the broker tax P&L when filing ITR-3 for F&O income."
faq_schema:
  - q: "Does an off-market transfer create capital gains?"
    a: "Not by itself when the transfer is between accounts of the same owner. AIS feedback should be used to clarify the nature of the transfer."
  - q: "Does AIS replace the broker tax P&L?"
    a: "No. AIS is third-party reported data; the broker tax P&L plus trade-wise report is the basis for F&O turnover and business income."
  - q: "Does this change under the 2025 Act?"
    a: "No. AIS/TIS portal mechanics are procedural and continue across the 1961-to-2025 Act transition."
updated: "2026-05-30"
hub: "itr-3"
draft: false
publish_tier: "review_candidate"
canonical_cluster: "broker-ais-reconciliation"
canonical_slug: "ais-offline-transfer-fo-taxation-how-to-report-off-market-share-transfers-in-itr"
review_status: "source_verified"
source_confidence: "high"
source_review_required: false
quality_notes: "Source verified against pinned official source evidence. Keep indexable while source excerpts remain current."
noindex: false
lead_capture: "consolidation_report"
geo_answer: "F&O trading is generally reported as business income in ITR-3, not as salary income or simple capital gains. The return must also consider other income sources before filing because F&O is only one schedule inside the full ITR."
geo_sources:
  - title: "Income Tax e-Filing Portal: ITR forms and utilities"
    url: "https://www.incometax.gov.in/iec/foportal/downloads/income-tax-returns"
  - title: "Income Tax Department: Income-tax Act, 1961"
    url: "https://www.incometaxindia.gov.in/income-tax-act"
  - title: "India Code: Income-tax Act, 1961 PDF"
    url: "https://www.indiacode.nic.in/bitstream/123456789/2435/1/a1961-43.pdf"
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

An "offline transfer" AIS line is an off-market depository transfer reported by the depository. It does not itself create F&O business income, but a mismatch between AIS and the broker P&L should be resolved via [AIS feedback](/articles/how-to-rectify-incorrect-entries-in-ais-a-step-by-step-guide-for-fo-traders-ay-2/) before filing [ITR-3](/itr-3-for-traders/).

The Annual Information Statement (AIS) and Taxpayer Information Summary (TIS) on the Income Tax e-Filing portal are not a substitute for your broker tax P&L. AIS is built from SFT reports, TDS returns, GST reports, and similar third-party feeds. For F&O traders, AIS often lags the broker P&L, may carry off-market lines, and rarely shows the ICAI-method [F&O turnover](/fno-turnover/) figure.

## What AIS actually contains for F&O traders

For F&O reporting, the items most relevant to a trader's AIS are securities transactions reported under SFT codes, off-market transfer entries (where applicable), and broker-side cash inflows/outflows. The portal's own help pages describe AIS as comprehensive information across multiple categories, but they also confirm that taxpayers can submit feedback if any AIS entry is incorrect.

That feedback mechanism matters. If AIS shows an off-market transfer that is genuinely yours but was tagged incorrectly, or shows a duplicated entry, the right step is to submit AIS feedback rather than ignore it and risk a mismatch query later.

## Reconciling AIS with the broker tax P&L

The reliable reconciliation for an F&O trader is:

1. Pull the broker tax P&L (Zerodha, Upstox, Groww, etc.) for the financial year.
2. Pull AIS and TIS from the e-Filing portal.
3. Compute F&O turnover using the ICAI Revised 2025 turnover method from the broker trade-wise report — not from AIS.
4. For each AIS line item not reflected in the broker tax P&L, decide whether to accept, partially accept, or deny via AIS feedback.
5. Preserve a one-page reconciliation note showing how the broker P&L number maps to the ITR-3 schedules.

## AIS feedback options for off-market lines

The portal lets you mark an AIS line as Information is correct, Transfer not in the nature of sale, Income is not taxable, Information is duplicate, or Information denied. For a genuine self-transfer (one demat to another in the same name), the typical position is "Transfer not in the nature of sale".

> **Pinned official sources for the points above:** [CBDT Circulars (official index)](https://www.incometaxindia.gov.in/circulars); [CBDT: Income Tax Returns (notified forms)](https://www.incometaxindia.gov.in/income-tax-returns); [Income Tax e-Filing Portal: ITR downloads](https://www.incometax.gov.in/iec/foportal/downloads/income-tax-returns); [Income Tax e-Filing Portal: individual business/profession help](https://www.incometax.gov.in/iec/foportal/help/individual-business-profession).

## Why AIS alone cannot decide your filing position

AIS is a tool to help the taxpayer and the department compare numbers. It is not a statutory computation of business income. The pinned position is that:

- F&O is **non-speculative business income** under 1961 Act s.43(5) proviso (d) / 2025 Act s.2(31)(a) read with s.2(33).
- Turnover for tax-audit purposes follows the **ICAI Guidance Note (Aug 2022 revision)** — favourable + unfavourable differences — not contract value, not AIS aggregates.
- Audit applicability is tested under 1961 Act s.44AB / 2025 Act s.63, not by whether AIS shows a number.

If AIS and the broker P&L disagree, the broker tax P&L plus the trade-wise report (with a clean reconciliation) is the defensible filing basis. AIS feedback should be used to correct genuinely wrong AIS entries, not to backfit the broker number to AIS.

## Dual-citation framing (AY 2025-26 vs AY 2026-27)

This guide cites two statutes side-by-side because India is mid-transition.

- **AY 2025-26 (TY 2024-25) and earlier:** the **Income-tax Act, 1961** applies. Returns filed in 2025 follow 1961-Act section numbers (43(5), 44AA, 44AB, 44AD, 71, 72, 73, 74, 80, 139, 143, 271B).
- **AY 2026-27 (TY 2026-27) onwards:** the **Income-tax Act, 2025** (Act No. 30 of 2025, assented 21 Aug 2025, commenced 1 Apr 2026 per s.1(3)) applies, with the 1961 Act repealed by s.536. Successor section numbers are 2(31), 2(33), 58, 62, 63, 110, 111, 112, 113, 117, 263, 270, 408, 428. Forms move from 3CA/3CB/3CD to **Form 26** under the Income-tax (No. 2) Rules, 2026 (CBDT Notification 22/2026, in force 1 Apr 2026).

When a calendar date is not pinned to a CBDT circular below, treat the date as indicative and reconcile with the e-Filing utility before relying on it.

## FAQ

**1. Does an off-market transfer create capital gains?**
Not by itself when the transfer is between accounts of the same owner. AIS feedback should be used to clarify the nature of the transfer.

**2. Does AIS replace the broker tax P&L?**
No. AIS is third-party reported data; the broker tax P&L plus trade-wise report is the basis for F&O turnover and business income.

**3. Does this change under the 2025 Act?**
No. AIS/TIS portal mechanics are procedural and continue across the 1961-to-2025 Act transition.

---

## Official sources

<!-- bulk-citation-block:v1 -->

*Source basis: This article is checked against the official documents listed below. It is educational guidance, not personalised tax advice.*

- [Income Tax e-Filing Portal: ITR forms and utilities](https://www.incometax.gov.in/iec/foportal/downloads/income-tax-returns)
- [Income Tax Department: Income-tax Act, 1961](https://www.incometaxindia.gov.in/income-tax-act)
- [India Code: Income-tax Act, 1961 PDF](https://www.indiacode.nic.in/bitstream/123456789/2435/1/a1961-43.pdf)
- [Income Tax Department: Income-tax Rules, 1962](https://www.incometaxindia.gov.in/income-tax-rules)
- [Income Tax Department: CBDT notifications](https://www.incometaxindia.gov.in/notifications)
- [Income Tax Department: Finance Acts](https://www.incometaxindia.gov.in/finance-acts)
- [Income Tax Department: CBDT circulars](https://www.incometaxindia.gov.in/circulars)

