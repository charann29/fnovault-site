# F&O Pipeline — Smoke Test Report

_Generated: 2026-05-27T20:59:15.368327Z · Runtime: 281.6s · Verdict: **✅ PASS**_


## Criteria (11/11 passed)

| # | Check | Result | Detail |
|---|-------|--------|--------|
| 1 | GEMINI_API_KEY set | ✅ | len=39, prefix=AIza… |
| 2 | DB schema complete | ✅ | 17 tables present |
| 3 | Blog scraped (>=1) | ✅ | 2 blog sources stored |
| 4 | YouTube scraped (>=1) | ✅ | 1 videos stored |
| 5 | Claims extracted (>=1) | ✅ | 35 claims |
| 6 | Claims fact-checked (>=1) | ✅ | 5 claims verified |
| 7 | Questions mined (>=1) | ✅ | 4 questions extracted |
| 8 | Top question quality | ✅ | score=9: What is Presumptive taxation? |
| 9 | Q&A generated (>=1) | ✅ | 2 Q&A entries |
| 10 | Article drafted (>=1) | ✅ | 1 draft articles |
| 11 | No fatal tracebacks | ✅ | clean |

## Sample Outputs

### Blog
- **FandO Taxation in India: Everything an F&O Trader Should Know About Return Filing** (1130 words)
- `https://cleartax.in/s/fo-trader-return-filing`

### YouTube
- Video `zdO4Nk5nFFQ` (CA Rachana Phadke Ranade)
- Views: 157,575 · Transcript length: 19250 chars

### Claims

- _[correct/other]_ The Income Tax Act classifies F&O income as business Income and should be reported in the Income Tax Returns (ITR).
- _[partial/set_off]_ Further, any F&O loss is allowed to be set off against other income, and the excess loss can be carried forward to the subsequent year.

### Questions Mined

- What is presumptive tax structure?
- What is Presumptive taxation and loss on Trading F&O?

### Q&A Sample
**Q:** What is presumptive tax structure?

**A:** The presumptive tax structure under Section 44AD is a simplified tax scheme where businesses declare profits at a presumed rate. From FY 2023-24, the turnover limit for this scheme is Rs 3 crore, provided cash receipts and payments each do not exceed 5% of the total.

### Article Draft
- **What is Presumptive Tax Structure? The Ultimate 2026 Guide for F&O Traders & Businesses** (2394 words) — slug `what-is-presumptive-tax-structure-the-ultimate-2026-guide-for-fo-traders-busines`

### API Spend

- gemini: $0.0000 across 13 calls
- youtube: $0.0000 across 2 calls
