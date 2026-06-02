---
title: "Filing ITR-3 with Balance Sheet & P&L Without a Tax Audit: Rules, Thresholds, and Step-by-Step Process"
primary_keyword: "file ITR 3 with balance sheet without audit"
secondary_keywords: ["F&O tax audit applicability","Section 44AA vs 44AB","ITR 3 F&O loss reporting","F&O turnover calculation 2026"]
meta_description: "Learn how to legally file ITR-3 with a Balance Sheet and P&L without a tax audit. We decode Section 44AA, Section 44AB, F&O turnover rules, and AY 2026-27 deadlines."
faq_schema:
  - q: "Can I file ITR-3 with a Balance Sheet and P&L without getting a tax audit?"
    a: "Yes, absolutely. If your F&O turnover is below Rs. 10 crore (since trades are 100% digital) and you haven't broken the Section 44AD(4) presumptive taxation lock-in, you can maintain books of account (Balance Sheet and P&L) under Section 44AA and file ITR-3 without triggering a mandatory tax audit under Section 44AB."
  - q: "Does declaring an F&O loss mean I automatically need a tax audit?"
    a: "No. Declaring an F&O loss does not automatically trigger a tax audit. An audit for a loss is only mandatory under Section 44AB(e) if you opted for the Section 44AD presumptive scheme in any of the previous 5 years, are opting out this year by declaring a loss or sub-6% profit, AND your total income exceeds the basic exemption limit."
  - q: "How is F&O turnover calculated for AY 2026-27?"
    a: "As per the ICAI 8th Edition Guidance Note on Tax Audit (August 2022), F&O turnover is the sum of absolute profits plus the sum of absolute losses for each trade. The premium received on options writing is NOT added separately."
  - q: "My broker (like Zerodha or Upstox) only gives a Tax P&L. How do I get a Balance Sheet for ITR-3?"
    a: "Brokers cannot provide a complete Balance Sheet because they don't know your bank balances or outside liabilities. You must build it yourself. Your Assets will include your trading ledger balance, bank balance, and investments. Your Liabilities will include your trading capital (Opening Capital + Net Profit/Loss - Withdrawals)."
  - q: "What is the due date for filing ITR-3 without an audit for AY 2026-27?"
    a: "For AY 2026-27, the due date to file a non-audit ITR-3 has been extended to 31 August 2026 (via Finance Act 2026). You must file by this date to carry forward your F&O losses for 8 years under Section 72."
updated: "2026-05-29"
hub: "fno-tax-audit"
draft: false
publish_tier: "review_candidate"
canonical_cluster: "itr-3-filing"
canonical_slug: "filing-itr-3-with-balance-sheet-pl-without-a-tax-audit-rules-thresholds-and-step"
review_status: "pending_source_review"
source_confidence: "needs_source_verification"
source_review_required: true
quality_notes: "Selected for the first source verification batch. Keep noindex until official source excerpts are pinned."
noindex: false
lead_capture: "itr3_review"
geo_answer: "For Indian F&O tax, turnover is generally calculated from favourable and unfavourable trade differences. It is not the full contract value, and option premium should not be double-counted when the trade result already captures it."
geo_sources:
  - title: "Income Tax e-Filing Portal: ITR forms and utilities"
    url: "https://www.incometax.gov.in/iec/foportal/downloads/income-tax-returns"
  - title: "Income Tax Department: Income-tax Act, 1961"
    url: "https://www.incometaxindia.gov.in/income-tax-act"
  - title: "ICAI: Guidance Note on Tax Audit under Section 44AB"
    url: "https://www.icai.org/post/guidance-note-on-tax-audit-under-section-44ab-of-the-income-tax-act-1961"
  - title: "Income Tax Department: Finance Acts"
    url: "https://www.incometaxindia.gov.in/finance-acts"
  - title: "Income Tax Department: CBDT circulars"
    url: "https://www.incometaxindia.gov.in/circulars"

---

# Filing ITR-3 with Balance Sheet & P&L Without a Tax Audit: Rules, Thresholds, and Step-by-Step Process

*Source basis: This research draft is checked against listed official sources where available. It is educational guidance, not personalized tax advice.*

If you search the web for Indian Futures and Options (F&O) taxation, you will inevitably stumble upon this terrifying, completely incorrect claim: *"If your F&O profit is less than 6% of your turnover, or if you declare a net trading loss, a tax audit is mandatory."*

