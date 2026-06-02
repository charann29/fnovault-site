---
title: "F&O Taxation & GSTR-9C Reconciliation: The Complete 2026 Guide"
primary_keyword: "GSTR-9C Column 5A multi-state turnover"
secondary_keywords: ["F&O tax audit turnover limit 2026","ICAI GN 2025 F&O turnover","Section 44AB tax audit F&O","F&O loss set off Section 71"]
meta_description: "Learn how to report PAN-level audited turnover in GSTR-9C Column 5A for multi-state registrations, plus 2026 Income Tax rules for F&O trading."
faq_schema:
  - q: "How is F&O turnover calculated for tax audit purposes in 2026?"
    a: "Per the ICAI 8th Edition Guidance Note (Aug 2022), F&O turnover is the sum of absolute profits and absolute losses for each trade. Premium received on options writing is no longer added separately."
  - q: "How do I report PAN-level audited turnover in Column 5A of GSTR-9C for multiple states?"
    a: "You must prepare a State-wise Trial Balance. Allocate the PAN-level turnover to each state. The sum of turnovers reported in Column 5A across all state GSTR-9Cs must exactly reconcile with your consolidated PAN-level audited financial statements."
  - q: "What is the tax audit threshold for F&O traders under Section 44AB?"
    a: "Under Section 44AB(a), the threshold is Rs 10 crore, provided cash receipts and payments do not exceed 5% of the total. Since F&O is 100% digital, this Rs 10 crore limit effectively applies."
  - q: "Can I set off F&O losses against my salary income?"
    a: "No. Under Section 71, F&O losses (which are non-speculative business losses per Section 43(5)) can be set off against any income in the same financial year EXCEPT salary income."
  - q: "What is the penalty for missing a tax audit for F&O trading?"
    a: "Under Section 271B (amended to a 'fee' status by Finance Act 2026 to reduce litigation), the fee is 0.5% of turnover or Rs 1,50,000, whichever is lower."
updated: "2026-05-29"
hub: "fno-turnover"
draft: false
publish_tier: "archive"
canonical_cluster: "turnover-calculation"
canonical_slug: "how-is-fo-turnover-calculated-for-income-tax-ay-2026-27-guide"
review_status: "pipeline_draft"
source_confidence: "needs_source_verification"
source_review_required: true
quality_notes: "Pipeline archive draft. Do not promote without dedupe and official source review."
noindex: false
lead_capture: "consolidation_report"
geo_answer: "For Indian F&O tax, turnover is generally calculated from favourable and unfavourable trade differences. It is not the full contract value, and option premium should not be double-counted when the trade result already captures it."
geo_sources:
  - title: "Income Tax e-Filing Portal: ITR forms and utilities"
    url: "https://www.incometax.gov.in/iec/foportal/downloads/income-tax-returns"
  - title: "ICAI: Guidance Note on Tax Audit under Section 44AB"
    url: "https://www.icai.org/post/guidance-note-on-tax-audit-under-section-44ab-of-the-income-tax-act-1961"
  - title: "Income Tax Department: Income-tax Rules, 1962"
    url: "https://www.incometaxindia.gov.in/income-tax-rules"
  - title: "Income Tax Department: CBDT notifications"
    url: "https://www.incometaxindia.gov.in/notifications"
  - title: "Income-tax Act, 1961 — India Code (consolidated PDF)"
    url: "https://www.indiacode.nic.in/bitstream/123456789/2435/1/a1961-43.pdf"

---

*Source basis: This research draft is checked against listed official sources where available. It is educational guidance, not personalized tax advice.*

If you search the web for "F&O turnover rules," you will find a glaring error: **every existing article focuses solely on Income Tax audits (Section 44AB/44AD) and completely ignores GST reconciliation.** 

But what happens when a proprietary trading firm, or a business owner who trades F&O alongside a taxable service business, operates across multiple states? How do you reconcile your consolidated PAN-level F&O turnover with your state-wise GST returns? 

Specifically, when your PAN-level financials are added together, **how should the audited turnover be reported in Column 5A of GSTR-9C for each State?**

In this comprehensive 2026 guide, we will bridge this gap. We will walk step-by-step through allocating PAN-level audited turnover in GSTR-9C, and then break down the definitive Income Tax rules for F&O traders based on the latest Finance Act 2026 updates and ICAI guidelines.

---

## The GSTR-9C Dilemma: Reporting PAN-Level Turnover in Column 5A

Securities (including F&O) are classified as neither goods nor services under GST law. Therefore, F&O trading itself does not attract GST. However, if you hold a GST registration for another business vertical (e.g., IT services, brokerage, or consulting) under the same PAN, your audited financial statements will include your F&O turnover.

Column 5A of GSTR-9C requires you to report the *"Turnover (including exports) as per audited financial statements for the State / UT."* 

When you have a single PAN but multiple state GST registrations (GSTINs), your statutory audit is conducted at the PAN level. Here is how you must derive and report the State-wise audited turnover.

