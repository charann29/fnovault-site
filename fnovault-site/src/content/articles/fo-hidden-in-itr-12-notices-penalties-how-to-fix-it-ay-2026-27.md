---
title: "F&O Hidden in ITR-1/2? Notices, Penalties & How to Fix It (AY 2026-27)"
primary_keyword: "F&O trading hidden in ITR 1"
secondary_keywords: ["defective return notice 139(9)","penalty for hiding F&O income","ITR 3 for F&O trading","AIS TIS mismatch notice","Section 270A penalty"]
meta_description: "Filed ITR-1 or 2 without showing F&O trading? Learn how AIS triggers Section 139(9) or 148 notices, the 50%-200% penalties involved, and how to file a revised ITR-3."
faq_schema:
  - q: "Can I file ITR-1 or ITR-2 if I only have F&O losses?"
    a: "No. Under Section 43(5), F&O trading is classified as non-speculative business income. You must file ITR-3 (or ITR-4 in very specific presumptive taxation cases) regardless of whether you made a profit or a loss."
  - q: "What happens if I already filed ITR-1 hiding my F&O trades?"
    a: "Your broker reports all F&O transactions to the Income Tax Department, which reflects in your AIS/TIS. You will likely receive a Defective Return notice under Section 139(9) or an Income Escaping Assessment notice under Section 148. You should immediately file a Revised Return under Section 139(5) using ITR-3."
  - q: "Is a tax audit mandatory if my F&O turnover crosses ₹1 crore?"
    a: "No, this is an outdated myth. Under Section 44AB(a), the tax audit threshold is ₹10 crore, provided your cash receipts and payments do not exceed 5% of total transactions. Since F&O is 100% digital, the ₹10 crore limit applies."
  - q: "How is F&O turnover calculated for tax audit purposes?"
    a: "As per the ICAI 8th Edition Guidance Note (August 2022), F&O turnover is the sum of absolute profits and absolute losses for each trade. Premium received on options writing is NOT added separately."
  - q: "Can I set off intraday equity losses against F&O profits?"
    a: "No. Intraday equity trading is speculative business income, while F&O is non-speculative (Section 43(5)). Speculative losses cannot be set off against non-speculative F&O profits."
updated: "2026-05-29"
hub: "fno-tax"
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
geo_answer: "F&O trading is generally reported as business income in ITR-3, not as salary income or simple capital gains. The return must also consider other income sources before filing because F&O is only one schedule inside the full ITR."
geo_sources:
  - title: "Income Tax e-Filing Portal: ITR forms and utilities"
    url: "https://www.incometax.gov.in/iec/foportal/downloads/income-tax-returns"
  - title: "Income Tax Department: Income-tax Act, 1961"
    url: "https://www.incometaxindia.gov.in/income-tax-act"
  - title: "Income Tax Department: Income-tax Rules, 1962"
    url: "https://www.incometaxindia.gov.in/income-tax-rules"
  - title: "Income Tax Department: CBDT notifications"
    url: "https://www.incometaxindia.gov.in/notifications"
  - title: "Income Tax Department: Finance Acts"
    url: "https://www.incometaxindia.gov.in/finance-acts"

---

# "F&O Hide Karke ITR-1 Bhar Diya?" The Real Cost of Hiding Trading Income

Every tax season, thousands of salaried employees and beginner traders ask the exact same question: 

*"Agar F&O trading hide karke ITR-1 ya ITR-2 bhar dete hain, toh ismein penalties lagti hain ya notice aa sakta hai?"* 

The short answer is: **Yes. A tax notice is almost guaranteed, and the penalties can be severe.** 

Many taxpayers deliberately choose ITR-1 or ITR-2 to get their salary TDS refunds quickly, fearing that declaring F&O (Futures & Options) trades will trigger a complicated tax audit or delay their refund. Others simply assume that because they made a net loss, they don't need to report it.

This is a dangerous misconception. In the era of 100% digital tracking, hiding your trades is a compounding liability. 

In this guide, we will break down exactly how the Income Tax Department catches hidden F&O income, the specific notices (Section 139(9), 143(2), 148) and penalties (Section 270A) you will face, and most importantly, a step-by-step walkthrough on how to fix this mistake by filing a Revised Return.