Let’s kill this myth right now. 

**Yes, you can absolutely file ITR-3 with a complete Balance Sheet (BS) and Profit & Loss (P&L) account without getting a tax audit.** In fact, for the vast majority of retail F&O traders in India, this is the legally correct and most common way to file.

The confusion stems from a fundamental misunderstanding of two different sections of the Income Tax Act: **Section 44AA** (the requirement to maintain books of account) and **Section 44AB** (the requirement to get those books audited by a Chartered Accountant). 

In this definitive guide, we will demystify the rules for AY 2026-27, show you exactly how to calculate your turnover, and provide a step-by-step walkthrough for filling out your ITR-3 utility without triggering an unnecessary audit.

---

## 1. The Golden Rule: Maintaining Books (Sec 44AA) vs. Tax Audit (Sec 44AB)

To understand why you can file a Balance Sheet without an audit, you must separate the act of *bookkeeping* from the act of *auditing*.

### Section 44AA: When Must You Maintain Books?
Section 44AA dictates who must maintain books of account (which includes a P&L and Balance Sheet). For an F&O trader (which is classified as a non-speculative business under Section 43(5)), you are legally required to maintain books if:
* Your income from the business exceeds **Rs. 1.2 lakh**, OR
* Your total business turnover exceeds **Rs. 10 lakh** in any of the three preceding years.

If you cross these minor thresholds, you *must* prepare a Balance Sheet and P&L. 

### Section 44AB: When Must You Get Audited?
Section 44AB dictates who must hire a CA to audit those books and file Form 3CA/3CB-3CD. The basic threshold for a business tax audit is a turnover of Rs. 1 Crore. 

However, under Section 44AB(a), this threshold is massively increased to **Rs. 10 Crore** provided that your cash receipts and cash payments each do not exceed 5% of your total receipts/payments. Because F&O trading is 100% digital and routed through recognized stock exchanges, retail traders automatically qualify for the Rs. 10 Crore limit.

**The Intersection:** 
If your F&O turnover is Rs. 2 Crore, you have crossed the Rs. 10 Lakh threshold of Section 44AA (so you *must* make a Balance Sheet and P&L), but you are well below the Rs. 10 Crore threshold of Section 44AB (so you *do not* need an audit). 

You simply fill out "Part A-BS" and "Part A-P&L" in the ITR-3 form and submit it. No CA signature required.

---

## 2. Busting the "Loss = Mandatory Audit" Myth

Traders often panic when they incur losses, fearing the cost and hassle of a tax audit. Online forums are filled with quotes like: *"I booked a 2L F&O loss, my CA says I need an audit to carry it forward."*

This is a misinterpretation of **Section 44AD(4) read with Section 44AB(e)**.

Section 44AD is a *presumptive* taxation scheme where you declare a flat 6% (digital) or 8% (cash) profit on your turnover, freeing you from maintaining books. The limit for 44AD was raised to Rs. 3 Crore (effective FY 2023-24 onwards). 

The law states that if you opted for 44AD in any of the last 5 years, and you decide to opt out this year (by declaring a loss or a profit lower than 6%), you are locked out of 44AD for 5 years AND you must get a tax audit **IF** your total income exceeds the basic exemption limit.

**The Reality for F&O Traders:**
Most F&O traders never opt for Section 44AD in the first place because calculating a flat 6% profit on F&O turnover usually results in an artificially high tax burden. If you have *never* opted for 44AD in the past 5 years, the 44AD(4) lock-in does not apply to you. 

Therefore, you can declare an F&O loss, maintain your books under Section 44AA, and file ITR-3 without an audit, provided your turnover is under Rs. 10 Crore.

---

## 3. Calculating F&O Turnover for Audit Thresholds (2026 Rules)

To know if you cross the Rs. 10 Crore audit threshold, you must calculate your F&O turnover correctly. 

Do not look at your total contract value. The Income Tax Department relies on the **ICAI 8th Edition Guidance Note on Tax Audit u/s 44AB (issued 19 August 2022)**. 

According to the ICAI, F&O turnover is calculated as:
**Turnover = Sum of Absolute Profits + Sum of Absolute Losses**

*Crucial 2022 Update:* In older versions of the guidance note, the premium received on the sale of options was added separately to the turnover. The 8th Edition explicitly removed this. Premium received is *not* added separately anymore; it is already accounted for in the net profit or loss of the trade.