### Step 1: Prepare State-Wise Trial Balances
You cannot arbitrarily split your PAN-level turnover. You must extract State-wise trial balances from your accounting software. Every revenue ledger—including your F&O trading turnover—must be mapped to a specific state (usually the Head Office state for centralized trading activities).

### Step 2: Allocate to Column 5A
Report the turnover specific to that state's trial balance in Column 5A of that state's GSTR-9C. 

**The Golden Rule:** The sum of turnovers reported in Column 5A of GSTR-9C across *all* States must perfectly reconcile with the total consolidated turnover in your PAN-level audited financial statements.

### Step 3: Handle Inter-State Stock/Service Transfers
This is where most accountants stumble. Inter-state branch transfers (Schedule I deemed supplies) are taxable under GST and will appear in your GSTR-9. However, these transfers are eliminated during PAN-level consolidation and do *not* form part of your financial ledger turnover. 

**Do not include branch transfers in Column 5A.** Instead, Column 5A should strictly match the financial trial balance. You will add these inter-state transfers later in **Column 5D** (Deemed Supply under Schedule I) of GSTR-9C to reconcile your financial turnover with your GST turnover.

### Practical Example: Multi-State Reconciliation
Let’s assume "Alpha Tech & Trade" has a PAN-level audited turnover of **Rs 12 Crore**.
*   **F&O Trading Turnover:** Rs 8 Crore (Managed from Maharashtra HO)
*   **IT Services (Maharashtra):** Rs 3 Crore
*   **IT Services (Karnataka):** Rs 1 Crore
*   *Inter-state service transfer (MH to KA):* Rs 50 Lakhs (Eliminated in PAN financials).

**How to report in GSTR-9C Column 5A:**
*   **Maharashtra GSTR-9C (Col 5A):** Rs 11 Crore (Rs 8 Cr F&O + Rs 3 Cr IT Services).
*   **Karnataka GSTR-9C (Col 5A):** Rs 1 Crore (IT Services).
*   *Total Col 5A across all states = Rs 12 Crore (Matches PAN-level audited P&L).*
*   The Rs 50 Lakh branch transfer is reported in Column 5D of the Maharashtra GSTR-9C, bridging the gap between the financial turnover and the GST liability.

---

## Income Tax: Calculating F&O Turnover Correctly

Traders often ask their brokers to add a "Turnover" column to their trading watchlists. In recent community forums, users have requested features like: *"Add F&O stocks in readymade watchlists... and give us an extra column for Turnover & OI change %."* 

While tracking trading volume is great for market analysis, **tax turnover is calculated entirely differently.**

### The ICAI 8th Edition Formula
Per the ICAI 8th Edition Guidance Note on Tax Audit u/s 44AB (issued 19 August 2022), F&O turnover is calculated as follows:
**F&O Turnover = Sum of Absolute Profits + Sum of Absolute Losses for each trade.**

*Crucial Note:* Premium received on options writing is **NOT** added separately to the turnover. This was a major point of confusion in older guidelines, but the 8th Edition explicitly clarified that the absolute profit/loss calculation already accounts for the premium.

---

## Tax Audit Thresholds for F&O (Section 44AB & 44AD)

Once you have your absolute turnover, you must determine if a tax audit is mandatory.

### The Rs 10 Crore Basic Threshold (Section 44AB)
Under Section 44AB(a) of the Income Tax Act, 1961, a tax audit applies if business turnover exceeds Rs 1 crore. However, this threshold is raised to **Rs 10 crore** IF your cash receipts AND cash payments each do not exceed 5% of the total. 

Since F&O trading is 100% digital and routed through bank accounts, the Rs 10 crore threshold is effectively applicable to all retail F&O traders.

### The Presumptive Taxation Route (Section 44AD)
If your turnover is under Rs 3 crore (limit raised from Rs 2 crore via Finance Act 2023, effective FY 2023-24 onwards, subject to the 5% cash limit), you can opt for presumptive taxation under Section 44AD. You declare 6% of your turnover as profit and bypass detailed bookkeeping.

### The Section 44AB(e) "Lock-in" Trap
Beware of Section 44AB(e) read with Section 44AD(4). If you opted for 44AD presumptive taxation in *any of the last 5 years* and decide to opt out this year (e.g., because you incurred an F&O loss or your profit is below 6%), **a tax audit becomes mandatory** if your total income exceeds the basic exemption limit. Furthermore, you are barred from re-entering the 44AD scheme for the next 5 years.

---

## Classification, Set-Off, and Carry Forward of F&O Losses

F&O trading is highly volatile, and handling losses correctly is vital for tax efficiency.

### Non-Speculative Business Income
Under Section 43(5) proviso (d), F&O trading on a recognized stock exchange is classified as **NON-[speculative business income](/articles/fo-and-intraday-loss-set-off-rules-can-you-adjust-losses-against-speculative-inc/)**. (Note: Intraday equity trading without delivery remains speculative). Because they are distinct, they are taxed and set off separately.