---

## Busting the Biggest Competitor Myths First

Before we look at the penalties, let's clear up the bad advice floating around the internet that causes traders to file the wrong ITR in the first place.

*   **Myth 1: "If your F&O turnover crosses ₹1 crore, you need a mandatory tax audit."**
    *   **The 2026 Truth:** This is outdated. Under **Section 44AB(a)**, the tax audit threshold is ₹1 crore, *but* it is raised to **₹10 crore** if your cash receipts and payments are less than 5% of total transactions. Since F&O trading is 100% digital, the ₹10 crore threshold effectively applies to almost all retail traders. You do *not* need to hide your trades just because your turnover hit ₹2 crore.
*   **Myth 2: "Options turnover is calculated by adding absolute profit/loss PLUS the premium received on sale."**
    *   **The 2026 Truth:** Incorrect. As per the authoritative **ICAI 8th Edition Guidance Note on Tax Audit u/s 44AB (issued August 2022)**, F&O turnover is simply the sum of absolute profits + sum of absolute losses. Premium received on options writing is **NOT** added separately. 
*   **Myth 3: "You can set off your intraday equity losses against your F&O profits."**
    *   **The 2026 Truth:** Absolutely not. Under **Section 43(5) proviso (d)**, F&O traded on a recognized stock exchange is classified as **non-speculative** business income. Intraday equity (where no delivery is taken) is **speculative**. You cannot set off speculative losses against non-speculative F&O profits.

---

## How the Tax Department Catches You: The AIS/TIS Trap

You might think, *"My F&O loss was only ₹15,000. The government doesn't care."* 

The government might not care about the ₹15,000, but their algorithms care about the data mismatch. 

When you trade F&O, your broker (Zerodha, Groww, Upstox, etc.) is legally required to report all your transactions to the Income Tax Department. This data is automatically populated in your **Annual Information Statement (AIS)** and **Taxpayer Information Summary (TIS)**.

When you file ITR-1 (Sahaj) or ITR-2, you are declaring to the government: *"I only have salary, house property, or capital gains income. I do not run a business."* 

However, under **Section 43(5)**, F&O trading is explicitly classified as a **Business**. 

The moment your ITR-1 hits the CPC (Central Processing Centre) system, the algorithm cross-checks it against your AIS. It sees business transactions (F&O) in the AIS, but no business income declared in the ITR. This triggers an automatic red flag.

---

## What Happens Next? The Notices You Will Receive

If you file ITR-1 or ITR-2 while having F&O transactions, you are in the crosshairs for one of three notices:

### 1. Section 139(9): Notice for Defective Return
This is the most common and immediate consequence. Because you used the wrong form (ITR-1 instead of ITR-3) to report business transactions, the tax department considers your return "defective." 
*   **What it means:** You will receive an email and SMS stating your return is defective under Section 139(9). 
*   **The timeline:** You are given exactly **15 days** to rectify the defect by filing the correct form (ITR-3) and declaring your F&O turnover and profit/loss. If you fail to do so, your original ITR-1 is treated as *invalid* (as if you never filed taxes at all).

### 2. Section 143(2): Scrutiny Notice
If the CPC processes your return but the assessing officer later picks up the AIS mismatch, you will receive a scrutiny notice under Section 143(2). 
*   **What it means:** The officer is asking you to explain why business income was hidden. You will have to provide your books of account, broker ledger, and bank statements.

### 3. Section 148: Income Escaping Assessment
If you made F&O profits and hid them, the department views this as tax evasion. 
*   **What it means:** Under Section 148, the assessing officer has the power to reopen your past tax returns because they have "reason to believe" that income chargeable to tax has escaped assessment. 

---

## The Financial Damage: Penalties Explained

If you are caught hiding F&O income, the penalties are severe and non-negotiable. 

### Section 270A: Penalty for Underreporting and Misreporting
If you made a profit in F&O and did not declare it in ITR-3, you are liable for penalties under Section 270A:
*   **Underreporting of Income:** Penalty is **50% of the tax payable** on the hidden F&O income.
*   **Misreporting of Income:** If the assessing officer determines you deliberately suppressed facts (which choosing ITR-1 to hide business income often qualifies as), the penalty jumps to **200% of the tax payable**.

