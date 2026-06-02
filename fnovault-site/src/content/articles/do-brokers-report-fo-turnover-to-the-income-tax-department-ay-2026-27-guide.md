---
title: "Do Brokers Report F&O Turnover to the Income Tax Department? (AY 2026-27 Guide)"
primary_keyword: "do brokers report FNO turnover to income tax dept"
secondary_keywords: ["F&O tax audit limit AY 2026-27","AIS derivative transactions","ICAI F&O turnover calculation","Section 44AB tax audit F&O"]
meta_description: "Yes, brokers report F&O trades to the IT Dept via SFT. Learn how to reconcile AIS gross values with your actual absolute turnover to avoid tax notices in AY 2026-27."
faq_schema:
  - q: "Do brokers report F&O turnover to the Income Tax Department?"
    a: "Yes. Stockbrokers are legally mandated under Section 285BA to report your derivative transactions to the Income Tax Department via the Statement of Financial Transactions (SFT). This data appears in your AIS."
  - q: "Do I need to add options premium received to my F&O turnover?"
    a: "No. Per the ICAI 8th Edition Guidance Note on Tax Audit (August 2022), F&O turnover is strictly the sum of absolute profits and absolute losses. Premium received on options writing is no longer added separately."
  - q: "Can I set off F&O losses against my salary income?"
    a: "No. Under Section 71 of the Income Tax Act, F&O business losses can be set off against any income (like capital gains, rental income, or interest) EXCEPT salary income in the same financial year."
  - q: "Which ITR form should F&O traders file?"
    a: "F&O traders must file ITR-3. ITR-4 can only be used if you are opting for Section 44AD presumptive taxation and have no other conditions mandating ITR-3 (like capital gains or total income over Rs 50 lakh)."
  - q: "What is the penalty for missing a mandatory F&O tax audit?"
    a: "Under Section 271B (amended to a 'fee' by Finance Act 2026), the levy for failing to get a tax audit is 0.5% of your turnover or Rs 1,50,000, whichever is lower."
updated: "2026-05-29"
hub: "fno-turnover"
draft: false
publish_tier: "support_candidate"
canonical_cluster: "notice-response"
canonical_slug: "do-brokers-report-fo-turnover-to-the-income-tax-department-ay-2026-27-guide"
review_status: "pipeline_draft"
source_confidence: "needs_source_verification"
source_review_required: true
quality_notes: "Useful support draft, but not in the first source verification batch. Canonicalize before promotion."
noindex: false
lead_capture: "notice_help"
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
  - title: "Income Tax Department: Finance Acts"
    url: "https://www.incometaxindia.gov.in/finance-acts"

---

*Source basis: This research draft is checked against listed official sources where available. It is educational guidance, not personalized tax advice.*

If you are an active Futures and Options (F&O) trader, you are likely asking the most critical question of the tax season: **"Do brokers actually report my F&O turnover to the Income Tax Department?"**

The short answer is **yes**. 

However, if you search the web for how this works, almost every existing article misses the point. They will give you generic tax audit limits, but they fail to explain *how* the broker reports your data, *where* it shows up, and why the broker's numbers will almost certainly mismatch with your actual tax liability. 

Worse, many top-ranking tax blogs still contain a massive, outdated error: they tell you to add "premium received on options writing" to your turnover. **This is factually incorrect for AY 2026-27.** 

In this guide, we will cut through the noise. We will explain exactly how brokers report your trades via the SFT, how to locate this in your Annual Information Statement (AIS), and provide a practical walkthrough on reconciling broker-reported gross values with your actual tax turnover to prevent automated tax notices.

---

## 1. How Brokers Report Your F&O Trades to the IT Department

Stockbrokers do not operate in the shadows. Under **Section 285BA of the Income Tax Act**, registered stockbrokers, depositories, and clearing corporations are legally mandated to file a **Statement of Financial Transactions (SFT)**. 

Through the SFT, your broker transmits your trading data directly to the Income Tax Department. This is an automated, systemic process. If you traded F&O, the government already knows.

### Where to Find Your Reported Data
You can see exactly what your broker reported by checking your **Annual Information Statement (AIS)** and **Taxpayer Information Summary (TIS)**. 

1. Log in to the Income Tax e-Filing portal.
2. Navigate to the **Services** tab and click on **Annual Information Statement (AIS)**.
3. Look under the **Derivative Transactions** category.

Here is where the panic usually sets in for traders. When you open the AIS, you will likely see a massive, multi-crore figure under "Derivative Transactions." You might have only traded with Rs 1 Lakh of capital, but your AIS shows Rs 5 Crores. 

Do not panic. This brings us to the most important concept in [F&O taxation](/articles/fo-tax-audit-what-happens-if-net-profit-is-less-than-8-of-turnover-2026-guide/).

---

## 2. The Great Disconnect: Gross Value vs. Absolute Turnover

The reason your AIS shows a terrifyingly large number is due to a reporting mismatch between what brokers are required to submit and how the Income Tax Act calculates business turnover.