### Example Calculation:
* Trade 1: Bought Nifty Call, Sold for Profit of Rs. 50,000.
* Trade 2: Sold BankNifty Put, Bought back for Loss of Rs. -30,000.
* Trade 3: Bought Reliance Futures, Sold for Profit of Rs. 10,000.

**Turnover** = |50,000| + |-30,000| + |10,000| = **Rs. 90,000**.
**Net P&L** = 50,000 - 30,000 + 10,000 = **Rs. 30,000 Profit**.

---

## 4. Step-by-Step: Filing ITR-3 with BS & P&L (No Audit)

A common pain point seen in trading communities (like TradingQnA) is: *"My broker's Console only gives a Tax P&L. Where do I get the Balance Sheet to fill ITR-3?"*

Brokers cannot give you a Balance Sheet because they only see your trading account. They don't know your bank balance, your personal loans, or your outside assets. You have to build it.

### Step A: Building Your F&O Balance Sheet
A Balance Sheet must balance: **Assets = Liabilities + Capital**.

**Liabilities Side:**
1.  **Proprietor's Capital:** This is the money you allocated to trading. 
    *   *Formula:* Opening Capital + Net Profit (or minus Net Loss) - Withdrawals to Bank + Fresh Infusions from Bank = Closing Capital.
2.  **Unsecured Loans:** Any money borrowed from friends/family for trading.
3.  **Sundry Creditors:** Usually zero for retail traders.

**Assets Side:**
1.  **Bank Balance:** The balance in the bank account linked to your trading account as of 31st March.
2.  **Broker Ledger Balance:** The unutilized cash lying in your Zerodha/Upstox/Groww ledger as of 31st March.
3.  **Investments:** Value of delivery equity shares or mutual funds held in your demat account.

### Step B: Filling the ITR-3 Utility
When you open the ITR-3 offline utility or online portal for AY 2026-27, navigate the setup questions carefully:

1.  **"Are you liable to maintain accounts as per section 44AA?"** -> Select **YES**.
2.  **"Are you liable for audit under section 44AB?"** -> Select **NO**.
3.  **"Are you opting for presumptive taxation under Section 44AD/44ADA/44AE?"** -> Select **NO**.

By selecting this specific combination, the utility will unlock **Part A-BS** (Balance Sheet) and **Part A-P&L** (Profit and Loss) for you to fill manually, but it will *not* ask for a CA's Membership Number or a Form 3CB-3CD audit report.

### Step C: Reporting the P&L
In **Part A-P&L**, report your gross F&O receipts (Turnover) and your direct expenses. Expenses can include brokerage, STT (Securities Transaction Tax), exchange transaction charges, GST, stamp duty, and internet/software costs used exclusively for trading. 

*Note on STT:* Under Section 36, STT is a fully deductible business expense for non-[speculative business income](/articles/fo-and-intraday-loss-set-off-rules-can-you-adjust-losses-against-speculative-inc/) (F&O).

---

## 5. Worked Example: The Non-Audited F&O Trader

Let’s look at a real-world scenario for FY 2025-26 (AY 2026-27).

**Meet Rahul:**
*   **Salary Income:** Rs. 12,00,000
*   **F&O Absolute Turnover:** Rs. 4,50,000
*   **F&O Net Loss:** Rs. -1,20,000 (after deducting Rs. 15,000 in brokerage and STT)
*   **Intraday Equity (Speculative) Loss:** Rs. -20,000
*   **History:** Has never opted for Section 44AD.

**Tax Treatment:**
1.  **Audit Applicability:** Rahul's turnover (Rs. 4.5L) is well below Rs. 10 Crore. He has no 44AD history. **No tax audit is required.**
2.  **Books Applicability:** His turnover is below Rs. 10 Lakh, but he wants to carry forward his loss cleanly, so he voluntarily maintains books under Section 44AA.
3.  **Set-off Rules (Section 71 & 73):** 
    *   F&O is *non-speculative* (Sec 43(5)). However, Section 71 prohibits setting off business losses against Salary income. Rahul cannot reduce his 12L salary by his 1.2L F&O loss in the current year.
    *   Intraday equity is *speculative*. It can only be set off against speculative profits.
4.  **Carry Forward (Section 72):** Rahul will file ITR-3 with his BS and P&L. His Rs. 1.2L F&O loss will be carried forward for **8 assessment years** to be set off against future business profits. His Rs. 20k speculative loss will be carried forward for 4 years.

