---
title: "F&O Turnover in ITR: Balance Sheet vs. Presumptive Income (2026 Guide)"
primary_keyword: "F&O tax turnover vs accounting turnover"
secondary_keywords: ["Section 44AD F&O","ITR-3 balance sheet F&O","F&O tax audit limit 2026","ICAI F&O turnover calculation"]
meta_description: "Confused if F&O turnover in your balance sheet and presumptive income are the same? Learn the exact difference between accounting and tax turnover for AY 2026-27."
faq_schema:
  - q: "Is F&O turnover the same in the balance sheet and presumptive income?"
    a: "No. The balance sheet and P&L reflect your 'Accounting Turnover' (actual net realized profit or loss). Presumptive income under Section 44AD uses 'Tax Turnover' (the absolute sum of all profits and losses)."
  - q: "Do I need to add option selling premiums to my F&O turnover?"
    a: "No. As per the ICAI 8th Edition Guidance Note (August 2022), F&O turnover is strictly the sum of absolute profits and losses. Premium received on options writing is not added separately."
  - q: "What is the tax audit limit for F&O trading in 2026?"
    a: "Under Section 44AB(a), the limit is Rs 10 crore, provided your cash receipts and payments do not exceed 5% of total transactions. Since F&O is 100% digital, the Rs 10 crore limit applies."
  - q: "Can I show F&O loss if I don't get a tax audit?"
    a: "Yes, if your F&O tax turnover is below Rs 10 crore and you have not triggered the Section 44AD(4) 5-year lock-in rule, you can declare an F&O loss without a tax audit and carry it forward for 8 years."
  - q: "What is the penalty for missing an F&O tax audit?"
    a: "Under Section 271B (amended by Finance Act 2026 to a 'fee' rather than a 'penalty'), the fee is 0.5% of your tax turnover or Rs 1,50,000, whichever is lower."
updated: "2026-05-29"
hub: "fno-turnover"
draft: false
publish_tier: "support_candidate"
canonical_cluster: "itr-3-filing"
canonical_slug: "can-you-file-fo-losses-of-fy-22-23-and-fy-23-24-in-itr-2024-25-a-definitive-guid"
review_status: "pipeline_draft"
source_confidence: "needs_source_verification"
source_review_required: true
quality_notes: "Useful support draft, but not in the first source verification batch. Canonicalize before promotion."
noindex: false
lead_capture: "itr3_review"
geo_answer: "For Indian F&O tax, turnover is generally calculated from favourable and unfavourable trade differences. It is not the full contract value, and option premium should not be double-counted when the trade result already captures it."
geo_sources:
  - title: "Income Tax e-Filing Portal: ITR forms and utilities"
    url: "https://www.incometax.gov.in/iec/foportal/downloads/income-tax-returns"
  - title: "ICAI: Guidance Note on Tax Audit under Section 44AB"
    url: "https://www.icai.org/post/guidance-note-on-tax-audit-under-section-44ab-of-the-income-tax-act-1961"
  - title: "Income Tax Department: Finance Acts"
    url: "https://www.incometaxindia.gov.in/finance-acts"
  - title: "Income Tax Department: CBDT circulars"
    url: "https://www.incometaxindia.gov.in/circulars"
  - title: "Income-tax Act, 1961 — India Code (consolidated PDF)"
    url: "https://www.indiacode.nic.in/bitstream/123456789/2435/1/a1961-43.pdf"

---

*Source basis: This research draft is checked against listed official sources where available. It is educational guidance, not personalized tax advice.*

# F&O Turnover in ITR: Balance Sheet vs. Presumptive Income (2026 Guide)

If you search the internet for "how to calculate F&O turnover," you will find dozens of articles giving you dangerously outdated advice. 

The most common—and fatal—error is the claim that you must add the "premium received on sale of options" to your absolute profit and loss to calculate your turnover. **This is false.** Per the authoritative *ICAI 8th Edition Guidance Note on Tax Audit u/s 44AB (issued 19 August 2022)*, F&O turnover is strictly the sum of absolute profits and absolute losses. Option premiums are NOT added separately.

But an even deeper confusion plagues active traders during tax season: **"Is the turnover shown in my balance sheet the same as the turnover used for presumptive income?"**

The short answer is **No**. They are completely different numbers serving completely different purposes. Conflating the two is the fastest way to trigger an automated mismatch notice from the Income Tax Department.

