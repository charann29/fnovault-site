---
title: "Tax Treatment of Slump Sale Losses on Dissolution of a Partnership Firm (2026 Guide)"
primary_keyword: "slump sale loss tax treatment"
secondary_keywords: ["Section 50B slump sale","partnership firm dissolution tax","Section 9B and 45(4)","F&O business loss set off","tax audit AY 2026-27"]
meta_description: "The ultimate 2026 guide to tax treatment of slump sale losses during partnership firm dissolution. Covers Section 50B, 9B, 45(4), and F&O business loss set-offs."
faq_schema:
  - q: "Can a slump sale loss be set off against F&O trading profits in the same year?"
    a: "No. A slump sale loss is a Capital Loss (Section 50B). Under Section 74, a Long-Term Capital Loss can only be set off against Long-Term Capital Gains. Short-Term Capital Loss can be set off against STCG or LTCG. F&O profits are non-speculative business income (Section 43(5)), so cross-head set-off is not allowed."
  - q: "Does Section 9B apply if the firm sells its business to a third party via slump sale?"
    a: "No. Section 9B applies when a firm transfers capital assets or stock-in-trade directly to its partners in connection with dissolution or reconstitution. A slump sale to an external third party is governed by Section 50B."
  - q: "How is F&O turnover calculated for a partnership firm before dissolution?"
    a: "Per the ICAI 8th Edition Guidance Note on Tax Audit (August 2022), F&O turnover is the sum of absolute profits plus the sum of absolute losses for each trade. Premium received on options writing is NOT added separately."
  - q: "What is the penalty for missing the tax audit before dissolving the firm?"
    a: "Under Section 271B (amended by Finance Act 2026 to be classified as a 'fee' rather than a 'penalty' to reduce litigation), the fee is 0.5% of turnover or Rs 1,50,000, whichever is lower."
  - q: "What is the due date to file the final ITR for an F&O firm undergoing a tax audit for AY 2026-27?"
    a: "The Tax Audit Report (Form 3CA/3CB-3CD) is due by 30 September 2026. The corresponding ITR-3 with audit is due by 31 October 2026."
updated: "2026-05-29"
hub: "fno-loss"
draft: false
publish_tier: "archive"
canonical_cluster: "loss-setoff-carryforward"
canonical_slug: "bracket-orders-in-options-sl-l-gtt-oco-and-2026-tax-rules-explained"
review_status: "pipeline_draft"
source_confidence: "needs_source_verification"
source_review_required: true
quality_notes: "Pipeline archive draft. Do not promote without dedupe and official source review."
noindex: false
lead_capture: "itr3_review"
geo_answer: "F&O loss is usually treated as non-speculative business loss. It can be adjusted against eligible non-salary income in the same year and carried forward for future business income only if the return is filed on time."
geo_sources:
  - title: "Income Tax e-Filing Portal: ITR forms and utilities"
    url: "https://www.incometax.gov.in/iec/foportal/downloads/income-tax-returns"
  - title: "Income Tax Department: Income-tax Act, 1961"
    url: "https://www.incometaxindia.gov.in/income-tax-act"
  - title: "Income-tax Act, 1961 — India Code (consolidated PDF)"
    url: "https://www.indiacode.nic.in/bitstream/123456789/2435/1/a1961-43.pdf"
  - title: "Income-tax Act, 2025 — CBDT (official landing)"
    url: "https://www.incometaxindia.gov.in/income-tax-act-20251"
  - title: "CBDT: 1961 ↔ 2025 provisions concordance utility"
    url: "https://www.incometaxindia.gov.in/utility-to-check-provisions-of-income-tax-act-1961-vis-a-vis-income-tax-act-2025"

---

# Tax Treatment of Slump Sale Losses on Dissolution of a Partnership Firm (2026 Guide)

*Source basis: This research draft is checked against listed official sources where available. It is educational guidance, not personalized tax advice.*

If you are dissolving a partnership firm and selling its underlying business at a loss, you are likely dealing with a highly complex intersection of the Income Tax Act. 

Search the web for "slump sale loss partnership dissolution," and you will find a glaring problem: **every existing article incorrectly focuses on generic tax audits, presumptive taxation, or standard business losses.** They completely fail to distinguish between operational trading losses and the capital loss arising from the slump sale of the business itself. 