---

## 6. Deadlines and Penalties (AY 2026-27)

To preserve your right to [carry forward F&O losses](/articles/fo-trading-losses-the-ultimate-guide-to-set-off-and-carry-forward-ay-2026-27/), you **must** file your ITR before the due date. 

*   **ITR-3 Due Date (Non-Audit):** For AY 2026-27, the due date for taxpayers not requiring an audit is **31 August 2026** (extended from the historical 31 July deadline via the Finance Act 2026). 
*   **ITR-3 Due Date (Audit):** If you *did* cross the Rs. 10 Crore threshold, your Tax Audit Report (Form 3CA/3CB-3CD) is due by 30 September 2026, and the ITR-3 is due by 31 October 2026.

**What if you skip a mandatory audit?**
If you mistakenly believe you don't need an audit when you actually do (e.g., turnover > Rs. 10 Cr), Section 271B applies. The Finance Act 2026 converted this from a "penalty" to a "fee" to reduce litigation, but the financial hit remains the same: **0.5% of total turnover OR Rs. 1,50,000, whichever is LOWER.**

---

## Frequently Asked Questions (FAQs)

**Q: Can I file ITR-3 with a Balance Sheet and P&L without getting a tax audit?**
A: Yes, absolutely. If your F&O turnover is below Rs. 10 crore (since trades are 100% digital) and you haven't broken the Section 44AD(4) presumptive taxation lock-in, you can maintain books of account (Balance Sheet and P&L) under Section 44AA and file ITR-3 without triggering a mandatory tax audit under Section 44AB.

**Q: Does declaring an F&O loss mean I automatically need a tax audit?**
A: No. Declaring an F&O loss does not automatically trigger a tax audit. An audit for a loss is only mandatory under Section 44AB(e) if you opted for the Section 44AD presumptive scheme in any of the previous 5 years, are opting out this year by declaring a loss or sub-6% profit, AND your total income exceeds the basic exemption limit.

**Q: [How is F&O turnover calculated](/articles/how-is-fo-turnover-calculated-for-income-tax-ay-2026-27-guide/) for AY 2026-27?**
A: As per the ICAI 8th Edition Guidance Note on Tax Audit (August 2022), F&O turnover is the sum of absolute profits plus the sum of absolute losses for each trade. The premium received on options writing is NOT added separately.

**Q: My broker (like Zerodha or Upstox) only gives a Tax P&L. How do I get a Balance Sheet for ITR-3?**
A: Brokers cannot provide a complete Balance Sheet because they don't know your bank balances or outside liabilities. You must build it yourself. Your Assets will include your trading ledger balance, bank balance, and investments. Your Liabilities will include your trading capital (Opening Capital + Net Profit/Loss - Withdrawals).

**Q: What is the due date for filing ITR-3 without an audit for AY 2026-27?**
A: For AY 2026-27, the due date to file a non-audit ITR-3 has been extended to 31 August 2026 (via Finance Act 2026). You must file by this date to carry forward your F&O losses for 8 years under Section 72.

---
*Tax Caveat: Tax laws in India are subject to frequent amendments and individual circumstances vary. While this guide reflects the Ground Truth rules for AY 2026-27 (including Finance Act 2026 updates and ICAI guidelines), you should always consult a qualified Chartered Accountant for personalized tax advice regarding your specific trading portfolio.*

---

## Official sources

<!-- bulk-citation-block:v1 -->

*Source basis: The references below point to the official Indian tax sources used to inform this article. The article has not completed our full source-verification review; treat it as educational guidance only and consult a qualified Chartered Accountant before acting on it.*

- [Income Tax e-Filing Portal: ITR forms and utilities](https://www.incometax.gov.in/iec/foportal/downloads/income-tax-returns)
- [Income Tax Department: Income-tax Act, 1961](https://www.incometaxindia.gov.in/income-tax-act)
- [ICAI: Guidance Note on Tax Audit under Section 44AB](https://www.icai.org/post/guidance-note-on-tax-audit-under-section-44ab-of-the-income-tax-act-1961)
- [Income Tax Department: Finance Acts](https://www.incometaxindia.gov.in/finance-acts)
- [Income Tax Department: CBDT circulars](https://www.incometaxindia.gov.in/circulars)