This guide will deconstruct the exact difference between **Accounting Turnover** (what goes in your Balance Sheet/P&L) and **Tax Turnover** (what dictates your audit and presumptive tax limits), complete with 2026-updated rules.

---

## The Core Confusion: Real Trader Pain Points

If you are filing ITR-3, you have likely experienced this exact scenario, commonly posted on trading forums:

> *"I provided the Tax P&L statement from my broker to my CA for last year's F&O audit, but he insists he needs a 'Balance Sheet'. My broker doesn't provide a balance sheet. How do I get this?"*

Or this one:

> *"I am filing ITR-3. The instructions say the reported figures of the balance sheet should match the audited balance sheet. But where do I enter my F&O turnover? If I put the absolute sum of profits and losses in the 'Gross Receipts' column of the P&L, my net profit calculation goes completely wrong!"*

These issues stem from a fundamental misunderstanding of how the Income Tax Act treats derivative trading versus traditional businesses. Let’s separate the two concepts.

---

## Concept 1: Accounting Turnover (The Books of Account)

Under **Section 44AA**, F&O traders must maintain books of account if their business income exceeds Rs 1.2 lakh OR their turnover exceeds Rs 10 lakh in any of the last 3 years.

When you maintain books of account, you create a Profit & Loss (P&L) statement and a Balance Sheet. 

In traditional accounting, "turnover" means gross sales. But in F&O, you aren't selling physical goods. You are settling contracts. Therefore, in your actual accounting books:
*   **Your P&L Gross Receipt** is effectively your net realized profit or loss from your trades.
*   **Your Balance Sheet** does not show turnover at all. It is a snapshot of your financial position on March 31st. It shows your Assets (closing balance in your broker ledger, bank balance, margins blocked) and Liabilities (capital introduced, outstanding dues).

Your broker’s "Tax P&L" report gives you the net profit/loss. To build the Balance Sheet, your CA uses your broker's **Ledger Statement** (which tracks the inflow and outflow of funds) combined with your bank statement.

## Concept 2: Tax Turnover (Section 44AB & 44AD)

**Tax Turnover** is a synthetic, artificial number created purely by the Income Tax Department to answer two questions:
1.  Are you eligible for Presumptive Taxation under Section 44AD?
2.  Are you legally required to get a Tax Audit under Section 44AB?

Because F&O trades are settled on differences, a trader could buy and sell Rs 100 crores worth of contract value, but only make a net profit of Rs 10,000. To prevent every retail trader from requiring a tax audit, the ICAI defined F&O Tax Turnover as:

**Tax Turnover = Sum of Absolute Profits + Sum of Absolute Losses**

*Absolute* means ignoring the negative sign. A loss of Rs 50,000 contributes Rs 50,000 to your turnover.

---

## Worked Example: Accounting vs. Tax Turnover

Let’s look at a real-world scenario for FY 2025-26 to see how these numbers diverge.

**Your Trades:**
*   Trade 1: Buy Nifty Call, Sell Nifty Call -> Profit Rs 2,00,000
*   Trade 2: Buy BankNifty Put, Sell BankNifty Put -> Loss Rs 1,50,000
*   Trade 3: Sell Reliance Futures, Buy Reliance Futures -> Profit Rs 50,000

**Calculating Accounting Net Profit (For P&L):**
*   + Rs 2,00,000
*   - Rs 1,50,000
*   + Rs 50,000
*   **Net Profit = Rs 1,00,000** (This is what actually increased your bank/broker balance).

**Calculating Tax Turnover (For Audit/Presumptive Limits):**
*   |+ Rs 2,00,000| = 2,00,000
*   |- Rs 1,50,000| = 1,50,000
*   |+ Rs 50,000| = 50,000
*   **Tax Turnover = Rs 4,00,000**

As you can see, the numbers are entirely different. You cannot paste the Rs 4,00,000 Tax Turnover into the "Gross Sales" field of a traditional accounting P&L, or your net profit will calculate incorrectly.

---

## Presumptive Taxation (Section 44AD) for F&O

Section 44AD allows small businesses to declare a presumptive income (a fixed percentage of turnover) and avoid maintaining detailed books of account. 