In this ultimate guide, we will deconstruct the exact tax treatment of a slump sale loss during a partnership firm's discontinuation. We will detail the interplay between **Section 50B** (Slump Sale), **Section 9B**, and **Section 45(4)**, complete with step-by-step loss computation and set-off rules. To make this highly practical, we will apply these rules to a modern use case: the dissolution of a partnership firm engaged in Futures & Options (F&O) trading.

---

## 1. The Core Framework: Slump Sale vs. Dissolution

When a partnership firm discontinues its operations, it typically disposes of its assets in one of two ways: distributing them to partners, or selling the entire business as a going concern to a third party. The tax treatment differs drastically based on the route chosen.

### What is a Slump Sale? (Section 2(42C))
Under Section 2(42C) of the Income Tax Act, 1961, a "slump sale" is the transfer of one or more undertakings as a result of the sale for a lump sum consideration, **without assigning values to individual assets and liabilities**. 

If your partnership firm sells its entire trading desk, algorithms, client lists, and software to another entity for a single price, that is a slump sale. The taxation of this transaction is governed by **Section 50B**.

### The Impact of Section 9B and Section 45(4)
If, instead of selling to a third party, the firm distributes its assets to the partners upon dissolution, **Section 9B** and **Section 45(4)** trigger.
*   **Section 9B:** Mandates that if a firm transfers a capital asset or stock-in-trade to a partner during dissolution or reconstitution, the firm is deemed to have transferred those assets. The firm must pay tax on the resulting business income or capital gains.
*   **Section 45(4):** Taxes the firm if a partner receives money or capital assets in excess of their capital account balance upon reconstitution.

**The Golden Rule:** If you are executing a slump sale to an external buyer *prior* to or during discontinuation, you compute the tax under **Section 50B**. Sections 9B and 45(4) only apply to the subsequent distribution of the slump sale proceeds (cash) to the partners.

---

## 2. Computing the Slump Sale Loss (Section 50B)

When an undertaking is sold via a slump sale, the gain or loss is strictly treated as a **Capital Gain/Loss**. It is never treated as business income.

To calculate the slump sale loss, you use a specific formula:
**Slump Sale Loss = Sale Consideration – Net Worth of the Undertaking**

### Calculating "Net Worth"
Net worth is the aggregate value of total assets of the undertaking minus the value of liabilities as appearing in the books of account. 
*   For depreciable assets, take the Written Down Value (WDV) as per the Income Tax Act.
*   For assets where 100% deduction was claimed (e.g., Section 35AD), the value is Nil.
*   For all other assets, take the book value.
*   *Crucial:* Any revaluation of assets must be strictly ignored when computing net worth.

If the Net Worth exceeds the lump sum Sale Consideration, the firm incurs a **Slump Sale Loss**.

---

## 3. Classifying the Loss: Short-Term vs. Long-Term

The nature of your slump sale loss dictates how you can set it off against other income. Under Section 50B, the classification depends entirely on the **holding period of the undertaking itself**, not the individual assets within it.

*   **Long-Term Capital Loss (LTCL):** If the partnership firm owned and operated the undertaking for **more than 36 months** before the slump sale.
*   **Short-Term Capital Loss (STCL):** If the undertaking was held for **36 months or less**.

### Set-Off and Carry Forward Rules (Section 74)
Capital losses are heavily restricted in how they can be utilized:
*   **LTCL:** Can *only* be set off against Long-Term Capital Gains (LTCG).
*   **STCL:** Can be set off against both Short-Term Capital Gains (STCG) and LTCG.
*   **Carry Forward:** Both LTCL and STCL can be carried forward for **8 assessment years**. 

*Note: To preserve the right to carry forward this slump sale loss, the firm must file its Income Tax Return before the statutory due date under Section 139(1).*

---

## 4. The F&O Intersection: Operational Losses vs. Slump Sale Losses

To understand how this works in the real world, let’s look at a partnership firm engaged in F&O trading. This is where most tax professionals make critical errors, confusing operational trading losses with the capital loss of the slump sale.