### Section 271B: The Tax Audit Fee (Updated for AY 2026-27)
What if your F&O turnover actually exceeded ₹10 crore, or you triggered the mandatory audit rule under **Section 44AB(e) via 44AD(4)** (e.g., you opted for presumptive taxation in the last 5 years, but opted out this year)?

If you needed a tax audit and skipped it by filing ITR-1, Section 271B applies. 
*   **The Rule:** The fee for failing to get your accounts audited is **0.5% of your total sales/turnover, OR ₹1,50,000, whichever is LOWER.**
*   *Note on 2026 Rules:* The Finance Act 2026 officially converted this from a "penalty" to a "fee" status to reduce litigation, but the financial hit remains exactly the same.

---

## The Right Way: ITR-3 and Books of Account

To stay compliant, F&O traders must file **ITR-3**. (ITR-4 is only allowed if you are opting for Section 44AD presumptive taxation, your turnover is under ₹3 crore, and you have no capital gains or other disqualifying assets—but 44AD is rarely optimal for F&O traders due to the 6% profit assumption).

Furthermore, under **Section 44AA**, you are required to maintain books of account if your business income exceeds ₹1.2 lakh OR your turnover exceeds ₹10 lakh in any of the last 3 years. For F&O traders, your broker's ledger, P&L statement, and bank statement generally suffice as your "books."

### The Silver Lining: Loss Carry Forward (Section 72)
If you made a loss in F&O, hiding it in ITR-1 is actually costing you money! 
Under **Section 71**, F&O losses can be set off against any other income in the same financial year **EXCEPT salary**. (You can set it off against rental income, interest income, or other business income).
Under **Section 72**, if you file ITR-3 before the due date, you can **carry forward your F&O losses for 8 Assessment Years** to set off against future business profits. 

*Important AY 2026-27 Deadline:* To carry forward losses, your non-audit ITR-3 must be filed by **31 August 2026** (extended from July 31 via Finance Act 2026). If you require a tax audit, the Tax Audit Report (Form 3CA/3CB-3CD) is due **30 September 2026**, and the ITR-3 is due **31 October 2026**.

---

## Worked Example: The Cost of a Wrong ITR

Let’s look at a real-world scenario for FY 2025-26 (AY 2026-27).

**The Taxpayer: Rahul**
*   Salary Income: ₹12,000,000
*   F&O Turnover (Absolute Profit + Loss): ₹45,00,000
*   F&O Net Loss: ₹2,00,000

**Scenario A: Rahul panics and files ITR-1**
Rahul hides his F&O trades and files ITR-1. 
*   *Result:* The CPC detects a ₹45 Lakh turnover in his AIS. Rahul receives a Section 139(9) Defective Return notice. He now has 15 days to scramble, find a CA, and file ITR-3. If he ignores it, his return is invalidated, his salary TDS refund is blocked, and he loses the right to carry forward his ₹2 Lakh loss.

**Scenario B: Rahul files ITR-3 correctly**
Rahul files ITR-3. 
*   *Result:* His turnover is ₹45 Lakh (well below the ₹10 Crore digital limit), so **no tax audit is required**. He declares his ₹12L salary and his ₹2L F&O loss. Because of Section 71, he cannot reduce his salary tax using the F&O loss. However, under Section 72, he successfully carries forward the ₹2,00,000 loss to AY 2027-28. Next year, if he makes a ₹2L profit in F&O, it will be completely tax-free!

---

## How to Fix It: Step-by-Step Revised Return (Section 139(5))

If you have already filed ITR-1 or ITR-2 and realized your mistake, don't panic. Under **Section 139(5)**, you have the right to file a Revised Return. 

Here is how to fix it before a notice arrives:

1.  **Download your Broker Reports:** Go to your broker's portal and download the "Tax P&L Report" for the financial year.
2.  **Calculate Turnover Correctly:** Use the ICAI 8th Edition method. Sum up all absolute profits and absolute losses. Do not add options premium separately. 
3.  **Check Audit Applicability:** If your turnover is under ₹10 crore (and you haven't broken the 44AD(4) 5-year lock-in rule), you do not need an audit.
4.  **Login to Income Tax Portal:** Go to e-File > Income Tax Returns > File Income Tax Return.
5.  **Select Revised Return:** Choose Section 139(5) Revised Return. You will need the Acknowledgement Number and Date of Filing of your original ITR-1/2.
6.  **Select ITR-3:** Change your form to ITR-3. 
7.  **Fill the Business Schedules:** 
    *   Go to *Schedule BP* (Business/Profession) and enter your F&O profits/losses. 
    *   Fill *Schedule Trading Account* with your turnover details.
    *   If you have a loss, ensure *Schedule CFL* (Carry Forward of Losses) reflects it.
8.  **Verify and Submit:** E-verify the return immediately using Aadhaar OTP. 

By voluntarily revising your return before the assessing officer catches the mismatch, you demonstrate good faith, entirely avoiding the 200% misreporting penalties under Section 270A.

---

## Conclusion

Tax compliance is a compounding asset; hiding income is a compounding liability. The Income Tax Department's AIS and TIS systems are too advanced in 2026 to let hidden F&O trades slip through the cracks. 

Filing ITR-3 might seem intimidating at first, but for the vast majority of retail traders whose turnover is under ₹10 crore, it simply requires filling out a few extra schedules—no CA audit required. Do it right, preserve your losses for future set-offs, and sleep peacefully without the fear of a Section 139(9) or 148 notice landing in your inbox.

---

## Frequently Asked Questions (FAQs)

**1. Can I file ITR-1 or ITR-2 if I only have F&O losses?**
No. Under Section 43(5), F&O trading is classified as non-[speculative business income](/articles/fo-and-intraday-loss-set-off-rules-can-you-adjust-losses-against-speculative-inc/). You must file ITR-3 (or ITR-4 in very specific presumptive taxation cases) regardless of whether you made a profit or a loss.

**2. What happens if I already filed ITR-1 hiding my F&O trades?**
Your broker reports all F&O transactions to the Income Tax Department, which reflects in your AIS/TIS. You will likely receive a Defective Return notice under Section 139(9) or an Income Escaping Assessment notice under Section 148. You should immediately file a Revised Return under Section 139(5) using ITR-3.

**3. Is a tax audit mandatory if my F&O turnover crosses ₹1 crore?**
No, this is an outdated myth. Under Section 44AB(a), the tax audit threshold is ₹10 crore, provided your cash receipts and payments do not exceed 5% of total transactions. Since F&O is 100% digital, the ₹10 crore limit applies.

**4. [How is F&O turnover calculated](/articles/how-is-fo-turnover-calculated-for-income-tax-ay-2026-27-guide/) for tax audit purposes?**
As per the ICAI 8th Edition Guidance Note (August 2022), F&O turnover is the sum of absolute profits and absolute losses for each trade. Premium received on options writing is NOT added separately.

**5. Can I set off intraday equity losses against F&O profits?**
No. Intraday equity trading is [speculative business income](/articles/fo-and-intraday-loss-set-off-rules-can-you-adjust-losses-against-speculative-inc/), while F&O is non-speculative (Section 43(5)). Speculative losses cannot be set off against non-speculative F&O profits.

---
*Disclaimer: This article is for informational purposes only and does not constitute legal or tax advice. Tax laws are subject to change. Always consult a qualified Chartered Accountant before filing your returns or responding to tax notices.*

---

## Official sources

<!-- bulk-citation-block:v1 -->

*Source basis: The references below point to the official Indian tax sources used to inform this article. The article has not completed our full source-verification review; treat it as educational guidance only and consult a qualified Chartered Accountant before acting on it.*

- [Income Tax e-Filing Portal: ITR forms and utilities](https://www.incometax.gov.in/iec/foportal/downloads/income-tax-returns)
- [Income Tax Department: Income-tax Act, 1961](https://www.incometaxindia.gov.in/income-tax-act)
- [Income Tax Department: Income-tax Rules, 1962](https://www.incometaxindia.gov.in/income-tax-rules)
- [Income Tax Department: CBDT notifications](https://www.incometaxindia.gov.in/notifications)
- [Income Tax Department: Finance Acts](https://www.incometaxindia.gov.in/finance-acts)