*   **The Threshold:** Thanks to the Finance Act 2023 (effective FY 23-24 onwards), the turnover limit for Section 44AD was raised from Rs 2 crore to **Rs 3 crore**, provided your cash receipts and payments do not exceed 5% of total gross receipts. Since F&O is 100% digital, the Rs 3 crore limit applies.
*   **The Rate:** For digital transactions, the presumptive income rate is **6% of Tax Turnover**.

Using our previous example (Tax Turnover = Rs 4,00,000):
*   Minimum Presumptive Income @ 6% = **Rs 24,000**.

### The Catch: Actual Profit vs. Presumptive Profit
In our example, your *actual* net profit was Rs 1,00,000. Your *minimum* presumptive profit is Rs 24,000. 
Legally, Section 44AD requires you to declare 6% **OR** the actual profit earned, *whichever is higher*. Therefore, you should declare Rs 1,00,000. 

### The Section 44AD(4) Trap (The 5-Year Lock-in)
If you opt for Section 44AD, you are locked in for 5 years. 
If you declare F&O profits under 44AD in Year 1, but in Year 2 you suffer an F&O loss (or make less than 6% profit) and decide to opt out of 44AD to claim that loss, **Section 44AB(e)** triggers immediately. 

You will be **mandatorily required to get a tax audit** for Year 2 (if your total income exceeds the basic exemption limit), AND you will be barred from using Section 44AD for the next 5 years. 

---

## Tax Audit Applicability (Section 44AB) in 2026

If you do not opt for presumptive taxation, when do you actually need a tax audit?

Under **Section 44AB(a)**, a tax audit is mandatory if your business turnover exceeds Rs 1 crore. However, this threshold is raised to **Rs 10 crore** IF your cash receipts and cash payments each do not exceed 5% of the total. 

Because F&O trading is entirely routed through banking channels and digital brokers, the **Rs 10 crore Tax Turnover limit is effectively applicable to all F&O traders.**

### Summary of Audit Triggers:
1.  Your F&O Tax Turnover (Absolute Profit + Absolute Loss) > Rs 10 crore.
2.  You opted for 44AD in any of the last 5 years, are opting out this year to show a loss/sub-6% profit, AND your total taxable income exceeds the basic exemption limit.

### Penalty for Missing Tax Audit (Section 271B)
If you are liable for a tax audit and fail to file the Form 3CA/3CB-3CD by the due date, Section 271B applies. 
*Note: The Finance Act 2026 converted this from a "penalty" to a "fee" to reduce litigation, but the financial impact remains the same.*
The fee is **0.5% of your turnover OR Rs 1,50,000, whichever is LOWER.**

---

## How to Fill the Balance Sheet & P&L in ITR-3

F&O traders must file **ITR-3**. (You can only file ITR-4 if you are opting for 44AD *and* have no capital gains, no foreign assets, and total income under Rs 50 lakh. Since almost all traders have some equity delivery/mutual fund capital gains, ITR-3 is the standard).

Here is how to report your numbers without triggering a mismatch notice:

### 1. If you are NOT opting for 44AD (Regular Books of Account)
*   **P&L Schedule:** Do not put your "Tax Turnover" in the Gross Receipts field. Enter your actual realized profits and losses from your broker's Tax P&L. 
*   **Balance Sheet Schedule:** Enter your closing broker ledger balance under "Loans and Advances" or "Sundry Debtors" (depending on your CA's classification). Enter your bank balance. Your Capital Account will be your opening balance + net profit (or minus net loss) - withdrawals.
*   **Audit Information Schedule:** This is the *only* place your Tax Turnover matters. When the ITR asks for your turnover to determine audit applicability, you input the Absolute Sum (e.g., Rs 4,00,000 from our example). 

### 2. If you ARE opting for 44AD (Presumptive Taxation in ITR-3)
*   Go to **Schedule BP** (Business & Profession).
*   Locate the section for Presumptive Income under Section 44AD.
*   Here, you will enter your **Tax Turnover** (the absolute sum) in the "Gross Receipts through digital modes" field.
*   The system will automatically calculate 6%. You can manually override this to declare a higher actual profit.
*   You will fill out the simplified Balance Sheet section (E-filing requires only 4 figures: Sundry Debtors, Sundry Creditors, Cash in Hand, and Inventories. For F&O, this is usually just your broker balance as Debtors/Advances).

---

## Loss Set-Off and Carry Forward Rules

F&O trading is classified as a **non-speculative business** under Section 43(5) of the Income Tax Act. (Note: Intraday equity trading without delivery is classified as *speculative* and treated entirely separately).

Because F&O is non-speculative, it enjoys highly favorable set-off rules:
*   **Same Year Set-Off (Section 71):** F&O losses can be set off against ANY other income in the same financial year, **EXCEPT Salary income**. You can set it off against rental income, interest income, or capital gains.
*   **Carry Forward (Section 72):** Unabsorbed F&O losses can be carried forward for **8 Assessment Years**. However, in future years, they can only be set off against business income (not capital gains or house property).

**Crucial 2026 Deadline:** To carry forward your F&O losses, you MUST file your ITR before the due date. 
For AY 2026-27, the due date for ITR-3 (non-audit) has been extended to **31 August 2026** (via Finance Act 2026). If you require a tax audit, the audit report is due **30 September 2026**, and the ITR-3 is due **31 October 2026**.

---

## Summary: The Golden Rules of F&O Taxation

1.  **Accounting Turnover ≠ Tax Turnover.** Your balance sheet reflects actual money. Your tax turnover is an absolute sum used only for threshold testing.
2.  **Do not add option premiums.** Follow the ICAI 8th Edition Guidance Note: Absolute Profit + Absolute Loss only.
3.  **Audit limit is Rs 10 Crore.** Unless you trigger the 44AD 5-year trap, you do not need an audit for turnover under Rs 10 crore.
4.  **File on time.** Missing the 31 August 2026 deadline means forfeiting your right to [carry forward F&O losses](/articles/fo-trading-losses-the-ultimate-guide-to-set-off-and-carry-forward-ay-2026-27/) for 8 years.

---

## Frequently Asked Questions (FAQ)

**Is F&O turnover the same in the balance sheet and presumptive income?**
No. The balance sheet and P&L reflect your "Accounting Turnover" (actual net realized profit or loss). Presumptive income under Section 44AD uses "Tax Turnover" (the absolute sum of all profits and losses).

**Do I need to add option selling premiums to my F&O turnover?**
No. As per the ICAI 8th Edition Guidance Note (August 2022), F&O turnover is strictly the sum of absolute profits and losses. Premium received on options writing is not added separately.

**What is the tax audit limit for F&O trading in 2026?**
Under Section 44AB(a), the limit is Rs 10 crore, provided your cash receipts and payments do not exceed 5% of total transactions. Since F&O is 100% digital, the Rs 10 crore limit applies.

**Can I show F&O loss if I don't get a tax audit?**
Yes, if your F&O tax turnover is below Rs 10 crore and you have not triggered the Section 44AD(4) 5-year lock-in rule, you can declare an F&O loss without a tax audit and carry it forward for 8 years.

**What is the penalty for missing an [F&O tax audit](/articles/fo-tax-audit-applicability-fy-2024-25-the-ultimate-diagnostic-guide/)?**
Under Section 271B (amended by Finance Act 2026 to a 'fee' rather than a 'penalty'), the fee is 0.5% of your tax turnover or Rs 1,50,000, whichever is lower.

---
*Disclaimer: The information provided in this article is for educational purposes only and is based on the Income Tax Act, 1961, updated up to the Finance Act 2026. Tax laws are subject to change and individual circumstances vary. Always consult a qualified Chartered Accountant before filing your Income Tax Return or making tax-related decisions.*

---

## Official sources

<!-- bulk-citation-block:v1 -->

*Source basis: The references below point to the official Indian tax sources used to inform this article. The article has not completed our full source-verification review; treat it as educational guidance only and consult a qualified Chartered Accountant before acting on it.*

- [Income Tax e-Filing Portal: ITR forms and utilities](https://www.incometax.gov.in/iec/foportal/downloads/income-tax-returns)
- [ICAI: Guidance Note on Tax Audit under Section 44AB](https://www.icai.org/post/guidance-note-on-tax-audit-under-section-44ab-of-the-income-tax-act-1961)
- [Income Tax Department: Finance Acts](https://www.incometaxindia.gov.in/finance-acts)
- [Income Tax Department: CBDT circulars](https://www.incometaxindia.gov.in/circulars)
- [Income-tax Act, 1961 — India Code (consolidated PDF)](https://www.indiacode.nic.in/bitstream/123456789/2435/1/a1961-43.pdf)