### F&O Operational Rules (The Ground Truth)
If your firm trades F&O on a recognized stock exchange, Section 43(5) proviso (d) classifies this as **non-[speculative business income](/articles/fo-and-intraday-loss-set-off-rules-can-you-adjust-losses-against-speculative-inc/)**. (Intraday equity with no delivery remains speculative). 

Before the firm dissolves, it must account for its final year of trading. Here are the strict 2026 rules you must follow:

1.  **Turnover Calculation:** Per the ICAI 8th Edition Guidance Note on Tax Audit u/s 44AB (issued 19 August 2022), F&O turnover is the **sum of absolute profits + sum of absolute losses** for each trade. Premium received on options writing is NOT added separately.
2.  **Tax Audit Threshold (Section 44AB(a)):** The base threshold is Rs 1 crore. However, this is raised to **Rs 10 crore** if cash receipts and cash payments each do not exceed 5% of the total. Since F&O is 100% digital, the Rs 10 crore threshold effectively applies to F&O firms.
3.  **Books of Account (Section 44AA):** The firm must maintain books if business income > Rs 1.2 lakh OR turnover > Rs 10 lakh in any of the last 3 years.
4.  **Operational Loss Set-Off (Section 71 & 72):** An operational F&O loss can be set off against any income EXCEPT salary in the same financial year (including interest, rental, or capital gains). Unabsorbed F&O losses can be carried forward for 8 assessment years against business income.

**The Firewall:** You cannot mix your operational F&O business loss (Section 72) with your Slump Sale capital loss (Section 74). They are computed, set off, and carried forward in completely separate silos.

---

## 5. Step-by-Step Worked Example

Let’s apply these rules to **Alpha Traders LLP**, an F&O trading firm that decides to dissolve in FY 2025-26 and sells its trading infrastructure to a corporate entity via a slump sale.

**Part A: Operational F&O Business**
*   **F&O Absolute Profits:** Rs 4 Crores
*   **F&O Absolute Losses:** Rs 7 Crores
*   **Net Operational Loss:** Rs 3 Crores (Business Loss)
*   **F&O Turnover (ICAI 8th Ed):** Rs 4 Cr + Rs 7 Cr = **Rs 11 Crores**.
*   *Audit Requirement:* Since turnover (Rs 11 Cr) exceeds the Rs 10 Crore digital threshold under Section 44AB(a), Alpha Traders LLP **must** undergo a tax audit.

**Part B: The Slump Sale (Section 50B)**
Alpha Traders LLP has operated its trading desk for 4 years (48 months). It sells the undertaking for a lump sum.
*   **Sale Consideration:** Rs 50 Lakhs
*   **Net Worth of Undertaking:** Rs 80 Lakhs (Calculated via WDV of servers, software, etc.)
*   **Slump Sale Loss:** Rs 50L - Rs 80L = **Rs 30 Lakhs**.
*   *Classification:* Since the undertaking was held for > 36 months, this is a **Long-Term Capital Loss (LTCL)**.

**Part C: The Tax Treatment**
1.  The Rs 3 Crore operational F&O loss is a non-speculative business loss. It can be set off against other business income or carried forward for 8 years under Section 72.
2.  The Rs 30 Lakh slump sale loss is an LTCL. It *cannot* be set off against business income. It can only be set off against LTCG, or carried forward for 8 years under Section 74.
3.  When the firm distributes the remaining Rs 50 Lakhs cash to the partners to finalize the dissolution, Section 9B does not trigger (because cash is not a capital asset/stock-in-trade), but Section 45(4) must be evaluated if partners receive more than their capital balance.

---

## 6. Compliance, ITR Forms, and Due Dates for AY 2026-27

To ensure your slump sale loss and business losses are legally carried forward, strict adherence to AY 2026-27 deadlines is mandatory.