### Same-Year Set-Off (Section 71)
Under Section 71, an F&O loss can be set off against almost any other income in the same financial year—including interest income, rental income, capital gains, or other business income. 
**The only exception:** You CANNOT [set off F&O losses against Salary](/articles/can-you-set-off-fo-losses-against-salary-income-2026-guide/) income.

### Carry Forward (Section 72)
If you cannot fully set off your F&O loss in the current year, Section 72 allows you to carry it forward for **8 assessment years**. However, carried-forward business losses can only be set off against *business income* in future years. 

*Warning:* You must file your ITR before the due date to preserve the right to carry forward losses.

---

## 2026 Compliance: ITR Forms, Due Dates, and Fees

### Which ITR Form to File?
F&O traders must file **ITR-3**. 
You can only file ITR-4 if you are opting for 44AD presumptive taxation AND you have no other conditions that mandate ITR-3 (such as total income above Rs 50 lakh, foreign assets, capital gains, multiple house properties, directorships, or unlisted equity holdings).

### Books of Account (Section 44AA)
Under Section 44AA, F&O traders must maintain books of account if their income from business exceeds Rs 1.2 lakh OR their turnover exceeds Rs 10 lakh in any of the last 3 years.

### AY 2026-27 Due Dates
The Finance Act 2026 introduced critical changes to filing deadlines. Ensure you verify these against the latest CBDT notifications:
*   **ITR-3 (Non-Audit):** Due 31 August 2026 (Extended from the traditional 31 July deadline via Finance Act 2026).
*   **Tax Audit Report (Form 3CA/3CB-3CD):** Due 30 September 2026 for FY 2025-26.
*   **ITR-3 (With Audit):** Due 31 October 2026.

### Section 271B: Penalty to "Fee"
Missing your tax audit deadline is expensive. The levy under Section 271B is **0.5% of turnover OR Rs 1,50,000, whichever is LOWER.** 
*2026 Update:* Finance Act 2026 converted this from a "penalty" to a "fee" status. While the amount remains unchanged, this reclassification drastically reduces litigation, meaning the tax department can levy it automatically without a lengthy show-cause hearing.

---

## Frequently Asked Questions (FAQ)

**[How is F&O turnover calculated](/articles/how-is-fo-turnover-calculated-for-income-tax-ay-2026-27-guide/) for tax audit purposes in 2026?**
Per the ICAI 8th Edition Guidance Note on Tax Audit u/s 44AB (issued 19 August 2022), F&O turnover is the sum of absolute profits and absolute losses for each trade. Premium received on options writing is NOT added separately.

**How do I report PAN-level audited turnover in Column 5A of GSTR-9C for multiple states?**
You must prepare a State-wise Trial Balance. Allocate the PAN-level turnover to each state based on these ledgers. The sum of turnovers reported in Column 5A across all state GSTR-9Cs must exactly reconcile with your consolidated PAN-level audited financial statements. Inter-state transfers should be excluded from 5A and reported in 5D.

**What is the tax audit threshold for F&O traders under Section 44AB?**
Under Section 44AB(a), the tax audit threshold is Rs 10 crore, provided cash receipts and cash payments each do not exceed 5% of the total. Since F&O trading is 100% digital, this Rs 10 crore limit is effectively applicable.

**Can I set off F&O losses against my salary income?**
No. Under Section 71, F&O losses (which are non-speculative business losses per Section 43(5)) can be set off against any income in the same financial year EXCEPT salary income. They can be carried forward for 8 years under Section 72.

**What is the penalty for missing a tax audit for F&O trading?**
Under Section 271B (which was amended from a 'penalty' to a 'fee' status by Finance Act 2026 to reduce litigation), the fee for failing to get accounts audited is 0.5% of turnover or Rs 1,50,000, whichever is lower.

---

## Official sources

<!-- bulk-citation-block:v1 -->

*Source basis: The references below point to the official Indian tax sources used to inform this article. The article has not completed our full source-verification review; treat it as educational guidance only and consult a qualified Chartered Accountant before acting on it.*

- [Income Tax e-Filing Portal: ITR forms and utilities](https://www.incometax.gov.in/iec/foportal/downloads/income-tax-returns)
- [ICAI: Guidance Note on Tax Audit under Section 44AB](https://www.icai.org/post/guidance-note-on-tax-audit-under-section-44ab-of-the-income-tax-act-1961)
- [Income Tax Department: Income-tax Rules, 1962](https://www.incometaxindia.gov.in/income-tax-rules)
- [Income Tax Department: CBDT notifications](https://www.incometaxindia.gov.in/notifications)
- [Income-tax Act, 1961 — India Code (consolidated PDF)](https://www.indiacode.nic.in/bitstream/123456789/2435/1/a1961-43.pdf)