*   **What the Broker Reports (Gross Value):** Brokers report the gross transaction value to the SFT. If you buy an option for Rs 10,000 and sell it for Rs 12,000, the broker might report a gross derivative transaction value of Rs 22,000. Over hundreds of intraday trades, this gross value balloons into crores.
*   **What the IT Act Requires (Absolute Turnover):** For Income Tax purposes—specifically for determining if you need a Tax Audit under Section 44AB—turnover is calculated using the **Absolute Profit/Loss method**. 

Because the IT Department's automated systems compare your filed ITR against the gross value in your AIS, discrepancies are flagged automatically. Understanding how to calculate your absolute turnover is your only defense against these notices.

---

## 3. How to Calculate F&O Turnover Correctly (The ICAI Rule)

To calculate your true F&O turnover, we must look to the ultimate authority on the matter: the **ICAI Guidance Note on Tax Audit u/s 44AB (8th Edition, issued 19 August 2022)**.

**The Current Rule:**
F&O Turnover = (Sum of Absolute Profits) + (Sum of Absolute Losses) for each trade.

**The Myth You Must Ignore:**
Older tax articles will tell you that you must also add the "premium received on sale of options" to your turnover. **Do not do this.** The ICAI explicitly removed this requirement in their 8th Edition Guidance Note in August 2022. Adding the premium will artificially inflate your turnover and could needlessly trigger a mandatory tax audit.

### Worked Example: Calculating Absolute Turnover
Let’s say you took three trades in FY 2025-26:

*   **Trade 1 (Nifty Call):** Bought at Rs 5,000. Sold at Rs 7,000. 
    *   *Profit:* Rs 2,000. 
    *   *Absolute Value:* Rs 2,000.
*   **Trade 2 (BankNifty Put):** Bought at Rs 10,000. Sold at Rs 6,000. 
    *   *Loss:* Rs -4,000. 
    *   *Absolute Value:* Rs 4,000.
*   **Trade 3 (FinNifty Call):** Bought at Rs 3,000. Sold at Rs 3,000. 
    *   *Profit/Loss:* Rs 0. 
    *   *Absolute Value:* Rs 0.

**Your Total F&O Tax Turnover:** Rs 2,000 + Rs 4,000 + Rs 0 = **Rs 6,000.**

Even though your broker might report a gross transaction value of Rs 31,000 (sum of all buys and sells) to the AIS, your legally correct turnover for tax audit purposes is only Rs 6,000.

---

## 4. How to Prevent and Respond to Defective Return Notices

Because you will file your ITR-3 using the Absolute Turnover (e.g., Rs 6,000), and the IT portal sees the Gross Value (e.g., Rs 31,000) in your AIS, the system may auto-generate a notice asking you to explain the discrepancy.

**How to handle this:**
1.  **Download your Tax P&L:** Always download the official "Tax P&L Report" from your broker's back office (e.g., Zerodha Console, Upstox, Groww). These reports are already programmed to calculate absolute turnover per the latest ICAI guidelines.
2.  **Provide Feedback in AIS:** Before filing your return, you can submit feedback on the IT portal against the derivative transactions in your AIS. Select the option indicating that the "Information is fully correct" but note in your working papers that it represents gross value, not tax turnover.
3.  **Replying to a Notice:** If you receive a notice under Section 139(9) (Defective Return) or Section 143(1) regarding a turnover mismatch, simply reply by attaching your broker's Tax P&L statement. Explicitly state in your response: *"Turnover has been calculated based on the Absolute Profit and Loss method as per the ICAI 8th Edition Guidance Note on Tax Audit u/s 44AB (August 2022)."* The assessing officer will drop the query.

---

## 5. Tax Audit Applicability for F&O Traders (AY 2026-27)

Do you need a Chartered Accountant to audit your books? It depends entirely on your Absolute Turnover and your profit margins.

### The Basic Threshold (Section 44AB)
Under **Section 44AB(a)**, a tax audit is required if your business turnover exceeds Rs 1 crore. 

However, the government raised this threshold to **Rs 10 crore**, provided that your cash receipts and cash payments each do not exceed 5% of your total transactions. Because F&O trading is 100% digital and routed through bank accounts, **the Rs 10 crore threshold is effectively applicable to all F&O traders.**

If your Absolute Turnover is below Rs 10 crore, a standard tax audit under 44AB(a) is not required.

### The Section 44AD Trap (The 5-Year Lock-in)
There is a dangerous trap that catches many traders: **Section 44AB(e) read with Section 44AD(4)**.

Section 44AD is a presumptive taxation scheme (turnover limit raised to Rs 3 crore via Finance Act 2023) where you declare a flat 6% profit on digital turnover and skip maintaining detailed books. 

However, if you opted for 44AD in *any of the last 5 years*, and this year you decide to opt out (for example, because you suffered an F&O loss or your profit is less than 6%), **a tax audit becomes mandatory** if your total income exceeds the basic exemption limit. Furthermore, you will be barred from re-entering the 44AD scheme for the next 5 years.

*Note: Most CAs advise active F&O traders to avoid Section 44AD entirely and file regular business income under ITR-3 to avoid this lock-in trap.*

---

## 6. Classification, Set-Off, and Carry Forward of F&O Losses