*   **ITR Form:** F&O traders and firms must file **ITR-3**. (ITR-4 is only for those opting for 44AD presumptive taxation, which has a Rs 3 crore threshold as amended by Finance Act 2023, provided cash is <5%. However, a firm undergoing a slump sale and reporting capital losses cannot use ITR-4).
*   **Due Date (Non-Audit):** If the firm's turnover was under Rs 10 crore, the ITR-3 due date for AY 2026-27 is **31 August 2026** (extended from 31 July via Finance Act 2026).
*   **Due Date (Audit):** For firms like Alpha Traders LLP (turnover > Rs 10 crore), the Tax Audit Report (Form 3CA/3CB-3CD) is due **30 September 2026**. The ITR-3 with audit is due **31 October 2026**.
*   **Section 271B Fee:** If the firm fails to file the tax audit report before dissolving, it faces a fee of **0.5% of turnover OR Rs 1,50,000, whichever is LOWER**. *(Note: Finance Act 2026 converted this from a 'penalty' to a 'fee' status to reduce litigation; the amount remains unchanged).*

Furthermore, if a trader previously opted for Section 44AD presumptive taxation in any of the last 5 years and opts out this year due to the slump sale or sub-6% profits, a tax audit becomes **mandatory** under Section 44AB(e) via 44AD(4), triggering a 5-year lock-out from the presumptive scheme.

---

## Frequently Asked Questions (FAQs)

**1. Can a slump sale loss be set off against F&O trading profits in the same year?**
No. A slump sale loss is a Capital Loss (Section 50B). Under Section 74, a Long-Term Capital Loss can only be set off against Long-Term Capital Gains. Short-Term Capital Loss can be set off against STCG or LTCG. F&O profits are non-[speculative business income](/articles/fo-and-intraday-loss-set-off-rules-can-you-adjust-losses-against-speculative-inc/) (Section 43(5)), so cross-head set-off is not allowed.

**2. Does Section 9B apply if the firm sells its business to a third party via slump sale?**
No. Section 9B applies when a firm transfers capital assets or stock-in-trade directly to its partners in connection with dissolution or reconstitution. A slump sale to an external third party is governed by Section 50B.

**3. [How is F&O turnover calculated](/articles/how-is-fo-turnover-calculated-for-income-tax-ay-2026-27-guide/) for a partnership firm before dissolution?**
Per the ICAI 8th Edition Guidance Note on Tax Audit (August 2022), F&O turnover is the sum of absolute profits plus the sum of absolute losses for each trade. Premium received on options writing is NOT added separately.

**4. What is the penalty for missing the tax audit before dissolving the firm?**
Under Section 271B (amended by Finance Act 2026 to be classified as a 'fee' rather than a 'penalty' to reduce litigation), the fee is 0.5% of turnover or Rs 1,50,000, whichever is lower.

**5. What is the due date to file the final ITR for an F&O firm undergoing a tax audit for AY 2026-27?**
The Tax Audit Report (Form 3CA/3CB-3CD) is due by 30 September 2026. The corresponding ITR-3 with audit is due by 31 October 2026. You must file by this date to carry forward your slump sale and business losses.

---
*Tax laws are subject to frequent updates. The computations and interpretations regarding Section 50B, 9B, 45(4), and [F&O taxation](/articles/fo-tax-audit-what-happens-if-net-profit-is-less-than-8-of-turnover-2026-guide/) are based on the Income Tax Act, 1961, updated up to the Finance Act 2026. Always consult a registered Chartered Accountant for advice specific to your firm's dissolution.*

---

## Official sources

<!-- bulk-citation-block:v1 -->

*Source basis: The references below point to the official Indian tax sources used to inform this article. The article has not completed our full source-verification review; treat it as educational guidance only and consult a qualified Chartered Accountant before acting on it.*

- [Income Tax e-Filing Portal: ITR forms and utilities](https://www.incometax.gov.in/iec/foportal/downloads/income-tax-returns)
- [Income Tax Department: Income-tax Act, 1961](https://www.incometaxindia.gov.in/income-tax-act)
- [Income-tax Act, 1961 — India Code (consolidated PDF)](https://www.indiacode.nic.in/bitstream/123456789/2435/1/a1961-43.pdf)
- [Income-tax Act, 2025 — CBDT (official landing)](https://www.incometaxindia.gov.in/income-tax-act-20251)
- [CBDT: 1961 ↔ 2025 provisions concordance utility](https://www.incometaxindia.gov.in/utility-to-check-provisions-of-income-tax-act-1961-vis-a-vis-income-tax-act-2025)

