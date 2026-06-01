```markdown
---
title: "F&O Turnover Not Showing in AIS/TIS? Where to Find It (2026 Guide)"
slug: "fno-turnover-missing-ais-tis-where-to-find"
primary_keyword: "F&O turnover AIS"
secondary_keywords: ["derivative transactions TIS", "F&O tax audit limit 2026", "Zerodha tax P&L", "calculate F&O turnover", "ICAI F&O turnover guidelines"]
meta_description: "Wondering why your F&O turnover isn't in your AIS/TIS? Learn how to find your F&O tax turnover from broker reports and calculate it per 2026 ICAI rules."
faq_schema:
  - q: "Why is my AIS showing massive derivative transaction values?"
    a: "The AIS reports the gross aggregate value of all your buy and sell orders under SFT codes. This is not your 'Tax Turnover'. Tax turnover is calculated using the absolute sum of your profits and losses."
  - q: "Do I need to add option premiums received to my F&O turnover?"
    a: "No. As per the ICAI 8th Edition Guidance Note on Tax Audit u/s 44AB (issued August 2022), premium received on options writing is no longer added separately to the turnover."
  - q: "Which ITR form should F&O traders file for AY 2026-27?"
    a: "F&O traders must file ITR-3. ITR-4 can only be used if you are opting for Section 44AD presumptive taxation and have no other ITR-3-only conditions (like capital gains or total income above Rs 50 lakh)."
  - q: "Is a tax audit mandatory if I have F&O losses?"
    a: "No, an F&O loss does not automatically trigger a tax audit. Audit is only mandatory if your turnover exceeds Rs 10 crore, or if you are caught in the Section 44AD(4) trap (opting out of presumptive taxation within 5 years)."
  - q: "Can I set off my F&O losses against my salary income?"
    a: "No. Under Section 71 of the Income Tax Act, business losses (including F&O) can be set off against any income except salary in the same financial year."
reviewed_by: "CA Abhishek Boddu"
updated: "2026-05-29"
---

*Disclaimer: This article is reviewed by CA Abhishek Boddu. The information provided is for educational purposes based on the Income Tax Act, 1961, and Finance Act, 2026. It does not constitute personalized financial or tax advice.*

If you are staring at your Annual Information Statement (AIS) or Taxpayer Information Summary (TIS) and wondering, *"I can see interest income, dividends, and capital gains, but where is my F&O turnover?"* — you are not alone. 

Most tax articles on the internet will eagerly tell you *how* to calculate F&O turnover, but they completely fail to answer this specific, practical question. Worse, many existing guides still contain outdated advice, incorrectly claiming that you must add "option premiums received" to your turnover calculation. 

In this guide, we will clear the noise. We will explain exactly why your F&O tax turnover is missing from the AIS, how to interpret the "Derivative Transactions" section, and provide a step-by-step walkthrough on how to find your pre-calculated tax turnover from major Indian brokers for AY 2026-27.

## Why F&O Tax Turnover is Missing from Your AIS/TIS

The Income Tax Department’s AIS and TIS portals are designed to track high-value transactions, TDS (Tax Deducted at Source), and TCS (Tax Collected at Source). 

When you trade Futures and Options, the exchanges report your activity to the tax department under specific Statement of Financial Transactions (SFT) codes. However, **the AIS only reports the aggregate gross value of your trades (total buy value and total sell value).** 

**This gross value is NOT your Tax Turnover.** 

For Income Tax purposes, F&O is classified as a non-speculative business under Section 43(5). Because it is a business, "turnover" is an accounting concept based on your net results (profits and losses), not the gross volume of contracts traded. The Income Tax Department's systems do not have access to your trade-by-trade profit and loss data to calculate this for you. Therefore, the true "Tax Turnover" required for your ITR-3 and tax audit applicability will never appear in your AIS or TIS.

### How to Interpret 'Derivative Transactions' in the AIS
If you see a massive number under "Derivative Transactions" or "Sale of securities" in your AIS, do not panic. A trader with a ₹50,000 capital might generate ₹5 Crores in gross derivative transaction volume over a year. 

You can safely ignore this gross figure when determining if you need a tax audit. The AIS figure is simply the government's way of knowing you are an active trader, prompting them to expect an ITR-3 from you.

## The Correct Way to Calculate F&O Turnover (2026 Rules)

Since the AIS won't give you the number, how is it calculated? 

The absolute authority on this is the **ICAI 8th Edition Guidance Note on Tax Audit u/s 44AB** (issued 19 August 2022). 

According to the current rules, F&O turnover is calculated as:
**Sum of Absolute Profits + Sum of Absolute Losses for each trade.**

*Crucial Correction:* Many older articles state that you must add the "premium received on options writing" to this total. **This is incorrect.** The 8th Edition ICAI Guidance Note explicitly removed this requirement. You only sum the absolute (positive) values of your net profit or loss per trade.

### Worked Example
Let’s say you took three F&O trades in FY 2025-26:
*   **Trade 1 (Nifty Call):** Profit of ₹40,000
*   **Trade 2 (BankNifty Put):** Loss of ₹25,000
*   **Trade 3 (Reliance Futures):** Profit of ₹10,000

**Calculation:**
Absolute value of Trade 1 = ₹40,000
Absolute value of Trade 2 = ₹25,000 (ignore the minus sign)
Absolute value of Trade 3 = ₹10,000
**Total F&O Tax Turnover = ₹75,000**

## Where to Find Your F&O Turnover (Broker Walkthroughs)

You rarely need to calculate this manually. All major SEBI-registered brokers provide a specialized "Tax P&L Report" that does the heavy lifting for you. Here is where to find it:

### 1. Zerodha
Zerodha’s Console provides a highly accurate, audit-ready report.
1. Log in to **Console**.
2. Go to **Reports** > **Tax P&L**.
3. Select the Financial Year (e.g., FY 2025-26) and Quarter (Q1-Q4).
4. Click the download button (Excel or PDF).
5. Open the report and scroll to the bottom of the F&O section. You will see a specific line item labeled: **"Turnover as per Section 44AB"**. This is your exact tax turnover.

### 2. Groww
1. Log in to Groww on the web.
2. Click on your **Profile** icon > **Reports**.
3. Under the Tax section, select **Tax Report**.
4. Choose the relevant Financial Year and download. The F&O section will display your absolute turnover.

### 3. Upstox
1. Log in to the Upstox web portal.
2. Navigate to **Account** > **Reports**.
3. Select **Tax Report** or **Profit & Loss**.
4. Filter by the F&O segment and the correct FY. The summary will provide your absolute turnover for tax purposes.

### 4. Angel One
1. Log in to the Angel One web platform.
2. Go to **Reports** > **Tax P&L**.
3. Select the Financial Year and download the statement. Look for the "Absolute Turnover" figure in the derivatives summary.

## Tax Audit & ITR Filing Implications for AY 2026-27

Once you have your Tax Turnover from your broker, you need to know what to do with it. F&O trading is classified as **non-speculative business income** under Section 43(5) proviso (d) of the Income Tax Act. (Note: Intraday equity without delivery is speculative, which is taxed differently).

Because it is a business, you must file **ITR-3**. 

### The Tax Audit Thresholds (Section 44AB & 44AD)
Do you need a Chartered Accountant to audit your books? 

*   **The Basic Limit (Section 44AB):** The standard tax audit limit is ₹1 crore. However, if your cash receipts and cash payments each do not exceed 5% of your total transactions, this limit is raised to **₹10 crore**. Since F&O trading is 100% digital, the ₹10 crore threshold effectively applies to all F&O traders.
*   **Presumptive Taxation (Section 44AD):** You can opt for presumptive taxation if your turnover is up to **₹3 crore** (limit raised via Finance Act 2023), provided cash transactions are under 5%. Under 44AD, you declare a minimum of 6% of your turnover as profit. 
*   **The 44AD(4) Trap:** If you opted for 44AD in any of the last 5 years, and this year you decide to opt out (because you have a loss or your actual profit is less than 6%), **a tax audit becomes mandatory** under Section 44AB(e), provided your total income exceeds the basic exemption limit. You will also be barred from using 44AD for the next 5 years.

### Maintenance of Books of Account (Section 44AA)
Under Section 44AA, F&O traders must maintain books of account (which your broker's ledger and trade book satisfy) if your business income exceeds ₹1.2 lakh OR your turnover exceeds ₹10 lakh in any of the last 3 years.

### Due Dates & The Cost of Missing Them
For AY 2026-27 (FY 2025-26), the due dates are critical:
*   **ITR-3 (Non-Audit):** 31 August 2026 (Extended from 31 July via Finance Act 2026).
*   **Tax Audit Report (Form 3CA/3CB-3CD):** 30 September 2026.
*   **ITR-3 (With Audit):** 31 October 2026.

Traders often procrastinate, leading to severe financial pain. As one trader recently lamented on a tax forum: *"Interest under section 234A is levied from the period commencing on the date immediately following the due date of filing... it eats into whatever capital I have left."*

Furthermore, missing a mandatory tax audit triggers Section 271B. The Finance Act 2026 converted this from a "penalty" to a "fee" to reduce litigation, but the financial hit remains the same: **0.5% of your turnover OR ₹1,50,000, whichever is LOWER.**

## Handling F&O Losses: Set-off and Carry Forward

If your broker's Tax P&L shows a net loss, do not hide it. Filing your ITR-3 on time allows you to utilize these losses to lower your tax burden.

*   **Same Year Set-off (Section 71):** F&O losses can be set off against any other income in the same financial year **EXCEPT salary income**. You can set it off against interest income, rental income, capital gains, or other business income.
*   **Carry Forward (Section 72):** If you cannot fully set off the loss this year, you can carry it forward for **8 assessment years**. However, carried-forward business losses can only be set off against business income in future years. 
*   **The Golden Rule:** To carry forward any loss, you **must** file your ITR before the original due date. A belated return forfeits your right to carry forward losses.

## Summary

Stop looking for your F&O turnover in the AIS or TIS. The government tracks your gross transaction volume for compliance, but your actual "Tax Turnover" is an accounting calculation based on absolute profits and losses. Log into your broker's console, download the Tax P&L report, and use the "Turnover as per Section 44AB" figure to determine your audit applicability and file your ITR-3.

---

## Frequently Asked Questions (FAQ)

**Why is my AIS showing massive derivative transaction values?**
The AIS reports the gross aggregate value of all your buy and sell orders under SFT codes. This is not your 'Tax Turnover'. Tax turnover is calculated using the absolute sum of your profits and losses.

**Do I need to add option premiums received to my F&O turnover?**
No. As per the ICAI 8th Edition Guidance Note on Tax Audit u/s 44AB (issued August 2022), premium received on options writing is no longer added separately to the turnover.

**Which ITR form should F&O traders file for AY 2026-27?**
F&O traders must file ITR-3. ITR-4 can only be used if you are opting for Section 44AD presumptive taxation and have no other ITR-3-only conditions (like capital gains, foreign assets, or total income above Rs 50 lakh).

**Is a tax audit mandatory if I have F&O losses?**
No, an F&O loss does not automatically trigger a tax audit. Audit is only mandatory if your turnover exceeds Rs 10 crore, or if you are caught in the Section 44AD(4) trap (opting out of presumptive taxation within 5 years of opting in).

**Can I set off my F&O losses against my salary income?**
No. Under Section 71 of the Income Tax Act, business losses (including F&O) can be set off against any income except salary in the same financial year.

---
*Disclaimer: The contents of this article are for informational purposes only and do not constitute professional tax advice. Tax laws are subject to change. Always consult a qualified Chartered Accountant before filing your returns or making tax-related decisions.*
```