F&O trading is treated as a business. But what kind of business?

Under **Section 43(5) proviso (d)** of the Income Tax Act, trading in derivatives (F&O) on a recognized stock exchange is classified as **NON-[speculative business income](/articles/fo-and-intraday-loss-set-off-rules-can-you-adjust-losses-against-speculative-inc/)**. 
*(Note: Intraday equity trading without taking delivery is classified as speculative. These two must be taxed and set off separately).*

Because F&O is a non-speculative business, you get highly favorable rules for your losses:

*   **Same Year Set-Off (Section 71):** You can set off your F&O losses against almost any other income in the same financial year. This includes interest income, rental income, capital gains, and other business income. **The only exception is Salary.** You cannot set off F&O losses against your salary income.
*   **Carry Forward (Section 72):** If you still have unabsorbed F&O losses after setting them off, you can carry them forward for **8 consecutive assessment years**. In future years, these carried-forward losses can only be set off against business income (both speculative and non-speculative).

**Crucial Rule:** To carry forward your F&O losses, you *must* file your ITR before the original due date. If you file a belated return, your right to carry forward the loss is permanently forfeited.

---

## 7. Due Dates, Forms, and Penalties for AY 2026-27

F&O traders must maintain books of account under **Section 44AA** if their business income exceeds Rs 1.2 lakh OR their turnover exceeds Rs 10 lakh in any of the last 3 years. Since broker statements and bank statements serve as your books, simply keeping them organized is sufficient.

### Which ITR Form to File?
F&O traders must file **ITR-3**. 
You can only use ITR-4 if you are opting for the Section 44AD presumptive scheme AND you have no other conditions that mandate ITR-3 (such as total income above Rs 50 lakh, capital gains, foreign assets, or holding unlisted equity).

### Important Deadlines for AY 2026-27 (FY 2025-26)
*   **ITR-3 (Non-Audit Cases):** 31 August 2026 *(Note: The traditional July 31 deadline was extended to August 31 via the Finance Act 2026).*
*   **Tax Audit Report (Form 3CA/3CB-3CD):** 30 September 2026.
*   **ITR-3 (Audit Cases):** 31 October 2026.

### The Cost of Missing an Audit
If your turnover exceeds Rs 10 crore (or you trigger the 44AD trap) and you fail to get a tax audit, the consequences are severe. 

Under **Section 271B**, the levy for missing a tax audit is **0.5% of your turnover OR Rs 1,50,000, whichever is LOWER.** 
*(Legal Update: The Finance Act 2026 converted this from a 'penalty' to a 'fee' status to reduce litigation, but the financial amount remains unchanged).*

---

## Frequently Asked Questions (FAQs)

**1. Do brokers report F&O turnover to the Income Tax Department?**
Yes. Stockbrokers are legally mandated under Section 285BA to report your derivative transactions to the Income Tax Department via the Statement of Financial Transactions (SFT). This data appears in your AIS.

**2. Do I need to add options premium received to my F&O turnover?**
No. Per the ICAI 8th Edition Guidance Note on Tax Audit (August 2022), F&O turnover is strictly the sum of absolute profits and absolute losses. Premium received on options writing is no longer added separately.

**3. Can I set off F&O losses against my salary income?**
No. Under Section 71 of the Income Tax Act, F&O business losses can be set off against any income (like capital gains, rental income, or interest) EXCEPT salary income in the same financial year.

**4. Which ITR form should F&O traders file?**
F&O traders must file ITR-3. ITR-4 can only be used if you are opting for Section 44AD presumptive taxation and have no other conditions mandating ITR-3 (like capital gains or total income over Rs 50 lakh).

**5. What is the penalty for missing a mandatory [F&O tax audit](/articles/fo-tax-audit-applicability-fy-2024-25-the-ultimate-diagnostic-guide/)?**
Under Section 271B (amended to a 'fee' by Finance Act 2026), the levy for failing to get a tax audit is 0.5% of your turnover or Rs 1,50,000, whichever is lower.

---
*Disclaimer: The information provided in this article is based on the Income Tax Act, 1961, and the latest amendments up to the Finance Act 2026. Tax laws are subject to change. Always consult a qualified Chartered Accountant before filing your returns or responding to tax notices.*

---

## Official sources

<!-- bulk-citation-block:v1 -->

*Source basis: The references below point to the official Indian tax sources used to inform this article. The article has not completed our full source-verification review; treat it as educational guidance only and consult a qualified Chartered Accountant before acting on it.*

- [Income Tax e-Filing Portal: ITR forms and utilities](https://www.incometax.gov.in/iec/foportal/downloads/income-tax-returns)
- [ICAI: Guidance Note on Tax Audit under Section 44AB](https://www.icai.org/post/guidance-note-on-tax-audit-under-section-44ab-of-the-income-tax-act-1961)
- [Income Tax Department: Income-tax Rules, 1962](https://www.incometaxindia.gov.in/income-tax-rules)
- [Income Tax Department: CBDT notifications](https://www.incometaxindia.gov.in/notifications)
- [Income Tax Department: Finance Acts](https://www.incometaxindia.gov.in/finance-acts)

