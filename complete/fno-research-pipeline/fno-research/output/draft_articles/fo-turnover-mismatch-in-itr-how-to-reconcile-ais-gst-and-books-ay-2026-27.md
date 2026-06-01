```markdown
---
title: "F&O Turnover Mismatch in ITR? How to Reconcile AIS, GST, and Books (AY 2026-27)"
slug: "fno-turnover-mismatch-itr-reconciliation"
primary_keyword: "F&O turnover mismatch in ITR"
secondary_keywords: ["how to calculate F&O turnover", "tax audit limit for options trading", "AIS TIS turnover difference", "Section 44AB tax audit"]
meta_description: "Confused by F&O turnover differences in AIS, GST, and your broker statement? Learn exactly which turnover to show in your ITR and how to reply to tax notices."
faq_schema:
  - q: "I have 9 lakhs turnover from options trading but my actual profit is a loss of Rs 18,000. Do I pay tax on 9 lakhs?"
    a: "No. Income tax is paid on your net profit, not your turnover. Your turnover of 9 lakhs is only used to determine if a Tax Audit under Section 44AB is required. Your Rs 18,000 loss can be carried forward for 8 years to offset future business profits."
  - q: "I scalp options daily and my broker shows a turnover of 12 Crores. Is this legal, and do I need an audit?"
    a: "Yes, it is legal. However, SEBI/broker turnover (gross transaction value) is different from Income Tax turnover. You must recalculate your turnover using the ICAI 'Absolute Profit + Absolute Loss' method. If your recalculated digital turnover is under Rs 10 Crores, a tax audit is generally not required."
  - q: "If there is a turnover difference between AIS and my books, which turnover should I show in the ITR return?"
    a: "You must always report the turnover as per your Books of Accounts, calculated using the ICAI 8th Edition Guidance Note method. You should keep a reconciliation statement ready to explain the difference if the Income Tax Department issues a notice."
  - q: "What is the penalty if I miss the tax audit for my F&O trading?"
    a: "Under Section 271B (amended to a 'fee' by Finance Act 2026), failing to get a mandatory tax audit attracts a fee of 0.5% of your turnover OR Rs 1,50,000, whichever is lower."
  - q: "Can I file ITR-4 for F&O trading?"
    a: "Generally, F&O traders must file ITR-3. ITR-4 is only allowed if you are opting for the Section 44AD presumptive taxation scheme and have no other disqualifying conditions (like total income > Rs 50 lakh, capital gains, or foreign assets)."
reviewed_by: "CA Abhishek Boddu"
updated: "2026-05-29"
---

*Disclaimer: This article is for informational and educational purposes only and does not constitute professional tax advice. Tax laws are subject to change. Always consult a qualified Chartered Accountant before filing your returns. Reviewed by CA Abhishek Boddu.*

If you are an active Futures & Options (F&O) trader, you have likely logged into the Income Tax portal, checked your Annual Information Statement (AIS), and panicked. Your broker statement might show a turnover of Rs 50 Lakhs, your AIS shows Rs 15 Crores, and if you have a GST registration, your GST returns might show something entirely different. 

This leads to the most common question traders ask their CAs: **"IS mai turnover difference hai to kon si turnover ITR return mai show kere?"** *(If there is a turnover difference, which turnover should I show in my ITR?)*

Most articles on the web completely ignore this reconciliation nightmare. Worse, they give you outdated advice—like telling you to add the "premium received on the sale of options" to your turnover. **That rule is dead.** 

In this definitive guide for AY 2026-27, we will explain exactly how to calculate your F&O turnover, which number goes into your ITR, how to reconcile the mismatches, and how to reply to Income Tax notices.

---

## The Root Cause: Why Do F&O Turnover Mismatches Happen?

Turnover mismatches occur because different regulatory bodies define "turnover" differently:

1. **SEBI / Broker Turnover:** Brokers report the *Gross Transaction Value* (Contract Note Value) to the exchanges. If you buy 1 lot of Nifty at Rs 10,000 and sell it at Rs 10,500, the exchange sees a transaction value of Rs 20,500. This inflated number often gets reported to your AIS/TIS.
2. **GST Turnover:** If you have a GST registration (perhaps for a side business or YouTube channel), GST turnover is based on the aggregate value of taxable supplies. Securities (like F&O) are generally excluded from GST, but reporting errors or mixed business incomes cause mismatches between GSTR-1/3B and your ITR.
3. **Income Tax Turnover:** The Income Tax Department relies on the Institute of Chartered Accountants of India (ICAI) to define F&O turnover. This is based purely on the *Absolute Profit and Loss* of your trades.

---

## How to Calculate F&O Turnover Correctly (The 2026 Rule)

Let’s kill the biggest myth on the internet right now. **You do NOT add the premium received on options writing to your turnover.** 

As per the authoritative **ICAI 8th Edition Guidance Note on Tax Audit u/s 44AB (issued 19 August 2022)**, F&O turnover is calculated as follows:

**F&O Turnover = (Sum of Absolute Profits) + (Sum of Absolute Losses)**

*Absolute* means you ignore the negative sign. A loss of Rs 10,000 is treated as a positive Rs 10,000 for the sake of calculating turnover. 

### Worked Example (Real Numbers)
Let’s say you took three trades in FY 2025-26:
*   **Trade 1 (Nifty Call):** Profit of Rs 40,000
*   **Trade 2 (BankNifty Put):** Loss of Rs -25,000
*   **Trade 3 (Reliance Futures):** Profit of Rs 5,000

**Your Income Tax Turnover is:**
40,000 + 25,000 (ignoring the minus sign) + 5,000 = **Rs 70,000.**

Even if your broker's gross transaction value was Rs 2 Crores, your actual business turnover for Income Tax purposes is only Rs 70,000.

---

## "IS mai turnover difference hai to kon si turnover ITR return mai show kere?"

**The Answer:** You must **ALWAYS** report the turnover as per your **Books of Accounts** (calculated using the ICAI Absolute Method) in your ITR. 

Do not blindly copy the inflated figure from your AIS/TIS or Form 26AS into your ITR just out of fear. Under **Section 44AA** of the Income Tax Act, you are required to maintain books of account if your business income exceeds Rs 1.2 lakh or turnover exceeds Rs 10 lakh in any of the last 3 years. Your ITR must reflect the reality of your audited or unaudited books.

However, because the Income Tax portal's automated systems compare your ITR against your AIS, reporting a lower turnover *will* likely trigger a compliance mismatch query. You must be prepared to reconcile it.

---

## Step-by-Step: Reconciling Books, AIS/TIS, and GST

To protect yourself from tax notices, you (or your CA) must prepare a **Reconciliation Statement** before filing your ITR-3. Keep this document saved in your Google Drive or local files.

### The Reconciliation Template

| Particulars | Amount (Rs) |
| :--- | :--- |
| **Turnover as per AIS / TIS (Gross Transaction Value)** | **15,00,00,000** |
| *Less:* Gross buy/sell value of underlying contracts not applicable for IT turnover | (14,99,50,000) |
| *Add:* Absolute Losses (converted to positive) | 20,000 |
| **Actual F&O Turnover as per Books of Accounts (ICAI Method)** | **70,000** |

If you also file GST returns, add a secondary reconciliation:
*   **Turnover as per GSTR-1 / GSTR-9:** Rs 15,00,000 (e.g., from consulting)
*   **Add:** F&O Turnover (Exempt/Non-GST supply): Rs 70,000
*   **Total Turnover to report in ITR-3:** Rs 15,70,000

---

## Handling Income Tax Notices for Turnover Mismatch

If you receive a notice or a query on the Compliance Portal regarding a mismatch between your AIS and your filed ITR, do not panic. This is a routine automated query.

**Draft Response Template for the IT Portal:**

> *"Dear Sir/Madam,*
> 
> *The turnover reported in the Annual Information Statement (AIS) reflects the Gross Transaction Value of securities traded on the exchange. However, my income is derived from Futures & Options (F&O) trading.*
> 
> *As per the ICAI 8th Edition Guidance Note on Tax Audit u/s 44AB (issued August 2022), the turnover for F&O transactions must be calculated as the sum of absolute profits and absolute losses. Premium received on the sale of options is not to be added separately.*
> 
> *I have calculated my turnover strictly as per the ICAI guidelines, which amounts to Rs [Insert Your Turnover]. The same has been correctly reported in my Books of Accounts and my filed ITR. I have attached the broker's Tax P&L statement and my reconciliation statement for your reference.*
> 
> *Kindly drop the mismatch query.*
> *Thank you."*

---

## Tax Audit Thresholds for F&O (AY 2026-27)

Once you have calculated your correct absolute turnover, you need to know if a Tax Audit under **Section 44AB** is mandatory. 

### 1. The Basic Rs 10 Crore Limit
Under **Section 44AB(a)**, a tax audit is required if your business turnover exceeds Rs 1 Crore. However, this threshold is raised to **Rs 10 Crores** IF your cash receipts and cash payments each do not exceed 5% of the total. 
*Since F&O trading is 100% digital (executed via bank accounts and demat), the Rs 10 Crore threshold is effectively applicable to all F&O traders.*

### 2. The Section 44AD "Lock-in" Trap
This is where many traders get caught. Under **Section 44AB(e) read with Section 44AD(4)**:
If you opted for the presumptive taxation scheme (Section 44AD) in *any of the last 5 years*, and this year you decide to opt out (because you incurred an F&O loss or your profit is less than 6%), **a tax audit becomes MANDATORY**, regardless of your turnover, provided your total income exceeds the basic exemption limit. You will also be barred from re-entering 44AD for the next 5 years.

*(Note: The Section 44AD turnover limit was raised to Rs 3 Crores by the Finance Act 2023, provided cash transactions are under 5%).*

### 3. The Cost of Missing an Audit
If you are required to get an audit and you fail to do so, **Section 271B** applies. 
*Crucial 2026 Update:* The Finance Act 2026 converted this from a "penalty" to a "fee" to reduce litigation. The amount remains unchanged: **0.5% of your turnover OR Rs 1,50,000, whichever is LOWER.**

---

## Filing Your ITR: Forms, Due Dates, and Losses

### Which ITR Form?
F&O traders must file **ITR-3**. 
You can only file ITR-4 if you are opting for the 44AD presumptive scheme AND you have no other disqualifying conditions (like total income above Rs 50 lakh, foreign assets, capital gains, or unlisted equity holdings). For 99% of active traders, ITR-3 is the correct form.

### Treatment of F&O Losses
Under **Section 43(5)** of the Income Tax Act, F&O trading on a recognized stock exchange is classified as **NON-speculative business income**. (Note: Intraday equity trading without delivery is speculative).

*   **Same Year Set-Off (Section 71):** You can set off your F&O losses against any other income in the same financial year **EXCEPT Salary income**. You can set it off against interest, rental income, or capital gains.
*   **Carry Forward (Section 72):** If you still have unabsorbed F&O losses, you can carry them forward for **8 assessment years**. However, in future years, they can only be set off against *business income*. 
*   *Warning:* You MUST file your ITR before the due date to preserve the right to carry forward losses.

### Due Dates for AY 2026-27 (FY 2025-26)
Pay close attention to the deadlines, as missing them means losing your ability to carry forward losses:
*   **ITR-3 (Non-Audit Cases):** 31 August 2026 *(Extended from 31 July via Finance Act 2026)*
*   **Tax Audit Report (Form 3CA/3CB-3CD):** 30 September 2026
*   **ITR-3 (Audit Cases):** 31 October 2026

---

## Frequently Asked Questions (FAQs)

**1. I have 9 lakhs turnover from options trading but my actual profit is a loss of Rs 18,000. Do I pay tax on 9 lakhs?**
No. Income tax is paid on your net profit, not your turnover. Your turnover of 9 lakhs is only used to determine if a Tax Audit under Section 44AB is required. Your Rs 18,000 loss can be carried forward for 8 years to offset future business profits.

**2. I scalp options daily and my broker shows a turnover of 12 Crores. Is this legal, and do I need an audit?**
Yes, it is perfectly legal. However, SEBI/broker turnover (gross transaction value) is different from Income Tax turnover. You must recalculate your turnover using the ICAI 'Absolute Profit + Absolute Loss' method. If your recalculated digital turnover is under Rs 10 Crores, a tax audit is generally not required.

**3. If there is a turnover difference between AIS and my books, which turnover should I show in the ITR return?**
You must always report the turnover as per your Books of Accounts, calculated using the ICAI 8th Edition Guidance Note method. You should keep a reconciliation statement ready to explain the difference if the Income Tax Department issues a notice.

**4. What is the penalty if I miss the tax audit for my F&O trading?**
Under Section 271B (amended to a 'fee' by Finance Act 2026 to reduce litigation), failing to get a mandatory tax audit attracts a fee of 0.5% of your turnover OR Rs 1,50,000, whichever is lower.

**5. Can I file ITR-4 for F&O trading?**
Generally, F&O traders must file ITR-3. ITR-4 is only allowed if you are opting for the Section 44AD presumptive taxation scheme and have no other disqualifying conditions (like total income > Rs 50 lakh, capital gains, multiple house properties, or foreign assets).

---
*Disclaimer: The information provided in this article is based on the Income Tax Act, 1961, Finance Act 2026, and ICAI guidelines as of AY 2026-27. Taxation is highly individualized. Please consult a registered Chartered Accountant before making any tax-related decisions.*
```