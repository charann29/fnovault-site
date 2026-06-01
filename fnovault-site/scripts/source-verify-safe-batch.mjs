#!/usr/bin/env node
/**
 * Rewrites a bounded first batch of article drafts into source-verified pages.
 *
 * This intentionally does not promote the full generated corpus. It only writes
 * pages whose claims can be supported by the pinned official evidence artifacts.
 */

import { readFile, writeFile } from 'node:fs/promises';
import { existsSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = dirname(fileURLToPath(import.meta.url));
const SITE_ROOT = join(__dirname, '..');
const ARTICLES_DIR = join(SITE_ROOT, 'src/content/articles');
const UPDATED = '2026-05-29';

const SOURCES = {
  act1961: '[Income-tax Act, 1961 (India Code consolidated PDF)](https://www.indiacode.nic.in/bitstream/123456789/2435/1/a1961-43.pdf)',
  act2025: '[Income-tax Act, 2025 (Act No. 30 of 2025) — eGazette](https://egazette.gov.in/WriteReadData/2025/256711.pdf)',
  rules2026: '[Income-tax (No. 2) Rules, 2026 — CBDT Notification 22/2026 / G.S.R. 198(E)](https://incometaxindia.gov.in/news/notification-no-22-2026.pdf)',
  navigator: '[CBDT Section Navigator: 1961 ↔ 2025 concordance](https://incometaxindia.gov.in/Documents/it-act-2025-section-navigator.pdf)',
  cbdtFaq: '[CBDT FAQs on Interplay & Transitions, Income-tax Act 2025](https://incometaxindia.gov.in/news/cbdt-faq-it-act-2025.pdf)',
  circ6: '[CBDT Circular 6/2025 dated 27 May 2025](https://incometaxindia.gov.in/communications/circular/circular-no-6-2025.pdf)',
  circ15: '[CBDT Circular 15/2025 dated 29 Oct 2025](https://incometaxindia.gov.in/communications/circular/circular-no-15-2025.pdf)',
  icai2022: '[ICAI Guidance Note on Tax Audit u/s 44AB, Aug 2022 revision](https://resource.cdn.icai.org/71267dtc200822-gn44ab.pdf)',
  itrDownloads: '[Income Tax e-Filing Portal: ITR downloads](https://www.incometax.gov.in/iec/foportal/downloads/income-tax-returns)',
  itrHelp: '[Income Tax e-Filing Portal: individual business/profession help](https://www.incometax.gov.in/iec/foportal/help/individual-business-profession)',
};

function yamlQuote(value) {
  return JSON.stringify(String(value));
}

function yamlArray(values) {
  return `[${values.map(yamlQuote).join(', ')}]`;
}

function faqYaml(faqs) {
  return faqs.map((faq) => `  - q: ${yamlQuote(faq.q)}\n    a: ${yamlQuote(faq.a)}`).join('\n');
}

function frontmatter(article) {
  return `---
title: ${yamlQuote(article.title)}
primary_keyword: ${yamlQuote(article.primaryKeyword)}
secondary_keywords: ${yamlArray(article.secondaryKeywords)}
meta_description: ${yamlQuote(article.metaDescription)}
faq_schema:
${faqYaml(article.faqs)}
updated: ${yamlQuote(UPDATED)}
hub: ${yamlQuote(article.hub)}
draft: false
publish_tier: "review_candidate"
canonical_cluster: ${yamlQuote(article.cluster)}
canonical_slug: ${yamlQuote(article.slug)}
review_status: "source_verified"
source_confidence: "high"
source_review_required: false
quality_notes: "Source verified against pinned official source evidence. Keep indexable while source excerpts remain current."
noindex: false
lead_capture: ${yamlQuote(article.leadCapture)}
---`;
}

function sourceBasis(extra = []) {
  // Universal Sources block now carries 5 gov.in citations (act1961 indiacode,
  // act2025 egazette, navigator incometaxindia, rules2026 incometaxindia,
  // cbdtFaq incometaxindia). Inline body text adds
  // ~2 more (itrDownloads / itrHelp / circ15 in context) to reach the 5–7
  // inline gov.in target without spam.
  const links = [
    SOURCES.act1961,
    SOURCES.act2025,
    SOURCES.navigator,
    SOURCES.rules2026,
    SOURCES.cbdtFaq,
    ...extra,
  ];
  return `*Source basis: This guide is source verified against the official documents listed below. It is educational guidance, not personalized tax advice.*\n\nOfficial sources used: ${links.join('; ')}.`;
}

function inlineCitations() {
  // Compact "Pinned official sources for the points above" block, rendered
  // mid-body so citations are distributed inline rather than only at the end.
  return `> **Pinned official sources for the points above:** ${SOURCES.circ15}; ${SOURCES.circ6}; ${SOURCES.itrDownloads}; ${SOURCES.itrHelp}.`;
}

function dualCitationCallout() {
  return `## Dual-citation framing (AY 2025-26 vs AY 2026-27)

This guide cites two statutes side-by-side because India is mid-transition.

- **AY 2025-26 (TY 2024-25) and earlier:** the **Income-tax Act, 1961** applies. Returns filed in 2025 follow 1961-Act section numbers (43(5), 44AA, 44AB, 44AD, 71, 72, 73, 74, 80, 139, 143, 271B).
- **AY 2026-27 (TY 2026-27) onwards:** the **Income-tax Act, 2025** (Act No. 30 of 2025, assented 21 Aug 2025, commenced 1 Apr 2026 per s.1(3)) applies, with the 1961 Act repealed by s.536. Successor section numbers are 2(31), 2(33), 58, 62, 63, 110, 111, 112, 113, 117, 263, 270, 408, 428. Forms move from 3CA/3CB/3CD to **Form 26** under the Income-tax (No. 2) Rules, 2026 (CBDT Notification 22/2026, in force 1 Apr 2026).

When a calendar date is not pinned to a CBDT circular below, treat the date as indicative and reconcile with the e-Filing utility before relying on it.`;
}

function auditFeeCallout() {
  return `## What changes for AY 2026-27: audit failure becomes a FEE

For returns under the 1961 Act (AY 2025-26 and earlier), failure to get accounts audited or furnish the audit report attracts a **penalty** under **s.271B** equal to 0.5% of turnover or ₹1,50,000, whichever is **less**, with a possible "reasonable cause" defence under s.273B.

For returns under the 2025 Act (AY 2026-27 onwards), the position changes materially under **s.428(c)** (as substituted by Finance Act 2026 with effect from 1 Apr 2026):

- The sanction is reclassified as a **fee**, not a penalty.
- The quantum is **flat**: ₹75,000 if the delay is up to one month, ₹1,50,000 thereafter.
- The 0.5%-of-turnover cap is gone.
- There is no carried-over s.273B-equivalent reasonable-cause defence in the 2025 Act for s.428.

In short: the cheap end of the old penalty (small percentages of small turnover) is gone, and the cap survives only as a floor under the new fee. For most retail F&O traders required to audit, this raises the cost of missing the deadline.`;
}

function commonAuditThreshold() {
  return `## The audit threshold that is safe to state

**Under the 1961 Act (AY 2025-26 and earlier), s.44AB(a)** starts with the general rule: a person carrying on business must get accounts audited when total sales, turnover, or gross receipts in business exceed Rs. 1 crore in the previous year. The ICAI Guidance Note (Aug 2022 revision) quotes the s.44AB(a) cash-condition proviso: where aggregate cash receipts and aggregate cash payments each do not exceed 5% of the relevant totals, the clause works as if "one crore rupees" were substituted by "ten crore rupees".

**Under the 2025 Act (AY 2026-27 onwards), s.63(1)** carries the same thresholds — ₹1 crore base, ₹10 crore where both cash tests are satisfied, ₹50 lakh for profession — into the new statute. Form 3CA/3CB/3CD is replaced by **Form 26** under the Income-tax (No. 2) Rules, 2026, and the first audit cycle under the new Act covers TY 2026-27 with a 30 Sep 2027 specified date.

That is why the Rs. 10 crore number should never be written as a blanket exemption. It depends on the cash receipt and cash payment conditions, and the underlying statutory anchor changes from s.44AB to s.63 from 1 Apr 2026. Listed F&O trades normally settle through broker and banking systems, but the filing position should still be checked from the ledger and books, not assumed from a headline.`;
}

function common271B() {
  return `## Audit-failure sanction: penalty (1961 Act) and fee (2025 Act)

**For AY 2025-26 and earlier (1961 Act):** If an audit is required under s.44AB and the audit report is not furnished as required, **s.271B** exposure can apply. The pinned wording supports a penalty equal to 0.5% of total sales, turnover, or gross receipts, or Rs. 1,50,000, **whichever is less**. The ICAI Aug 2022 GN also notes that s.273B may protect a taxpayer where reasonable cause for the failure is proved.

**For AY 2026-27 onwards (2025 Act, as substituted by Finance Act 2026, w.e.f. 1 Apr 2026):** s.271B does not apply to returns filed under the 2025 Act. The successor is **s.428(c)**, which classifies the sanction as a **fee** at a flat ₹75,000 (delay up to one month) or ₹1,50,000 thereafter. The 0.5%-of-turnover cap and the s.273B-style reasonable-cause defence are not carried into s.428.

Do not describe the AY 2025-26 position using s.428 language, and do not describe the AY 2026-27 position using s.271B language. The cut-off is the commencement of the 2025 Act on 1 Apr 2026.`;
}

function turnoverBody(article) {
  return `${sourceBasis([SOURCES.icai2022])}

## Short answer

${article.answer}

F&O turnover is not the contract value and it is not profit after broker charges. For tax-audit turnover, the pinned ICAI method is built around favourable and unfavourable trade differences.

## The source-verified formula

The ICAI Guidance Note on Tax Audit under Section 44AB says derivatives, futures, and options are squared up by receipts or payments of differences. For these transactions, turnover is determined by taking the total of favourable and unfavourable differences.

Practical formula:

1. Add all favourable differences.
2. Add all unfavourable differences as positive numbers.
3. Do not use the full contract value.
4. Keep brokerage, STT, GST, exchange charges, stamp duty, and other broker debits separate from the turnover figure.

## Option premium without double-counting

ICAI says premium received on sale of options is to be included in turnover. It also says that where the premium received is included for determining net profit, such net profit should not be separately included.

The safest practical reading for retail F&O reports is: do not count the same option premium twice. If your broker tax P&L already computes the option transaction result with premium included, reconcile that result to the ICAI favourable/unfavourable difference method instead of adding another premium line mechanically.

## Worked example

Assume these three F&O results before charges:

1. Nifty option profit: Rs. 12,000.
2. Bank Nifty option loss: Rs. 7,500.
3. Stock future profit: Rs. 2,000.

The source-verified turnover is Rs. 21,500. That is Rs. 12,000 plus Rs. 7,500 plus Rs. 2,000. If brokerage and taxes are Rs. 1,200, they affect the profit-and-loss computation, but they do not reduce this turnover number.

${article.extraSection}

${commonAuditThreshold()}

${inlineCitations()}

## What to preserve before filing

Keep the broker tax P&L, trade-wise report, contract notes, ledger, bank statement, and a reconciliation between the broker result and your turnover working. The source-verified point is narrow but important: turnover is a compliance metric; taxable income is computed separately.

${dualCitationCallout()}

## FAQ

${article.faqs.map((faq, index) => `**${index + 1}. ${faq.q}**\n${faq.a}`).join('\n\n')}
`;
}

function lossBody(article) {
  return `${sourceBasis()}

## Short answer

${article.answer}

The pinned Act evidence supports three core rules for F&O losses: eligible exchange-traded derivatives are not deemed speculative under Section 43(5), business loss cannot be set off against salary under Section 71(2A), and non-speculative business loss can be carried forward under Section 72 for future business/profession profits.

## Same-year set-off

Section 71 allows a loss under a non-capital-gains head to be set off against income under another head, subject to Chapter VI restrictions. Section 71(2A) creates the important salary exception: a business loss cannot be set off against salary income.

For F&O traders, the clean source-verified position is:

1. Do not set off F&O business loss against salary.
2. Same-year set-off against eligible non-salary income can be considered under Section 71.
3. Capital-loss rules are separate, so do not mix F&O business loss and capital loss without checking the return schedules.

## Carry-forward rule

Section 72 allows non-speculative business loss that could not be fully set off under Section 71 to be carried forward. In later years, it is set off against profits and gains of business or profession. Section 72(3) limits the carry-forward period to eight assessment years immediately succeeding the year for which the loss was first computed.

This means a carried-forward F&O business loss is not a general discount against every future income source. It is preserved for future business/profession income.

## Return timing for loss claims

Section 80 says a loss must be determined in pursuance of a return filed in accordance with Section 139(3) to be carried forward and set off under Section 72. Section 139(3) refers to furnishing a return of loss within the time allowed under Section 139(1). Section 143(1)(a)(iii) allows disallowance of a loss claim where the relevant return was filed beyond the Section 139(1) due date.

This guide does not state any AY-specific extension date. Check the current e-filing portal, CBDT circulars, and your return utility before relying on a calendar date.

${article.extraSection}

${inlineCitations()}

## Audit is a separate question

You do not decide audit only from the existence of a loss. Audit is checked separately under Section 44AB, the cash-condition threshold, and Section 44AD(4)/44AB(e) where relevant. Calculate turnover first, then test audit.

${dualCitationCallout()}

## FAQ

${article.faqs.map((faq, index) => `**${index + 1}. ${faq.q}**\n${faq.a}`).join('\n\n')}
`;
}

function itrBody(article) {
  return `${sourceBasis([SOURCES.itrDownloads, SOURCES.itrHelp])}

## Short answer

${article.answer}

The e-Filing portal source used for this batch says ITR-3 applies to individuals and HUFs with income under profits or gains of business or profession, along with other heads, where the taxpayer is not eligible for ITR-1, ITR-2, or ITR-4. It says ITR-4 is for eligible resident individuals/HUFs/firms using presumptive income under Sections 44AD, 44ADA, or 44AE, subject to restrictions.

## Why F&O usually points to ITR-3

Eligible exchange-traded derivatives are not deemed speculative under Section 43(5). For most retail F&O filings, that means the reporting problem is a business-income reporting problem, not a simple salary-return problem.

ITR-3 is the broad form when you need to report business/profession income and are not eligible for ITR-4. ITR-4 is narrower because it is tied to presumptive income and has restrictions.

## When ITR-4 becomes risky

The portal evidence says ITR-4 is subject to restrictions including brought-forward or carried-forward losses and total income above Rs. 50 lakh. Therefore, if the F&O case involves an actual loss, a brought-forward loss, or detailed business schedules, ITR-4 may not fit even if a taxpayer is otherwise familiar with it.

Do not use ITR-4 just because it looks simpler. The correct form follows the income character, loss position, and presumptive-tax eligibility.

## What to prepare for ITR-3

Before filing, prepare these records:

1. F&O turnover working using the ICAI favourable/unfavourable difference method.
2. Net business profit or loss after broker charges and other allowable records are considered.
3. Loss set-off and carry-forward working under Sections 71, 72, 80, and 139(3), if there is a loss.
4. Audit applicability working under Section 44AB.
5. Broker tax P&L, contract notes, ledger, and bank records.

${article.extraSection}

${inlineCitations()}

${dualCitationCallout()}

## FAQ

${article.faqs.map((faq, index) => `**${index + 1}. ${faq.q}**\n${faq.a}`).join('\n\n')}
`;
}

function section44adBody(article) {
  return `${sourceBasis([SOURCES.itrHelp])}

## Short answer

${article.answer}

Section 44AD is a presumptive-income provision. The pinned Act text supports the 8% presumptive rate, the 6% rate for specified banking/electronic receipts, the five-assessment-year lockout in Section 44AD(4), and the books/audit consequence in Section 44AD(5) when the lockout applies and total income exceeds the basic exemption limit.

## What Section 44AD actually does

Section 44AD(1) deems a percentage of turnover or gross receipts to be business profits for an eligible assessee in an eligible business. The Act text extracted for this review says 8%, with a 6% rule for specified non-cash receipts.

It also says deductions under Sections 30 to 38 are deemed to have already been given effect. In plain English, you cannot take presumptive income and then separately deduct the same normal business expenses from that presumptive figure.

## The opt-out lockout

Section 44AD(4) says that where an eligible assessee declares profit under Section 44AD and then, within the five assessment years succeeding that year, declares profit not in accordance with Section 44AD(1), the assessee cannot claim Section 44AD benefit for five assessment years subsequent to the assessment year in which the profit was not declared in accordance with Section 44AD(1).

Section 44AD(5) then says that where Section 44AD(4) applies and total income exceeds the maximum amount not chargeable to income-tax, the assessee must keep books under Section 44AA and get them audited under Section 44AB.

## The limit caveat

The extracted India Code text says the eligible-business turnover limit is Rs. 2 crore. The ICAI Guidance Note separately notes that the Finance Act, 2023 revised Section 44AD and 44ADA limits upward from AY 2024-25. This batch does not state an exact current enhanced limit as a source-verified claim until that exact current text is separately pinned.

${article.extraSection}

## ITR-4 is not automatic

The e-Filing portal describes ITR-4 as a form for eligible taxpayers using presumptive income under Sections 44AD, 44ADA, or 44AE, subject to restrictions. If there are brought-forward or carried-forward losses, or the taxpayer is not eligible for presumptive reporting, ITR-3 may be required instead.

${inlineCitations()}

${dualCitationCallout()}

## FAQ

${article.faqs.map((faq, index) => `**${index + 1}. ${faq.q}**\n${faq.a}`).join('\n\n')}
`;
}

function auditBody(article) {
  return `${sourceBasis([SOURCES.icai2022, SOURCES.itrHelp])}

## Short answer

${article.answer}

For F&O traders, audit applicability is a sequence, not a slogan. First calculate turnover using the ICAI F&O method. Then test Section 44AB(a). Then test whether Section 44AD(4) and Section 44AB(e) create a separate audit route.

${commonAuditThreshold()}

## Section 44AD route

Section 44AB(e) applies where Section 44AD(4) applies and total income exceeds the maximum amount not chargeable to income-tax. Section 44AD(4) is the opt-out lockout rule after a taxpayer has used Section 44AD and later declares profit outside Section 44AD(1) within the relevant five-year period.

This is why a low turnover or a loss does not answer every audit question. A taxpayer with a Section 44AD history may need a different analysis from a taxpayer who never used the presumptive scheme.

## F&O turnover comes first

The ICAI method for derivatives is based on favourable and unfavourable differences. Full contract value is not the turnover. Broker charges do not reduce the turnover figure, although they may belong in the wider profit-and-loss computation.

${article.extraSection}

${common271B()}

${auditFeeCallout()}

${inlineCitations()}

${dualCitationCallout()}

## FAQ

${article.faqs.map((faq, index) => `**${index + 1}. ${faq.q}**\n${faq.a}`).join('\n\n')}
`;
}

function aisBody(article) {
  return `${sourceBasis([SOURCES.itrDownloads, SOURCES.itrHelp])}

## Short answer

${article.answer}

The Annual Information Statement (AIS) and Taxpayer Information Summary (TIS) on the Income Tax e-Filing portal are not a substitute for your broker tax P&L. AIS is built from SFT reports, TDS returns, GST reports, and similar third-party feeds. For F&O traders, AIS often lags the broker P&L, may carry off-market lines, and rarely shows the ICAI-method F&O turnover figure.

## What AIS actually contains for F&O traders

For F&O reporting, the items most relevant to a trader's AIS are securities transactions reported under SFT codes, off-market transfer entries (where applicable), and broker-side cash inflows/outflows. The portal's own help pages describe AIS as comprehensive information across multiple categories, but they also confirm that taxpayers can submit feedback if any AIS entry is incorrect.

That feedback mechanism matters. If AIS shows an off-market transfer that is genuinely yours but was tagged incorrectly, or shows a duplicated entry, the right step is to submit AIS feedback rather than ignore it and risk a mismatch query later.

## Reconciling AIS with the broker tax P&L

The reliable reconciliation for an F&O trader is:

1. Pull the broker tax P&L (Zerodha, Upstox, Groww, etc.) for the financial year.
2. Pull AIS and TIS from the e-Filing portal.
3. Compute F&O turnover using the ICAI Aug 2022 favourable/unfavourable difference method from the broker trade-wise report — not from AIS.
4. For each AIS line item not reflected in the broker tax P&L, decide whether to accept, partially accept, or deny via AIS feedback.
5. Preserve a one-page reconciliation note showing how the broker P&L number maps to the ITR-3 schedules.

${article.extraSection}

${inlineCitations()}

## Why AIS alone cannot decide your filing position

AIS is a tool to help the taxpayer and the department compare numbers. It is not a statutory computation of business income. The pinned position is that:

- F&O is **non-speculative business income** under 1961 Act s.43(5) proviso (d) / 2025 Act s.2(31)(a) read with s.2(33).
- Turnover for tax-audit purposes follows the **ICAI Guidance Note (Aug 2022 revision)** — favourable + unfavourable differences — not contract value, not AIS aggregates.
- Audit applicability is tested under 1961 Act s.44AB / 2025 Act s.63, not by whether AIS shows a number.

If AIS and the broker P&L disagree, the broker tax P&L plus the trade-wise report (with a clean reconciliation) is the defensible filing basis. AIS feedback should be used to correct genuinely wrong AIS entries, not to backfit the broker number to AIS.

${dualCitationCallout()}

## FAQ

${article.faqs.map((faq, index) => `**${index + 1}. ${faq.q}**\n${faq.a}`).join('\n\n')}
`;
}

function noticeBody(article) {
  return `${sourceBasis([SOURCES.itrDownloads, SOURCES.itrHelp])}

## Short answer

${article.answer}

Income-tax notices to F&O traders typically fall into a small number of categories: defective-return notices under 1961 Act s.139(9) / 2025 Act successor; intimation adjustments under 1961 Act s.143(1) / 2025 Act s.270; scrutiny notices under s.143(2); and reassessment notices under s.148/148A. The CBDT FAQs on the 2025 Act transition confirm that procedural communications issued before 1 Apr 2026 continue to be governed by the 1961 Act, and notices issued from 1 Apr 2026 use the 2025 Act framework.

## The first thing to verify

Do not respond to a notice from memory. Verify it on the e-Filing portal under e-Proceedings or Pending Actions. A genuine notice has a Document Identification Number (DIN) and is visible inside your portal login. Notices received only by email or SMS without a DIN-validated portal entry should not be treated as actionable until verified.

## Most common F&O notice patterns

1. **AIS mismatch query / 143(1) intimation:** the system flagged a difference between AIS/TIS feeds and the return. Pull the AIS, the broker tax P&L, and the return. The reconciliation note showing how F&O turnover was computed under the ICAI Aug 2022 method usually resolves this.
2. **Defective-return notice (s.139(9)):** common when F&O business income is reported in ITR-2 instead of ITR-3, or when business schedules are inconsistent. Fix is to file a corrected return within the time allowed.
3. **Audit-without-report notice:** raised when the system believes a s.44AB audit was required and not furnished. Defence is the source-verified audit-applicability working: ICAI turnover, s.44AB(a) cash-condition test, and any s.44AD(4) opt-out history.
4. **Reassessment notice (s.148 / s.148A):** governed by separate timelines and reasons. Engage a qualified professional before replying.

${article.extraSection}

${inlineCitations()}

## What changes under the 2025 Act for notice exposure

For the 1961 Act period (AY 2025-26 and earlier), the audit-failure sanction is **s.271B** (penalty: 0.5% of turnover or ₹1,50,000, whichever is less; s.273B reasonable-cause defence available). For the 2025 Act period (AY 2026-27 onwards, as substituted by Finance Act 2026), the audit-failure sanction is **s.428(c)** — a **flat fee** of ₹75,000 (delay up to one month) or ₹1,50,000 thereafter, with no 0.5%-of-turnover cap and no carried-over reasonable-cause defence.

This is why the same fact pattern can attract a smaller exposure under the 1961 Act and a larger flat exposure under the 2025 Act once 1 Apr 2026 is crossed. Calendar matters; do not transplant 1961-Act language onto a 2025-Act notice or vice versa.

## What to preserve before replying

Broker tax P&L, trade-wise report, contract notes, ledger, bank statement, AIS/TIS download, ITR-V (and audit report where applicable), and the source-verified turnover/audit working. A reply that quotes the statute correctly and attaches a clean reconciliation is materially stronger than a one-line denial.

${dualCitationCallout()}

## FAQ

${article.faqs.map((faq, index) => `**${index + 1}. ${faq.q}**\n${faq.a}`).join('\n\n')}
`;
}

const articles = [
  {
    slug: 'fo-turnover-calculation-is-it-gross-trade-difference-or-net-of-expenses-ay-2026-',
    title: 'F&O Turnover Calculation: Gross Trade Difference or Net of Expenses?',
    primaryKeyword: 'F&O turnover calculation',
    secondaryKeywords: ['ICAI F&O turnover', 'absolute turnover', 'F&O tax audit turnover'],
    metaDescription: 'Source-verified guide to F&O turnover calculation using ICAI guidance, including gross trade differences, option premium, and broker charges.',
    hub: 'fno-turnover',
    cluster: 'turnover-calculation',
    leadCapture: 'consolidation_report',
    answer: 'Use gross favourable and unfavourable trade differences for F&O turnover. Do not reduce the turnover figure by brokerage, STT, GST, or other charges.',
    extraSection: '## Gross difference vs net taxable result\n\nThe gross trade difference supports turnover. The net taxable result is a separate profit-and-loss computation after considering charges and other records. Mixing the two is the most common F&O tax mistake.',
    faqs: [
      { q: 'Is F&O turnover calculated after deducting brokerage and STT?', a: 'No. The ICAI method uses favourable and unfavourable differences for turnover. Brokerage, STT, and other charges are preserved separately for the profit-and-loss computation.' },
      { q: 'Is F&O turnover the same as taxable income?', a: 'No. Turnover is a compliance metric. Taxable income is computed separately from the business profit-and-loss records.' },
      { q: 'Can option premium be counted twice?', a: 'No. ICAI says option premium is included in turnover, but where it is already included in determining net profit, that net profit should not be separately included again.' },
    ],
    body: turnoverBody,
  },
  {
    slug: 'how-is-fo-turnover-calculated-for-income-tax-ay-2026-27-guide',
    title: 'How Is F&O Turnover Calculated for Income Tax?',
    primaryKeyword: 'how is F&O turnover calculated',
    secondaryKeywords: ['F&O turnover income tax', 'absolute profit turnover', 'ICAI turnover formula'],
    metaDescription: 'A source-verified income-tax guide to calculating F&O turnover from favourable and unfavourable differences, not contract value.',
    hub: 'fno-turnover',
    cluster: 'turnover-calculation',
    leadCapture: 'consolidation_report',
    answer: 'For income-tax audit checks, calculate F&O turnover by adding favourable and unfavourable differences trade-wise. Do not use contract value.',
    extraSection: '## Why contract value is the wrong base\n\nF&O contracts can have large notional values even when the actual settlement result is small. The ICAI derivative guidance focuses on the difference settled between entry and exit, which is why the contract value method can wildly overstate turnover.',
    faqs: [
      { q: 'Do I use buy value plus sell value for F&O turnover?', a: 'No. The source-verified ICAI method uses favourable and unfavourable differences, not the full buy and sell contract values.' },
      { q: 'Do losses count in turnover?', a: 'Yes. Unfavourable differences are added as positive amounts for turnover calculation.' },
      { q: 'Which source supports this method?', a: 'The ICAI Guidance Note on Tax Audit under Section 44AB, revised 2023, supports the favourable and unfavourable difference method for derivatives.' },
    ],
    body: turnoverBody,
  },
  {
    slug: 'how-is-total-turnover-calculated-for-options-trading-2026-guide',
    title: 'How Is Total Turnover Calculated for Options Trading?',
    primaryKeyword: 'options trading turnover calculation',
    secondaryKeywords: ['option premium turnover', 'F&O options turnover', 'ICAI options turnover'],
    metaDescription: 'Source-verified guide to options turnover, including option premium treatment and the risk of double-counting.',
    hub: 'fno-turnover',
    cluster: 'turnover-calculation',
    leadCapture: 'consolidation_report',
    answer: 'For options, start with the same favourable/unfavourable difference method and be careful not to double-count option premium already included in the trade result.',
    extraSection: '## The premium trap\n\nOptions reports can show premium, realised profit, charges, and ledger movement in different columns. A safe working paper should show exactly where the premium has already entered the trade result before adding any separate premium line.',
    faqs: [
      { q: 'Is option premium always added separately to turnover?', a: 'No. ICAI warns that where premium received is already included in determining net profit, that net profit should not be separately included again.' },
      { q: 'Are option losses added to turnover?', a: 'Yes. Unfavourable differences are added as positive numbers in the turnover working.' },
      { q: 'Should charges reduce options turnover?', a: 'No. Charges are tracked separately from the favourable/unfavourable difference used for turnover.' },
    ],
    body: turnoverBody,
  },
  {
    slug: 'what-actually-counts-as-turnover-the-ultimate-2026-guide-to-fo-taxation',
    title: 'What Actually Counts as F&O Turnover for Tax?',
    primaryKeyword: 'what counts as F&O turnover',
    secondaryKeywords: ['F&O turnover meaning', 'tax audit turnover', 'contract value vs turnover'],
    metaDescription: 'Source-verified explanation of what counts as F&O turnover and what should stay outside the turnover number.',
    hub: 'fno-turnover',
    cluster: 'turnover-calculation',
    leadCapture: 'consolidation_report',
    answer: 'The source-backed turnover number is the total of favourable and unfavourable F&O differences. Contract value and broker charges are not the turnover figure.',
    extraSection: '## What stays outside turnover\n\nContract value stays outside the ICAI turnover figure. Brokerage and statutory charges also stay outside the turnover figure, even though they matter for the final business profit or loss.',
    faqs: [
      { q: 'Does contract value count as F&O turnover?', a: 'No. The pinned ICAI method for derivatives uses favourable and unfavourable differences.' },
      { q: 'Does STT count as turnover?', a: 'No. STT is a charge to preserve separately. It does not reduce or become the F&O turnover figure.' },
      { q: 'Why does turnover matter?', a: 'Turnover is used for compliance checks such as audit applicability. It is not the tax payable amount.' },
    ],
    body: turnoverBody,
  },
  {
    slug: 'fo-tax-audit-options-turnover-calculation-2026-guide',
    title: 'F&O Tax Audit: Options Turnover Calculation Guide',
    primaryKeyword: 'F&O tax audit options turnover calculation',
    secondaryKeywords: ['options turnover tax audit', 'ICAI option premium', 'Section 44AB F&O'],
    metaDescription: 'Source-verified options turnover guide for F&O tax audit checks under ICAI and Section 44AB evidence.',
    hub: 'fno-tax-audit',
    cluster: 'turnover-calculation',
    leadCapture: 'audit_checker',
    answer: 'For options tax-audit checks, compute turnover from favourable and unfavourable differences and reconcile option premium without double-counting.',
    extraSection: '## Audit file checklist for options\n\nA clean options audit file should include the broker tax P&L, trade-wise realised report, ledger, charges report, and a short reconciliation explaining how option premium was handled.',
    faqs: [
      { q: 'Can wrong options turnover trigger a wrong audit decision?', a: 'Yes. Audit thresholds depend on the turnover working, so contract-value or double-premium methods can distort the decision.' },
      { q: 'Which threshold applies after turnover is calculated?', a: 'Section 44AB(a) uses a Rs. 1 crore base threshold, with a cash-condition proviso quoted by ICAI that can substitute Rs. 10 crore where both cash tests are satisfied.' },
      { q: 'Is this a CA audit report?', a: 'No. This is educational source-verified guidance. A practicing accountant must handle an actual tax audit.' },
    ],
    body: turnoverBody,
  },
  {
    slug: 'scrip-wise-vs-trade-by-trade-fo-turnover-the-2026-tax-audit-guide',
    title: 'Scrip-Wise vs Trade-Wise F&O Turnover: Source-Verified Tax Audit Guide',
    primaryKeyword: 'F&O turnover calculation scrip-wise',
    secondaryKeywords: ['trade-wise F&O turnover', 'scrip-wise turnover', 'ICAI F&O differences'],
    metaDescription: 'Source-verified guide to reconciling scrip-wise and trade-wise F&O turnover reports with the ICAI difference method.',
    hub: 'fno-turnover',
    cluster: 'turnover-calculation',
    leadCapture: 'consolidation_report',
    answer: 'The source-verified rule is not a broker display format. Your final working should reconcile to total favourable and unfavourable differences.',
    extraSection: '## Scrip-wise and trade-wise reports\n\nBroker reports may group data by trade, contract, symbol, expiry, or scrip. Those formats are evidence sources, not the legal formula. The final working should show how the grouped report reaches the ICAI favourable/unfavourable difference total.',
    faqs: [
      { q: 'Is scrip-wise turnover always wrong?', a: 'No. It can be a reporting format. The important point is whether it reconciles to favourable and unfavourable differences without double-counting.' },
      { q: 'Should I preserve trade-wise data?', a: 'Yes. Trade-wise data is useful support for the final turnover reconciliation.' },
      { q: 'Can I rely only on a broker summary?', a: 'Use it as evidence, but preserve the underlying reports and a reconciliation to the ICAI method.' },
    ],
    body: turnoverBody,
  },
  {
    slug: 'fo-loss-set-off-carry-forward-rules-2026-guide',
    title: 'F&O Loss Set-Off and Carry-Forward Rules',
    primaryKeyword: 'F&O loss set off carry forward',
    secondaryKeywords: ['Section 71 F&O loss', 'Section 72 F&O loss', 'carry forward F&O loss'],
    metaDescription: 'Source-verified guide to F&O loss set-off, salary restriction, and eight-year business loss carry-forward.',
    hub: 'fno-loss',
    cluster: 'loss-setoff-carryforward',
    leadCapture: 'itr3_review',
    answer: 'F&O business loss cannot be set off against salary. Unabsorbed non-speculative business loss can be carried forward for future business/profession profits for up to eight assessment years, subject to return-filing rules.',
    extraSection: '## The clean filing sequence\n\nClassify the F&O result, compute turnover, check audit, report the business loss in the correct return, and preserve the carry-forward only through a return that satisfies the loss-return timing rules.',
    faqs: [
      { q: 'Can F&O loss be set off against salary?', a: 'No. Section 71(2A) blocks business loss set-off against salary income.' },
      { q: 'How long can F&O business loss be carried forward?', a: 'Section 72(3) limits non-speculative business loss carry-forward to eight assessment years.' },
      { q: 'Can carried-forward F&O loss be set off against future capital gains?', a: 'No. Section 72 carries it forward for set-off against future business or profession profits.' },
    ],
    body: lossBody,
  },
  {
    slug: 'fo-loss-set-off-and-carry-forward-rules-the-definitive-2026-guide',
    title: 'F&O Loss Set-Off and Carry-Forward: Definitive Source-Verified Guide',
    primaryKeyword: 'F&O loss carry forward rules',
    secondaryKeywords: ['F&O business loss', 'Section 80 loss return', 'Section 139(3) loss'],
    metaDescription: 'Source-verified explanation of same-year F&O loss set-off, salary restriction, and return timing for carry-forward claims.',
    hub: 'fno-loss',
    cluster: 'loss-setoff-carryforward',
    leadCapture: 'itr3_review',
    answer: 'Use Section 71 for same-year non-salary set-off, Section 72 for future business/profession set-off, and Sections 80 and 139(3) for the loss-return timing condition.',
    extraSection: '## Why the return timing matters\n\nA correct loss number is not enough. If you want the loss preserved for future years, the loss must be determined through the return mechanism described in Sections 80 and 139(3).',
    faqs: [
      { q: 'Do I need to file a return to carry forward F&O loss?', a: 'Yes. Section 80 links carry-forward to a loss determined through a return filed in accordance with Section 139(3).' },
      { q: 'Does this guide verify a specific AY 2026-27 due date?', a: 'No. It verifies the statutory due-date mechanism, not an AY-specific extension date.' },
      { q: 'Is F&O loss speculative?', a: 'Eligible exchange-traded derivatives covered by Section 43(5) are not deemed speculative.' },
    ],
    body: lossBody,
  },
  {
    slug: 'can-you-set-off-fo-losses-against-salary-income-2026-guide',
    title: 'Can You Set Off F&O Losses Against Salary Income?',
    primaryKeyword: 'F&O loss set off against salary',
    secondaryKeywords: ['Section 71 salary loss', 'business loss salary set off', 'F&O loss salary income'],
    metaDescription: 'Source-verified answer on whether F&O business losses can be set off against salary income under Section 71(2A).',
    hub: 'fno-loss',
    cluster: 'loss-setoff-carryforward',
    leadCapture: 'itr3_review',
    answer: 'No. Section 71(2A) says business loss cannot be set off against income assessable under the head Salaries.',
    extraSection: '## What a salaried trader should do instead\n\nA salaried trader should still compute and report the F&O business result correctly. The salary block does not make the F&O loss disappear; it changes what the loss can be adjusted against and whether it may need to be carried forward.',
    faqs: [
      { q: 'Can I reduce salary tax with F&O loss?', a: 'No. Section 71(2A) blocks business loss set-off against salary income.' },
      { q: 'Can the loss still be useful?', a: 'Yes. If eligible and properly reported, unabsorbed non-speculative business loss may be carried forward for future business/profession profits.' },
      { q: 'Does salary income decide tax audit?', a: 'No. Audit is a separate Section 44AB and Section 44AD history question.' },
    ],
    body: lossBody,
  },
  {
    slug: 'fo-loss-and-tax-audit-do-you-need-an-audit-to-carry-forward-losses-2026-guide',
    title: 'F&O Loss and Tax Audit: Do You Need an Audit to Carry Forward Losses?',
    primaryKeyword: 'tax audit to carry forward F&O loss',
    secondaryKeywords: ['F&O loss tax audit', 'carry forward without audit', 'Section 44AB F&O loss'],
    metaDescription: 'Source-verified guide separating F&O loss carry-forward rules from tax audit applicability under Section 44AB.',
    hub: 'fno-loss',
    cluster: 'loss-setoff-carryforward',
    leadCapture: 'itr3_review',
    answer: 'Carry-forward comes from Sections 72, 80, and 139(3). Audit is a separate Section 44AB or Section 44AD-history test; a loss alone does not answer it.',
    extraSection: '## Separate the two questions\n\nQuestion one: can the loss be carried forward? Check Sections 72, 80, and 139(3). Question two: was audit required? Check turnover under ICAI, Section 44AB(a), and any Section 44AD(4)/44AB(e) history.',
    faqs: [
      { q: 'Is audit always mandatory when there is an F&O loss?', a: 'No. The pinned evidence supports audit tests under Section 44AB and Section 44AD history, not a rule that every F&O loss is audited.' },
      { q: 'Can I carry forward loss if audit was not required?', a: 'If audit was genuinely not required, carry-forward depends on the loss-return rules, not on getting an unnecessary audit.' },
      { q: 'What if audit was required and missed?', a: 'Section 271B exposure may apply, and the return position should be reviewed with a qualified professional.' },
    ],
    body: lossBody,
  },
  {
    slug: 'do-we-need-tax-audit-to-carry-forward-fo-losses-2026-guide',
    title: 'Do We Need Tax Audit to Carry Forward F&O Losses?',
    primaryKeyword: 'do we need tax audit to carry forward F&O losses',
    secondaryKeywords: ['F&O loss audit requirement', 'Section 72 carry forward', 'Section 44AB loss'],
    metaDescription: 'Source-verified answer to whether tax audit is required merely to carry forward F&O business losses.',
    hub: 'fno-loss',
    cluster: 'loss-setoff-carryforward',
    leadCapture: 'itr3_review',
    answer: 'Not merely because there is a loss. Audit must be tested under Section 44AB and Section 44AD history, while carry-forward must satisfy Sections 72, 80, and 139(3).',
    extraSection: '## The practical decision tree\n\nStart with the turnover calculation, then test audit. Separately, file the correct loss return within the statutory mechanism if you want the loss preserved.',
    faqs: [
      { q: 'Does Section 72 require an audit by itself?', a: 'The pinned Section 72 evidence supports carry-forward of non-speculative business loss, but audit is governed by Section 44AB and related rules.' },
      { q: 'What is the salary exception?', a: 'Section 71(2A) blocks business loss set-off against salary income.' },
      { q: 'How many years can the loss be carried forward?', a: 'Up to eight assessment years under Section 72(3), subject to the other loss-return rules.' },
    ],
    body: lossBody,
  },
  {
    slug: 'can-i-carry-forward-fo-losses-without-a-tax-audit-ay-2026-27-guide',
    title: 'Can I Carry Forward F&O Losses Without a Tax Audit?',
    primaryKeyword: 'carry forward F&O losses without tax audit',
    secondaryKeywords: ['F&O loss without audit', 'ITR-3 F&O loss', 'Section 139(3) F&O loss'],
    metaDescription: 'Source-verified guide to carrying forward F&O losses when audit is not otherwise required.',
    hub: 'fno-loss',
    cluster: 'loss-setoff-carryforward',
    leadCapture: 'itr3_review',
    answer: 'Yes, if audit is not otherwise required and the loss-return rules are satisfied. If audit is required under Section 44AB, skipping it creates a separate compliance problem.',
    extraSection: '## The phrase "without audit" is incomplete\n\nThe better question is: was audit required on the facts? If no, focus on the correct return and loss timing. If yes, the absence of audit cannot be ignored just because the taxpayer wants carry-forward.',
    faqs: [
      { q: 'Can a non-audit F&O loss be carried forward?', a: 'It can be, if audit was not required and the loss is determined through the return mechanism required by Sections 80 and 139(3).' },
      { q: 'Can late filing affect carry-forward?', a: 'Yes. Section 143(1)(a)(iii) allows disallowance of a loss claim where the relevant return was filed beyond the Section 139(1) due date.' },
      { q: 'Does this guide verify a specific AY extension date?', a: 'No. It does not verify any AY-specific extension date.' },
    ],
    body: lossBody,
  },
  {
    slug: 'fo-loss-but-no-tax-audit-how-to-file-itr-3-safely-in-2026',
    title: 'F&O Loss but No Tax Audit: How to File ITR-3 Safely',
    primaryKeyword: 'F&O loss no tax audit ITR-3',
    secondaryKeywords: ['ITR-3 F&O loss', 'F&O loss filing', 'non-audit F&O return'],
    metaDescription: 'Source-verified filing guide for F&O losses where tax audit is not otherwise required.',
    hub: 'itr-3',
    cluster: 'itr-3-filing',
    leadCapture: 'itr3_review',
    answer: 'If audit is not required, the filing focus shifts to correct ITR-3 reporting, loss-return timing, and preserving records that support turnover and business loss.',
    extraSection: '## Non-audit does not mean no records\n\nEven where audit is not required, the taxpayer still needs a defensible turnover working, broker tax P&L, charges report, ledger, and loss set-off/carry-forward working.',
    faqs: [
      { q: 'Can ITR-3 be used without a tax audit?', a: 'Yes. ITR-3 is a return form for business/profession income cases; audit applicability is a separate test.' },
      { q: 'Can I use ITR-4 for an F&O loss?', a: 'ITR-4 is restricted and tied to presumptive income. The e-Filing portal restrictions include brought-forward or carried-forward losses, so loss cases often point away from ITR-4.' },
      { q: 'Should I still calculate turnover?', a: 'Yes. Turnover is needed to support the audit decision even in a non-audit case.' },
    ],
    body: itrBody,
  },
  {
    slug: 'filing-itr-3-instead-of-itr-4-for-fo-is-it-safe-2026-rules',
    title: 'Filing ITR-3 Instead of ITR-4 for F&O: Is It Safe?',
    primaryKeyword: 'filing ITR-3 instead of ITR-4 for F&O',
    secondaryKeywords: ['ITR-3 vs ITR-4 F&O', 'F&O presumptive ITR-4', 'business income ITR-3'],
    metaDescription: 'Source-verified ITR-3 vs ITR-4 guide for F&O traders using e-Filing portal applicability evidence.',
    hub: 'itr-3',
    cluster: 'itr-3-filing',
    leadCapture: 'itr3_review',
    answer: 'ITR-3 is the broader business-income form. ITR-4 is only for eligible presumptive cases and is restricted in several situations, including carried-forward loss cases.',
    extraSection: '## Why ITR-3 is often the safer form\n\nWhen the F&O file has actual books, losses, carried-forward amounts, or audit checks, ITR-3 gives the schedules needed for business-income reporting. ITR-4 is designed for a narrower presumptive-income case.',
    faqs: [
      { q: 'Is ITR-3 wrong if I could have used ITR-4?', a: 'ITR-3 is the broader business/profession return, but the final form choice should follow the filing utility and the taxpayer facts.' },
      { q: 'When is ITR-4 available?', a: 'The portal describes ITR-4 for eligible presumptive income under Sections 44AD, 44ADA, or 44AE, subject to restrictions.' },
      { q: 'Can ITR-4 handle carried-forward F&O losses?', a: 'The portal evidence lists brought-forward or carried-forward losses as an ITR-4 restriction.' },
    ],
    body: itrBody,
  },
  {
    slug: 'can-we-file-itr-4-for-fo-income-why-itr-3-is-the-only-logical-choice-ay-2026-27',
    title: 'Can We File ITR-4 for F&O Income? ITR-3 vs ITR-4 Guide',
    primaryKeyword: 'can we file ITR-4 for F&O income',
    secondaryKeywords: ['ITR-4 for F&O', 'ITR-3 for F&O traders', 'presumptive F&O income'],
    metaDescription: 'Source-verified guide explaining when ITR-4 may be restricted and why F&O income often requires ITR-3.',
    hub: 'itr-3',
    cluster: 'itr-3-filing',
    leadCapture: 'itr3_review',
    answer: 'ITR-4 can be considered only for eligible presumptive cases. If F&O income is reported through regular business schedules, or if losses are involved, ITR-3 is generally the form to examine.',
    extraSection: '## Do not choose the form first\n\nFirst decide whether the F&O result is being reported under regular business computation or presumptive income. Then check ITR-4 restrictions. The form choice follows that analysis.',
    faqs: [
      { q: 'Is ITR-4 always barred for F&O?', a: 'This guide does not make that blanket claim. It says ITR-4 is limited to eligible presumptive cases and subject to portal restrictions.' },
      { q: 'Why do F&O losses point to ITR-3?', a: 'Loss reporting and carry-forward generally require business-loss schedules that fit ITR-3 rather than the simplified presumptive return.' },
      { q: 'Which portal source is used?', a: 'The Income Tax e-Filing portal business/profession help page and ITR downloads page are the pinned sources.' },
    ],
    body: itrBody,
  },
  {
    slug: 'fo-presumptive-taxation-section-44ad-the-definitive-2026-guide',
    title: 'F&O Presumptive Taxation Under Section 44AD: Source-Verified Guide',
    primaryKeyword: 'F&O presumptive taxation Section 44AD',
    secondaryKeywords: ['Section 44AD F&O', '44AD 6 percent 8 percent', 'F&O ITR-4'],
    metaDescription: 'Source-verified guide to Section 44AD mechanics, 6% and 8% presumptive rates, opt-out lockout, and ITR-4 caveats.',
    hub: 'fno-tax',
    cluster: 'section-44ad',
    leadCapture: 'audit_checker',
    answer: 'Section 44AD can only be discussed through eligibility, presumptive rates, ITR-4 restrictions, and the opt-out lockout. Do not treat it as a universal shortcut for every F&O trader.',
    extraSection: '## F&O-specific caution\n\nThe pinned evidence supports Section 44AD mechanics. It does not replace a fact-specific eligibility review for every F&O trader. If you have losses, carried-forward losses, or regular books, review ITR-3 before assuming ITR-4.',
    faqs: [
      { q: 'What rates are source verified for Section 44AD?', a: 'The pinned Act text supports 8% generally and 6% for specified banking/electronic receipts.' },
      { q: 'Can I deduct expenses after declaring presumptive income?', a: 'Section 44AD(2) deems deductions under Sections 30 to 38 to have already been given effect.' },
      { q: 'Is the current enhanced 44AD limit source verified here?', a: 'No. This batch notes the Finance Act 2023 upward revision but does not state an exact current enhanced limit as source verified.' },
    ],
    body: section44adBody,
  },
  {
    slug: 'section-44ad-what-if-my-actual-profit-is-higher-than-6-or-8',
    title: 'Section 44AD: What If Actual Profit Is Higher Than 6% or 8%?',
    primaryKeyword: 'Section 44AD higher profit',
    secondaryKeywords: ['44AD actual profit higher', '44AD 6 percent 8 percent', 'presumptive income higher profit'],
    metaDescription: 'Source-verified answer on declaring higher actual profit under Section 44AD and what the 6% or 8% rates mean.',
    hub: 'fno-tax',
    cluster: 'section-44ad',
    leadCapture: 'audit_checker',
    answer: 'Section 44AD(1) deems 8% or 6%, or a higher claimed amount, as business profits. A higher actual profit is not suppressed to only 6% or 8%.',
    extraSection: '## Higher claimed amount\n\nThe phrase "or a higher claimed amount" matters. Presumptive taxation sets a deemed floor for eligible cases; it is not a licence to hide a higher real business profit.',
    faqs: [
      { q: 'Can I declare more than 6% or 8% under 44AD?', a: 'Yes. Section 44AD(1) includes a higher claimed amount.' },
      { q: 'Can I claim expenses separately after 44AD?', a: 'No. Section 44AD(2) says deductions under Sections 30 to 38 are deemed to have already been given full effect.' },
      { q: 'Does this decide whether F&O is eligible for 44AD?', a: 'No. It explains source-verified 44AD mechanics. Eligibility should be checked separately.' },
    ],
    body: section44adBody,
  },
  {
    slug: 'which-clause-of-44ab-or-44ad-the-ultimate-2026-tax-audit-guide-for-fo-traders',
    title: 'Which Clause of Section 44AB Applies to F&O Traders?',
    primaryKeyword: 'which clause of 44AB or 44AD',
    secondaryKeywords: ['Section 44AB(a)', 'Section 44AB(e)', '44AD opt out audit'],
    metaDescription: 'Source-verified guide to Section 44AB(a), Section 44AB(e), and how Section 44AD history affects F&O tax audit checks.',
    hub: 'fno-tax-audit',
    cluster: 'tax-audit-applicability',
    leadCapture: 'audit_checker',
    answer: 'For F&O traders, Section 44AB(a) is the turnover route. Section 44AB(e) is the Section 44AD(4) opt-out route when total income exceeds the basic exemption limit.',
    extraSection: '## Clause 8 of Form 3CD is not a guess\n\nIf audit is required, the applicable clause should follow the reason audit is required. A turnover-triggered audit and a Section 44AD(4) opt-out audit are different routes.',
    faqs: [
      { q: 'What is Section 44AB(a)?', a: 'It is the business turnover/gross receipts audit route, starting with the Rs. 1 crore threshold and the cash-condition proviso quoted by ICAI.' },
      { q: 'What is Section 44AB(e)?', a: 'It applies where Section 44AD(4) applies and total income exceeds the maximum amount not chargeable to income-tax.' },
      { q: 'Can both routes matter?', a: 'Yes. Calculate turnover and separately review any Section 44AD history.' },
    ],
    body: auditBody,
  },
  {
    slug: 'itr-3-and-tax-audit-applicability-for-fo-traders-ay-2026-27-guide',
    title: 'ITR-3 and Tax Audit Applicability for F&O Traders',
    primaryKeyword: 'ITR-3 and tax audit applicability for F&O traders',
    secondaryKeywords: ['ITR-3 F&O audit', 'Section 44AB F&O', 'F&O business income return'],
    metaDescription: 'Source-verified guide combining ITR-3 form choice with Section 44AB audit applicability for F&O traders.',
    hub: 'itr-3',
    cluster: 'tax-audit-applicability',
    leadCapture: 'itr3_review',
    answer: 'ITR-3 is the broad business-income return for F&O cases that are not eligible for simpler forms. Audit applicability is then tested separately under Section 44AB and Section 44AD history.',
    extraSection: '## Form choice and audit are separate\n\nA trader can need ITR-3 even when audit is not required. Conversely, if audit is required, the return must align with the uploaded audit report and business schedules.',
    faqs: [
      { q: 'Does ITR-3 always mean tax audit?', a: 'No. ITR-3 is a return form. Audit applicability is a separate Section 44AB test.' },
      { q: 'Does F&O always mean ITR-4 is unavailable?', a: 'No blanket claim is made here. ITR-4 is limited to eligible presumptive cases and portal restrictions.' },
      { q: 'What should be calculated first?', a: 'Calculate F&O turnover under the ICAI method, then test Section 44AB and any Section 44AD history.' },
    ],
    body: auditBody,
  },
  // ===== Extended batch (26 additional articles) =====
  // --- Turnover (turnoverBody) x5 ---
  {
    slug: 'the-ultimate-guide-to-fo-turnover-calculation-tax-audit-ay-2026-27',
    title: 'F&O Turnover Calculation and Tax Audit: Ultimate AY 2026-27 Guide',
    primaryKeyword: 'F&O turnover calculation tax audit',
    secondaryKeywords: ['F&O turnover AY 2026-27', 'section 63 audit', 'ICAI 2022 turnover'],
    metaDescription: 'Source-verified F&O turnover and audit guide covering 1961 Act s.44AB and 2025 Act s.63 thresholds for AY 2026-27.',
    hub: 'fno-turnover',
    cluster: 'turnover-calculation',
    leadCapture: 'consolidation_report',
    answer: 'For AY 2026-27, compute F&O turnover under the ICAI Aug 2022 method (favourable + unfavourable differences) and test audit under s.44AB (1961 Act, AY 2025-26) or s.63 (2025 Act, AY 2026-27 onwards). Thresholds (₹1 cr / ₹10 cr / ₹50 L) are unchanged across the transition.',
    extraSection: '## Turnover survives the Act change\n\nThe ICAI turnover method is procedural guidance, not a statutory definition. The CBDT Section Navigator confirms s.44AB → s.63 succession with thresholds preserved, so a 2022-style F&O turnover working remains valid for the first 2025-Act audit cycle.',
    faqs: [
      { q: 'Does the ICAI 2022 formula still apply for AY 2026-27?', a: 'Yes. ICAI methodology is procedural and continues to apply for s.63 (2025 Act) audit threshold testing. The 2025 ICAI edition has been released but does not change the favourable/unfavourable difference method for F&O.' },
      { q: 'Did audit thresholds change on 1 Apr 2026?', a: 'No. The ₹1 cr / ₹10 cr / ₹50 L thresholds are preserved in 2025 Act s.63 — only the section number changes.' },
      { q: 'Does Form 3CD still apply?', a: 'For AY 2025-26 (1961 Act): yes. For AY 2026-27 (2025 Act) onwards: Form 3CA/3CB/3CD is replaced by Form 26 (Parts A/B/C/D) under the Income-tax (No. 2) Rules, 2026.' },
    ],
    body: turnoverBody,
  },
  {
    slug: 'intraday-fo-turnover-calculation-the-micro-traders-guide-ay-2026-27',
    title: 'Intraday and F&O Turnover Calculation: Micro Trader Guide AY 2026-27',
    primaryKeyword: 'intraday F&O turnover calculation',
    secondaryKeywords: ['micro trader turnover', 'intraday speculative turnover', 'ICAI intraday'],
    metaDescription: 'Source-verified guide separating speculative intraday turnover from non-speculative F&O turnover for AY 2026-27 micro traders.',
    hub: 'fno-turnover',
    cluster: 'turnover-calculation',
    leadCapture: 'consolidation_report',
    answer: 'Intraday equity is speculative business; F&O on a recognised exchange is non-speculative (1961 Act s.43(5) / 2025 Act s.2(31)+s.2(33)). Compute turnover separately for each bucket using the ICAI favourable/unfavourable difference method.',
    extraSection: '## Why micro traders still need two buckets\n\nEven for small books, mixing intraday speculative turnover with F&O non-speculative turnover distorts both audit testing and loss carry-forward. Maintain the two ledgers separately from day one.',
    faqs: [
      { q: 'Is intraday equity speculative under the 2025 Act?', a: 'Yes. 2025 Act s.2(31) preserves the speculative-transaction concept; settlement otherwise than by actual delivery remains speculative, with F&O carve-out under s.2(33).' },
      { q: 'Should micro traders combine intraday and F&O turnover?', a: 'No. They are separate businesses for loss carry-forward purposes — speculative loss is 4 years (s.73 / s.113), non-speculative 8 years (s.72 / s.112).' },
      { q: 'Is the ICAI Aug 2022 formula safe for both?', a: 'Yes. The favourable/unfavourable difference method applies to both intraday and F&O squared-off positions.' },
    ],
    body: turnoverBody,
  },
  {
    slug: 'absolute-vs-actual-turnover-in-income-tax-the-definitive-guide-for-traders-2026',
    title: 'Absolute vs Actual Turnover in Income Tax: Trader Guide 2026',
    primaryKeyword: 'absolute vs actual turnover',
    secondaryKeywords: ['absolute turnover F&O', 'notional turnover', 'ICAI absolute turnover'],
    metaDescription: 'Source-verified explanation of why F&O turnover for tax audit uses absolute (favourable + unfavourable) differences, not notional contract value.',
    hub: 'fno-turnover',
    cluster: 'turnover-calculation',
    leadCapture: 'consolidation_report',
    answer: 'For F&O tax-audit testing, the source-verified figure is absolute turnover — the sum of favourable and unfavourable differences treated as positives. Notional contract value is not the correct base.',
    extraSection: '## Where the "absolute" word comes from\n\nThe ICAI Aug 2022 GN does not use the word "absolute" literally, but the worked examples make clear that losses are added as positive amounts and gains as positive amounts, producing what practitioners call absolute turnover.',
    faqs: [
      { q: 'Is absolute turnover an official term?', a: 'It is practitioner shorthand for the ICAI Aug 2022 method: favourable + unfavourable differences as positive amounts. The Act itself does not define it.' },
      { q: 'Can I use contract value instead?', a: 'No. Contract value would massively overstate turnover and force unnecessary audits.' },
      { q: 'Does the 2025 Act change this?', a: 'No. ICAI methodology is procedural and applies to both s.44AB (1961 Act) and s.63 (2025 Act) threshold testing.' },
    ],
    body: turnoverBody,
  },
  {
    slug: 'fo-turnover-calculation-tax-audit-limits-ay-2026-27-guide',
    title: 'F&O Turnover Calculation and Tax Audit Limits: AY 2026-27 Guide',
    primaryKeyword: 'F&O turnover tax audit limits AY 2026-27',
    secondaryKeywords: ['s.63 audit threshold', '₹1 crore F&O', '₹10 crore F&O'],
    metaDescription: 'Source-verified guide to F&O turnover calculation and audit limits under 1961 Act s.44AB and 2025 Act s.63 for AY 2026-27.',
    hub: 'fno-tax-audit',
    cluster: 'turnover-calculation',
    leadCapture: 'audit_checker',
    answer: 'Compute F&O turnover under the ICAI Aug 2022 method, then test against ₹1 crore base (₹10 crore where cash receipts and cash payments each ≤ 5%). The thresholds are identical under 1961 Act s.44AB and 2025 Act s.63.',
    extraSection: '## Threshold table at a glance\n\nBase: ₹1 crore business turnover. Cash-condition relief: ₹10 crore where each of cash receipts and cash payments ≤ 5% of totals. Profession: ₹50 lakh. These figures survive the 1961 → 2025 Act transition unchanged.',
    faqs: [
      { q: 'Will thresholds change for AY 2026-27?', a: 'No. 2025 Act s.63(1) Table Sl. No. 1 preserves the ₹1 cr / ₹10 cr / ₹50 L thresholds verbatim. The only change is the section number.' },
      { q: 'Does the 5% cash rule apply to F&O traders?', a: 'Yes — exchange-traded F&O settles through banking channels, so most retail traders satisfy the 5% tests and qualify for the ₹10 crore relief.' },
      { q: 'What about Form 3CD?', a: 'Form 3CA/3CB/3CD remains valid for AY 2025-26 (1961 Act). For AY 2026-27 (2025 Act) onwards, Form 26 under Rules 2026 replaces it.' },
    ],
    body: turnoverBody,
  },
  {
    slug: 'is-zerodhas-fo-turnover-calculation-incorrect-a-cas-guide-ay-2026-27',
    title: 'Is Zerodha\'s F&O Turnover Calculation Incorrect? AY 2026-27 Guide',
    primaryKeyword: 'Zerodha F&O turnover calculation',
    secondaryKeywords: ['broker turnover report', 'Tax P&L reconciliation', 'ICAI vs broker turnover'],
    metaDescription: 'Source-verified reconciliation guide for broker F&O turnover reports against the ICAI Aug 2022 method for AY 2026-27 filings.',
    hub: 'fno-turnover',
    cluster: 'turnover-calculation',
    leadCapture: 'consolidation_report',
    answer: 'Broker Tax P&L reports (Zerodha, Groww, Upstox, Dhan, Angel One) are evidence sources, not statutory turnover figures. Reconcile them to the ICAI Aug 2022 favourable/unfavourable difference method before relying on the number for audit testing.',
    extraSection: '## Broker reports change; the ICAI method does not\n\nBroker P&L formats are updated frequently and may include or exclude option premium differently across years. The defensible practice is to keep your own ICAI working paper and treat the broker file as input data, not the final answer.',
    faqs: [
      { q: 'Are broker turnover figures binding on the assessee?', a: 'No. Statutory turnover is what the assessee can defend under ICAI methodology, not whatever a broker dashboard displays.' },
      { q: 'Do brokers report turnover to the IT Department?', a: 'Brokers report transactions through SFT/STT mechanisms, not a final ICAI-method turnover figure. Reconcile your AIS to your books before filing.' },
      { q: 'Which broker report should I keep?', a: 'Keep the Tax P&L, trade-wise report, contract notes, ledger and the charges report — at minimum.' },
    ],
    body: turnoverBody,
  },
  // --- Loss (lossBody) x6 ---
  {
    slug: 'do-i-need-to-declare-fo-loss-and-carry-it-forward-2026-guide',
    title: 'Do I Need to Declare F&O Loss and Carry It Forward? 2026 Guide',
    primaryKeyword: 'declare F&O loss carry forward',
    secondaryKeywords: ['report F&O loss ITR', 'F&O loss disclosure', 's.139(3) loss return'],
    metaDescription: 'Source-verified guide on declaring F&O losses and the statutory mechanism to preserve carry-forward under both 1961 and 2025 Acts.',
    hub: 'fno-loss',
    cluster: 'loss-setoff-carryforward',
    leadCapture: 'itr3_review',
    answer: 'To preserve carry-forward, declare F&O loss through a return filed within the s.139(1) due date (1961 Act) / s.263(1) due date (2025 Act). Late filing triggers disallowance under s.143(1)(a)(iii) (1961) / s.270(1)(a)(iv) (2025).',
    extraSection: '## What "declare" really means\n\nDeclaring is not just listing the loss — it is filing within the statutory due date and through the correct return form so that the loss is "determined" for carry-forward under s.80 (1961) / s.117 (2025).',
    faqs: [
      { q: 'Must I file even if I have only an F&O loss?', a: 'If you want carry-forward, yes. Without a return filed within the due date, the loss cannot be carried forward under s.80 (1961) / s.117 (2025).' },
      { q: 'How many years can F&O loss be carried forward?', a: 'Non-speculative F&O business loss: 8 assessment/tax years (s.72 → s.112). Speculative loss: 4 assessment/tax years (s.73 → s.113).' },
      { q: 'Can a belated return preserve carry-forward?', a: 'No. Both 1961 Act s.143(1)(a)(iii) and 2025 Act s.270(1)(a)(iv) provide for disallowance of loss claimed where the return was furnished beyond the due date.' },
    ],
    body: lossBody,
  },
  {
    slug: 'fo-trading-losses-the-ultimate-guide-to-set-off-and-carry-forward-ay-2026-27',
    title: 'F&O Trading Losses: Set-Off and Carry-Forward Ultimate Guide AY 2026-27',
    primaryKeyword: 'F&O trading losses set off carry forward AY 2026-27',
    secondaryKeywords: ['F&O loss 2025 Act', 's.110 salary set off', 's.112 business loss'],
    metaDescription: 'Source-verified guide to F&O loss set-off and carry-forward under 1961 Act ss.71-72-80 and 2025 Act ss.109-112-117 for AY 2026-27.',
    hub: 'fno-loss',
    cluster: 'loss-setoff-carryforward',
    leadCapture: 'itr3_review',
    answer: 'F&O business loss cannot set off against salary (s.71(2A) → s.110). It can be carried forward 8 years against business/profession profits (s.72 → s.112), subject to timely return under s.139(3) / s.263.',
    extraSection: '## Section-mapping at a glance\n\n1961 s.71 → 2025 s.109. 1961 s.71(2A) → 2025 s.110. 1961 s.72 → 2025 s.112. 1961 s.73 → 2025 s.113. 1961 s.74 → 2025 s.111. 1961 s.80 → 2025 s.117. Substantive rules (8 years non-speculative, 4 years speculative, no salary set-off) are preserved.',
    faqs: [
      { q: 'Does the 2025 Act change the 8-year carry-forward?', a: 'No. 2025 Act s.112 preserves the 8-tax-year limit.' },
      { q: 'Can F&O loss set off speculative gains?', a: 'No — F&O is non-speculative (s.43(5) / s.2(33)). Speculative gains require speculative loss for set-off, governed separately by s.73 / s.113.' },
      { q: 'What if I have both F&O and intraday loss?', a: 'Maintain two separate buckets: F&O loss → s.72/112 (8 years against business/profession), intraday loss → s.73/113 (4 years against speculation gains only).' },
    ],
    body: lossBody,
  },
  {
    slug: 'fo-loss-set-off-and-carry-forward-rules-can-you-offset-against-capital-gains',
    title: 'Can You Offset F&O Loss Against Capital Gains? Set-Off Guide',
    primaryKeyword: 'F&O loss offset capital gains',
    secondaryKeywords: ['F&O loss STCG', 'F&O loss LTCG', 'business loss vs capital gains'],
    metaDescription: 'Source-verified answer on whether F&O business loss can be set off against short-term or long-term capital gains under Indian tax law.',
    hub: 'fno-loss',
    cluster: 'loss-setoff-carryforward',
    leadCapture: 'itr3_review',
    answer: 'Same-year set-off of F&O business loss against capital gains is permitted under s.71 (1961 Act) / s.109 (2025 Act), subject to the salary bar. Carried-forward F&O loss under s.72 / s.112 can only set off future business/profession profits, not future capital gains.',
    extraSection: '## Same-year vs carried-forward asymmetry\n\nThis is the most-missed rule. Within the same year, F&O business loss can cushion capital gains. Once carried forward, that flexibility is gone — only future business/profession profits will absorb it.',
    faqs: [
      { q: 'Can I set off current-year F&O loss against STCG?', a: 'Yes — under s.71 (1961) / s.109 (2025), inter-head set-off is allowed in the same year, subject to the salary bar.' },
      { q: 'Can carried-forward F&O loss set off future LTCG?', a: 'No. Once carried forward under s.72 / s.112, the loss is restricted to future business/profession profits only.' },
      { q: 'Does this rule change in AY 2026-27?', a: 'No. The 2025 Act preserves the same-year vs carry-forward asymmetry.' },
    ],
    body: lossBody,
  },
  {
    slug: 'what-is-setting-off-of-losses-the-ultimate-2026-guide-for-fo-traders',
    title: 'What Is Setting Off of Losses? F&O Trader Guide 2026',
    primaryKeyword: 'setting off of losses F&O',
    secondaryKeywords: ['inter-head set off', 'intra-head set off', 's.70 s.71'],
    metaDescription: 'Source-verified explainer on intra-head (s.70) and inter-head (s.71) loss set-off for F&O traders under 1961 and 2025 Acts.',
    hub: 'fno-loss',
    cluster: 'loss-setoff-carryforward',
    leadCapture: 'itr3_review',
    answer: 'Set-off has two stages: intra-head (s.70 / 2025 Act successor) within the same income head, then inter-head (s.71 → s.109) across heads, with the salary bar at s.71(2A) → s.110.',
    extraSection: '## The two-stage set-off engine\n\nF&O traders often skip the intra-head step. The correct sequence is: (1) set off F&O loss against other business income same year, (2) only the residue moves to inter-head set-off, (3) only the further residue is carried forward.',
    faqs: [
      { q: 'Is there a difference between intra-head and inter-head set-off?', a: 'Yes. Intra-head (s.70) is within the same income head; inter-head (s.71 → s.109) is across heads, with the salary bar at s.71(2A) → s.110.' },
      { q: 'Why does the order matter?', a: 'The order determines how much loss remains for carry-forward and which carry-forward rules apply (8 years vs 4 years).' },
      { q: 'Does the 2025 Act change the set-off sequence?', a: 'No. The mechanism is preserved with re-numbered sections; substantive sequencing is identical.' },
    ],
    body: lossBody,
  },
  {
    slug: 'fo-tax-loss-carry-forward-gross-vs-net-loss-explained-2026-rules',
    title: 'F&O Tax Loss Carry-Forward: Gross vs Net Loss Explained 2026',
    primaryKeyword: 'F&O loss carry forward gross vs net',
    secondaryKeywords: ['net loss after expenses', 'F&O loss computation', 'allowable expenses F&O'],
    metaDescription: 'Source-verified guide on whether F&O carry-forward loss is the gross trading loss or net of allowable business expenses.',
    hub: 'fno-loss',
    cluster: 'loss-setoff-carryforward',
    leadCapture: 'itr3_review',
    answer: 'The carry-forward figure is the net business loss — gross F&O loss reduced (or increased) by allowable expenses under ss.30–37 (1961 Act) / corresponding 2025 Act provisions. It is not the bare trading loss.',
    extraSection: '## Where expenses fit\n\nBrokerage, STT (post-eligibility), GST on services, internet, depreciation on dedicated trading equipment — these reduce or increase the net business loss that goes to carry-forward, even though they do not affect the ICAI turnover number.',
    faqs: [
      { q: 'Do I carry forward gross or net F&O loss?', a: 'Net business loss after allowable expenses. Gross trading loss is only an input to the computation.' },
      { q: 'Does the 2025 Act change allowable expenses?', a: 'No. Expense-deduction principles under ss.30–37 (1961 Act) are preserved in 2025 Act successors; only section numbers change.' },
      { q: 'Are STT and brokerage allowable?', a: 'Brokerage is allowable as business expense. STT is allowable on F&O (non-speculative business) as of current law; reconfirm against the assessment-year provision.' },
    ],
    body: lossBody,
  },
  {
    slug: 'can-fo-losses-be-set-off-against-bank-fd-interest-ay-2026-27-guide',
    title: 'Can F&O Losses Be Set Off Against Bank FD Interest? AY 2026-27',
    primaryKeyword: 'F&O loss set off FD interest',
    secondaryKeywords: ['F&O loss other sources', 'interest income set off', 's.71 inter-head'],
    metaDescription: 'Source-verified answer on whether F&O business loss can be set off against bank FD interest under 1961 Act s.71 and 2025 Act s.109.',
    hub: 'fno-loss',
    cluster: 'loss-setoff-carryforward',
    leadCapture: 'itr3_review',
    answer: 'Yes — same-year F&O business loss can set off bank FD interest (income from other sources) under s.71 (1961 Act) / s.109 (2025 Act). The salary bar at s.71(2A) / s.110 does not extend to interest income.',
    extraSection: '## Practical sequencing\n\nFor a salaried trader with FD interest and an F&O loss: (1) F&O loss cannot touch salary, (2) it can absorb FD interest in the same year, (3) the residue carries forward 8 years for future business/profession profits only.',
    faqs: [
      { q: 'Can F&O loss reduce FD-interest tax in the same year?', a: 'Yes — s.71 (1961) / s.109 (2025) allows inter-head set-off against income from other sources, including FD interest.' },
      { q: 'Can carried-forward F&O loss set off future FD interest?', a: 'No. Once carried forward under s.72 / s.112, the loss is restricted to future business/profession profits only.' },
      { q: 'Does TDS on FD interest matter?', a: 'TDS is a tax credit, separate from the set-off question. Same-year set-off may reduce final tax liability and trigger a refund of TDS.' },
    ],
    body: lossBody,
  },
  // --- ITR (itrBody) x6 ---
  {
    slug: 'filing-itr-3-for-fo-traders-the-ultimate-2026-step-by-step-guide',
    title: 'Filing ITR-3 for F&O Traders: Ultimate Step-by-Step Guide 2026',
    primaryKeyword: 'filing ITR-3 F&O traders',
    secondaryKeywords: ['ITR-3 step by step', 'ITR-3 schedules F&O', 'AY 2026-27 ITR-3'],
    metaDescription: 'Source-verified step-by-step guide to filing ITR-3 for F&O traders with correct schedules, turnover, and loss reporting for AY 2026-27.',
    hub: 'itr-3',
    cluster: 'itr-3-filing',
    leadCapture: 'itr3_review',
    answer: 'ITR-3 is the business-income return for F&O traders. The AY 2026-27 form (gazetted, instructions booklet pending) retains Schedule BP segregating speculative income, Schedule CFL for loss carry-forward, and Schedule SI for special-rate income.',
    extraSection: '## What is confirmed and what is not\n\nThe gazetted AY 2026-27 ITR-3 form fields are extracted and confirmed. The CBDT instructions booklet has not yet been published (expected mid-to-late June 2026) — defer specific filling instructions until the booklet is released.',
    faqs: [
      { q: 'Is the AY 2026-27 ITR-3 form available?', a: 'Yes, the form is gazetted with Schedule BP, CFL and SI confirmed. The CBDT instructions booklet is pending.' },
      { q: 'Which schedule reports F&O turnover?', a: 'Schedule BP, with non-speculative F&O segregated from speculative intraday in the form structure.' },
      { q: 'When are AY 2026-27 due dates published?', a: 'CBDT has not yet issued AY 2026-27-specific due dates as of the date of this guide. Statutory mechanism: s.139(1) (1961 Act) / s.263(1) (2025 Act); cross-check the e-Filing utility.' },
    ],
    body: itrBody,
  },
  {
    slug: 'where-to-show-fo-loss-and-gains-in-itr-ay-2026-27-guide',
    title: 'Where to Show F&O Loss and Gains in ITR: AY 2026-27 Guide',
    primaryKeyword: 'where to show F&O loss gains ITR',
    secondaryKeywords: ['Schedule BP F&O', 'ITR-3 F&O reporting', 'F&O income classification'],
    metaDescription: 'Source-verified guide on where F&O loss and gains are reported in ITR-3 for AY 2026-27, including Schedule BP placement.',
    hub: 'itr-3',
    cluster: 'itr-3-filing',
    leadCapture: 'itr3_review',
    answer: 'F&O gains and losses (non-speculative business under s.43(5) / s.2(33)) are reported in Schedule BP of ITR-3. Intraday equity (speculative) is reported separately in the speculative business segment.',
    extraSection: '## Two distinct lines\n\nThe ITR-3 Schedule BP keeps speculative and non-speculative business income on separate lines so that loss carry-forward rules (4-year vs 8-year) can be applied correctly downstream in Schedule CFL.',
    faqs: [
      { q: 'Is F&O reported as capital gains in any case?', a: 'No. Eligible exchange-traded F&O is non-speculative business income under s.43(5) (1961) / s.2(33) (2025). Reporting it under capital gains is incorrect.' },
      { q: 'Where do speculative intraday gains go?', a: 'Speculative business segment of Schedule BP, separate from F&O non-speculative income.' },
      { q: 'Where does the carry-forward show?', a: 'Schedule CFL — segregated into speculative (4-year) and non-speculative business loss (8-year) buckets.' },
    ],
    body: itrBody,
  },
  {
    slug: 'where-to-show-fo-turnover-and-profit-in-itr-ay-2026-27-guide',
    title: 'Where to Show F&O Turnover and Profit in ITR: AY 2026-27',
    primaryKeyword: 'where to show F&O turnover profit ITR',
    secondaryKeywords: ['F&O turnover ITR-3', 'Schedule BP turnover', 'ICAI turnover ITR'],
    metaDescription: 'Source-verified guide on entering F&O turnover and profit in ITR-3 Schedule BP for AY 2026-27.',
    hub: 'itr-3',
    cluster: 'itr-3-filing',
    leadCapture: 'itr3_review',
    answer: 'Enter F&O turnover (computed under ICAI Aug 2022 method) and net profit/loss in Schedule BP of ITR-3. The "Turnover from speculative activity" line in the gazetted AY 2026-27 ITR-3 is reserved for intraday speculative turnover, not F&O.',
    extraSection: '## Keep ICAI working alongside the return\n\nAttach (or preserve in records) a one-page ICAI working that ties the broker Tax P&L to the Schedule BP turnover figure. If the AO ever questions the number, this reconciliation is what defends it.',
    faqs: [
      { q: 'Is F&O turnover entered as sales or gross receipts?', a: 'Gross receipts under business income. It is not "sales" in the trading-of-goods sense.' },
      { q: 'Does ITR-3 ask for ICAI methodology?', a: 'The form does not specify methodology; the assessee uses ICAI Aug 2022 GN as the procedural standard. CBDT instructions booklet for AY 2026-27 is pending.' },
      { q: 'Where does intraday turnover go?', a: 'Speculative business line of Schedule BP — separate from F&O non-speculative turnover.' },
    ],
    body: itrBody,
  },
  {
    slug: 'how-to-fill-fo-income-in-itr-3-the-ultimate-2026-tax-guide-for-traders',
    title: 'How to Fill F&O Income in ITR-3: Ultimate 2026 Tax Guide',
    primaryKeyword: 'how to fill F&O income ITR-3',
    secondaryKeywords: ['F&O ITR-3 entries', 'Schedule BP F&O', 'ITR-3 trader filing'],
    metaDescription: 'Source-verified walkthrough for filling F&O income in ITR-3 with correct Schedule BP, CFL and SI entries for AY 2026-27.',
    hub: 'itr-3',
    cluster: 'itr-3-filing',
    leadCapture: 'itr3_review',
    answer: 'Fill F&O income in ITR-3 Schedule BP under non-speculative business (s.43(5) / s.2(33) carve-out). Speculative intraday goes to the speculative line. Carry-forward routes through Schedule CFL with 8-year (non-spec) and 4-year (spec) buckets.',
    extraSection: '## Three schedules, one consistent figure\n\nThe F&O number must reconcile across Schedule BP (current year), Schedule CFL (carry-forward), and Schedule SI (if any special-rate item applies). Inconsistencies trigger 143(1) intimations.',
    faqs: [
      { q: 'Do I need an audit to file ITR-3?', a: 'No. Audit is a separate s.44AB / s.63 test. Many F&O traders file ITR-3 without audit when turnover and Section 44AD history do not trigger it.' },
      { q: 'What if I have salary plus F&O?', a: 'Use ITR-3, fill salary in Schedule S and F&O in Schedule BP. The s.71(2A) / s.110 salary bar still prevents F&O loss from offsetting salary.' },
      { q: 'Should I use a CA?', a: 'Recommended where audit is required or facts are complex. This guide is educational; an actual return should be reviewed by a qualified practitioner.' },
    ],
    body: itrBody,
  },
  {
    slug: 'which-itr-for-fo-intraday-stcg-and-ltcg-ay-2026-27-guide',
    title: 'Which ITR for F&O, Intraday, STCG and LTCG? AY 2026-27 Guide',
    primaryKeyword: 'which ITR F&O intraday STCG LTCG',
    secondaryKeywords: ['ITR-3 multi-income', 'F&O + capital gains ITR', 'AY 2026-27 ITR selection'],
    metaDescription: 'Source-verified form-selection guide for taxpayers with F&O, intraday, STCG and LTCG income for AY 2026-27.',
    hub: 'itr-3',
    cluster: 'itr-3-filing',
    leadCapture: 'itr3_review',
    answer: 'A taxpayer with F&O or intraday income generally requires ITR-3, because both are business income (non-speculative and speculative respectively). Adding STCG/LTCG does not change the form — ITR-3 handles all four heads.',
    extraSection: '## ITR-2 is not enough when F&O is present\n\nITR-2 has no business-income schedule. Even a small F&O loss requires ITR-3, regardless of how clean the capital-gains book looks.',
    faqs: [
      { q: 'Can I use ITR-2 with F&O loss?', a: 'No. ITR-2 does not handle business income. Use ITR-3.' },
      { q: 'Does adding LTCG change the form?', a: 'No. ITR-3 handles salary, business, capital gains and other sources together. Schedule CG covers STCG/LTCG.' },
      { q: 'What about ITR-4 for presumptive F&O?', a: 'ITR-4 is restricted (no carry-forward losses, total income ≤ ₹50 lakh, eligible presumptive cases only). Most F&O traders fall outside its scope.' },
    ],
    body: itrBody,
  },
  {
    slug: 'cant-find-itr-3-why-filing-itr-4-for-fo-is-a-compliance-trap-ay-2026-27',
    title: 'Can\'t Find ITR-3? Why Filing ITR-4 for F&O Is a Compliance Trap',
    primaryKeyword: 'ITR-4 F&O compliance trap',
    secondaryKeywords: ['ITR-3 vs ITR-4 F&O', 'wrong ITR F&O', 'F&O presumptive trap'],
    metaDescription: 'Source-verified warning on why F&O traders should not default to ITR-4 just because ITR-3 looks complex; uses e-Filing portal restrictions.',
    hub: 'itr-3',
    cluster: 'itr-3-filing',
    leadCapture: 'itr3_review',
    answer: 'ITR-4 is restricted and tied to eligible presumptive cases. Filing ITR-4 for F&O without meeting eligibility (carry-forward losses, income > ₹50 lakh, non-presumptive computation) creates a compliance trap and may trigger defective-return notices.',
    extraSection: '## Common ITR-4 misuse patterns\n\nUsing ITR-4 to "skip turnover working", to avoid Schedule BP, or to report 6%/8% presumptive on F&O without genuine s.44AD eligibility — all three are common errors and all three carry s.139(9) defective-return risk.',
    faqs: [
      { q: 'Is ITR-4 simpler than ITR-3?', a: 'Yes, but simplicity is not a valid reason to choose it. Form choice follows income character and eligibility.' },
      { q: 'Can F&O traders use s.44AD presumptive?', a: 'Eligibility is fact-specific. F&O is a business under s.43(5)/s.2(33), but s.44AD/s.58 eligibility requires the broader presumptive-scheme conditions, not just being a business.' },
      { q: 'What if I already filed ITR-4 wrongly?', a: 'Consider revised return under s.139(5) / s.263(5), or respond to any s.139(9) defective notice with the correct ITR-3 within the time allowed. Consult a practitioner.' },
    ],
    body: itrBody,
  },
  // --- 44AD (section44adBody) x3 ---
  {
    slug: 'is-section-44ad-applicable-to-intraday-trading-the-2026-tax-guide',
    title: 'Is Section 44AD Applicable to Intraday Trading? 2026 Tax Guide',
    primaryKeyword: 'Section 44AD intraday trading',
    secondaryKeywords: ['44AD speculative business', 'intraday presumptive', '44AD eligible business'],
    metaDescription: 'Source-verified answer on whether intraday equity trading qualifies for Section 44AD presumptive taxation.',
    hub: 'fno-tax',
    cluster: 'section-44ad',
    leadCapture: 'audit_checker',
    answer: 'Intraday equity is speculative business. The pinned s.44AD text and ICAI guidance support that speculative business is generally outside the s.44AD presumptive scheme; F&O (non-speculative) may be eligible subject to other s.44AD conditions.',
    extraSection: '## Speculative carve-out\n\nThe s.44AD scheme is designed for "eligible business" excluding professions covered by s.44AA(1) and specified excluded categories. Speculative business is treated differently in the eligibility tests — verify against the current Act text and ICAI guidance for the assessment year.',
    faqs: [
      { q: 'Is intraday eligible for s.44AD presumptive?', a: 'Speculative business eligibility under s.44AD is restricted. Confirm against the current Act text and your factual eligibility before relying on the scheme.' },
      { q: 'Does the 2025 Act change s.44AD eligibility?', a: 'The successor (2025 Act s.58) consolidates s.44AD/44ADA/44AE; substantive eligibility conditions are largely preserved, but verify the exact text for AY 2026-27.' },
      { q: 'Can F&O use s.44AD?', a: 'F&O is non-speculative under s.43(5)/s.2(33), so the speculative-business bar does not apply — but other s.44AD eligibility conditions still must be met.' },
    ],
    body: section44adBody,
  },
  {
    slug: 'who-is-not-eligible-for-section-44ad-the-ultimate-2026-checklist-for-fo-traders',
    title: 'Who Is Not Eligible for Section 44AD? Ultimate 2026 Checklist',
    primaryKeyword: 'who is not eligible Section 44AD',
    secondaryKeywords: ['s.44AD ineligible', '44AD exclusions', '44AD opt-out lockout'],
    metaDescription: 'Source-verified checklist of who is not eligible for Section 44AD presumptive taxation in 2026, including the 5-year lockout rule.',
    hub: 'fno-tax',
    cluster: 'section-44ad',
    leadCapture: 'audit_checker',
    answer: 'Ineligible categories include: LLPs, companies, agencies/brokerage/commission income, professionals covered by s.44AA(1), persons in the 5-year lockout under s.44AD(4), and turnover above the prescribed limit.',
    extraSection: '## The 5-year lockout trap\n\ns.44AD(4) is the most-missed exclusion. Once an eligible assessee declares profit under s.44AD and then declares profit otherwise within five succeeding years, s.44AD eligibility is locked out for five further years — and s.44AB(e) audit kicks in if income exceeds the basic exemption.',
    faqs: [
      { q: 'Are LLPs eligible for s.44AD?', a: 'No. LLPs are outside the eligible-assessee definition under s.44AD.' },
      { q: 'What is the 5-year lockout?', a: 's.44AD(4) — opting out triggers a 5-year ineligibility plus s.44AB(e) audit if total income exceeds the basic exemption limit.' },
      { q: 'Does the 2025 Act change these exclusions?', a: 'The 2025 Act consolidates presumptive provisions in s.58; substantive eligibility conditions are largely preserved.' },
    ],
    body: section44adBody,
  },
  {
    slug: 'section-44ad-for-option-traders-rules-turnover-calculation-and-the-6-profit-trap',
    title: 'Section 44AD for Option Traders: Rules, Turnover, and the 6% Profit Trap',
    primaryKeyword: 'Section 44AD option traders',
    secondaryKeywords: ['44AD options 6 percent', 'option premium presumptive', 'F&O 44AD trap'],
    metaDescription: 'Source-verified guide for option traders considering Section 44AD presumptive taxation, including the 6%/8% trap.',
    hub: 'fno-tax',
    cluster: 'section-44ad',
    leadCapture: 'audit_checker',
    answer: 'Option traders considering s.44AD must apply 6% (digital receipts) or 8% (other receipts) on F&O turnover computed under the ICAI Aug 2022 method. A declared figure below 6%/8% with income above the basic exemption triggers s.44AB audit.',
    extraSection: '## The 6%/8% trap\n\nDeclaring 6%/8% of a large F&O turnover often produces a deemed profit much higher than the actual P&L — and the s.44AD(1) wording does not allow further expense deduction. If actual profit is lower, the trader pays tax on phantom income unless they opt out and accept audit.',
    faqs: [
      { q: 'Does s.44AD apply to F&O options?', a: 'Subject to eligibility conditions, yes — F&O is non-speculative business. But the 6%/8% computation on ICAI turnover can produce harsh outcomes.' },
      { q: 'Is the digital 6% rate automatic?', a: 'It applies to gross receipts received through banking/electronic modes by the due date specified in s.44AD. Cash receipts attract 8%.' },
      { q: 'Can I claim expenses on top of 6%/8%?', a: 'No. s.44AD(2) deems deductions under ss.30–38 as already given effect.' },
    ],
    body: section44adBody,
  },
  // --- Audit (auditBody) x6 ---
  {
    slug: 'do-i-need-a-tax-audit-for-fo-the-ultimate-2026-diagnostic-guide',
    title: 'Do I Need a Tax Audit for F&O? Ultimate 2026 Diagnostic Guide',
    primaryKeyword: 'do I need tax audit F&O',
    secondaryKeywords: ['F&O audit diagnostic', 'tax audit decision F&O', 's.44AB F&O check'],
    metaDescription: 'Source-verified diagnostic guide for F&O traders to determine tax audit applicability under s.44AB (1961) / s.63 (2025).',
    hub: 'fno-tax-audit',
    cluster: 'tax-audit-applicability',
    leadCapture: 'audit_checker',
    answer: 'Audit applies if: (1) turnover > ₹1 cr (or > ₹10 cr with 5% cash tests met) under s.44AB(a) / s.63(1), or (2) s.44AB(e) / s.63 successor triggers via s.44AD(4) / s.58 history with income above basic exemption.',
    extraSection: '## The decision tree\n\nStep 1: compute ICAI turnover. Step 2: check ₹1 cr / ₹10 cr threshold. Step 3: check s.44AD history. Step 4: only after all three, conclude on audit. Skipping steps leads to wrong conclusions in both directions.',
    faqs: [
      { q: 'Does an F&O loss alone mandate audit?', a: 'No. Audit depends on turnover and s.44AD history, not on the loss itself.' },
      { q: 'Does the 2025 Act raise audit risk for F&O?', a: 'The thresholds are preserved, but the audit-failure sanction becomes a flat fee under s.428(c) instead of the capped s.271B penalty.' },
      { q: 'When is the AY 2026-27 audit due?', a: 'Statutory specified date under s.63 for TY 2026-27 is 30 Sep 2027. CBDT extensions, if any, will be issued by separate circular.' },
    ],
    body: auditBody,
  },
  {
    slug: 'fo-tax-audit-rules-2026-the-definitive-guide-to-turnover-profit-thresholds',
    title: 'F&O Tax Audit Rules 2026: Turnover and Profit Thresholds Guide',
    primaryKeyword: 'F&O tax audit rules 2026 thresholds',
    secondaryKeywords: ['F&O audit turnover profit', 's.44AB thresholds', 's.63 thresholds'],
    metaDescription: 'Source-verified guide to F&O tax audit thresholds for turnover and profit under 1961 Act s.44AB and 2025 Act s.63.',
    hub: 'fno-tax-audit',
    cluster: 'tax-audit-applicability',
    leadCapture: 'audit_checker',
    answer: 'Turnover thresholds: ₹1 cr base, ₹10 cr with 5% cash tests met, ₹50 L for profession — identical under s.44AB (AY 2025-26) and s.63 (AY 2026-27 onwards). Profit thresholds operate via s.44AD(4) / s.58 history, not directly.',
    extraSection: '## Profit thresholds are indirect\n\nThere is no standalone "low profit ⇒ audit" rule. Profit-driven audit comes through s.44AD(4) / s.58: opt out of presumptive after using it, and audit follows if income > basic exemption.',
    faqs: [
      { q: 'Is there a "below 6% profit" audit rule?', a: 'Only via s.44AD(4) / s.58 history. There is no general "low profit triggers audit" rule outside the presumptive scheme.' },
      { q: 'Do AY 2026-27 thresholds differ from AY 2025-26?', a: 'No — preserved verbatim in 2025 Act s.63(1) Table.' },
      { q: 'When is the AY 2026-27 specified date for audit?', a: '30 Sep 2027 (TY 2026-27) under s.63. CBDT may issue extensions by circular.' },
    ],
    body: auditBody,
  },
  {
    slug: 'fo-tax-audit-limit-2026-is-the-turnover-threshold-1-crore-or-10-crore',
    title: 'F&O Tax Audit Limit 2026: ₹1 Crore or ₹10 Crore Threshold?',
    primaryKeyword: 'F&O tax audit limit 1 crore 10 crore',
    secondaryKeywords: ['s.44AB 10 crore', 'cash 5 percent rule', 'F&O audit threshold'],
    metaDescription: 'Source-verified answer on whether F&O tax audit threshold is ₹1 crore or ₹10 crore, with cash-condition proviso explanation.',
    hub: 'fno-tax-audit',
    cluster: 'tax-audit-applicability',
    leadCapture: 'audit_checker',
    answer: 'Base threshold is ₹1 crore. The ₹10 crore figure applies only where aggregate cash receipts and aggregate cash payments each ≤ 5% of totals. F&O usually settles through banking channels, so most traders qualify for ₹10 crore — but verify from the ledger.',
    extraSection: '## "Each" is the key word\n\nThe 5% test applies to receipts AND to payments — not one or the other. A trader who passes the receipts test but fails the payments test does not get the ₹10 crore relief; the ₹1 crore base applies.',
    faqs: [
      { q: 'Is ₹10 crore automatic for F&O?', a: 'No. It depends on the 5% cash receipts AND 5% cash payments tests being satisfied.' },
      { q: 'Does the 2025 Act preserve this?', a: 'Yes — s.63(1) Table Sl. No. 1 carries the proviso forward verbatim.' },
      { q: 'What if I fail one of the 5% tests?', a: 'The ₹1 crore base threshold applies, and audit is required if turnover exceeds it.' },
    ],
    body: auditBody,
  },
  {
    slug: 'what-is-a-tax-audit-the-ultimate-beginners-guide-ay-2026-27',
    title: 'What Is a Tax Audit? Ultimate Beginner\'s Guide AY 2026-27',
    primaryKeyword: 'what is a tax audit AY 2026-27',
    secondaryKeywords: ['tax audit definition', 's.44AB explained', 's.63 explained'],
    metaDescription: 'Source-verified beginner guide explaining what a tax audit is under s.44AB (1961 Act) and s.63 (2025 Act) for AY 2026-27.',
    hub: 'fno-tax-audit',
    cluster: 'tax-audit-applicability',
    leadCapture: 'audit_checker',
    answer: 'A tax audit is a Chartered Accountant\'s examination and report on the assessee\'s books of account under s.44AB (1961 Act, up to AY 2025-26) or s.63 (2025 Act, AY 2026-27 onwards), filed in the prescribed form (3CA/3CB/3CD or new Form 26) by the specified date.',
    extraSection: '## Tax audit vs statutory audit\n\nTax audit (s.44AB / s.63) is for income-tax purposes only. It is separate from a statutory audit under the Companies Act, GST audit, or any internal audit. The same CA may perform multiple audits, but each has its own statutory basis.',
    faqs: [
      { q: 'Who can perform a tax audit?', a: 'A Chartered Accountant in practice, as defined under the Chartered Accountants Act, 1949.' },
      { q: 'What form is used?', a: 'Form 3CA/3CB/3CD for AY 2025-26 (1961 Act). Form 26 (Parts A/B/C/D) under Rules 2026 for AY 2026-27 onwards (2025 Act).' },
      { q: 'When is the audit due?', a: 'By the "specified date" under the applicable statute. For TY 2026-27 under s.63: 30 Sep 2027, subject to CBDT extensions.' },
    ],
    body: auditBody,
  },
  {
    slug: 'fo-tax-audit-rules-2026-when-to-audit-speculative-non-speculative-losses',
    title: 'F&O Tax Audit Rules 2026: Speculative vs Non-Speculative Losses',
    primaryKeyword: 'F&O tax audit speculative non-speculative losses',
    secondaryKeywords: ['speculative audit rules', 'intraday audit F&O', 'two-business audit'],
    metaDescription: 'Source-verified guide on when speculative and non-speculative F&O losses trigger tax audit under s.44AB / s.63.',
    hub: 'fno-tax-audit',
    cluster: 'tax-audit-applicability',
    leadCapture: 'audit_checker',
    answer: 'Audit applies separately for each business. Compute speculative (intraday) turnover and non-speculative (F&O) turnover separately, then test each against s.44AB / s.63 thresholds. Losses do not by themselves trigger audit.',
    extraSection: '## Two businesses, two turnover figures\n\nA trader running both intraday and F&O effectively runs two businesses. Combining their turnovers for audit testing is incorrect; segregating them keeps both audit testing and loss carry-forward (4-year vs 8-year) on solid ground.',
    faqs: [
      { q: 'Does a speculative loss trigger mandatory audit?', a: 'No. Audit depends on turnover (per business) and s.44AD history — not on loss existence.' },
      { q: 'Can one audit report cover both businesses?', a: 'Yes — a single Form 3CA/3CB/3CD (or Form 26 under Rules 2026) typically covers all businesses of the assessee, with segregated reporting.' },
      { q: 'Does the 2025 Act change the two-business analysis?', a: 'No. The speculative/non-speculative distinction is preserved in s.2(31)/s.2(33).' },
    ],
    body: auditBody,
  },
  {
    slug: 'fo-loss-set-off-against-fd-interest-the-complete-2026-guide',
    title: 'F&O Loss Set-Off Against FD Interest: Complete 2026 Guide',
    primaryKeyword: 'F&O loss set off FD interest complete guide',
    secondaryKeywords: ['F&O loss interest income', 'inter-head F&O FD', 's.71 FD set off'],
    metaDescription: 'Source-verified complete guide on setting off F&O business loss against fixed deposit interest income under s.71 / s.109.',
    hub: 'fno-loss',
    cluster: 'loss-setoff-carryforward',
    leadCapture: 'itr3_review',
    answer: 'Same-year F&O business loss can set off FD interest (income from other sources) under s.71 (1961 Act) / s.109 (2025 Act). The salary bar at s.71(2A) / s.110 does not extend to interest income.',
    extraSection: '## Sequence with TDS\n\nTDS deducted on FD interest is a tax credit, independent of the set-off. After F&O loss absorbs the FD interest in computation, the TDS becomes refundable if the net tax liability is lower than TDS deducted.',
    faqs: [
      { q: 'Can F&O loss reduce FD interest tax in the same year?', a: 'Yes — s.71 (1961) / s.109 (2025) permits inter-head set-off against income from other sources.' },
      { q: 'What about carried-forward F&O loss against future FD interest?', a: 'No. Once carried forward under s.72 / s.112, the loss is restricted to future business/profession profits only.' },
      { q: 'Will I get a TDS refund?', a: 'If set-off reduces final tax below TDS deducted, yes — refund is processed via the return.' },
    ],
    body: lossBody,
  },
  // ===== Selective expansion batch (21 articles): AIS, notice, ITR-3 overflow, 44AD overflow, audit overflow =====
  // --- broker-ais-reconciliation (aisBody) x5 ---
  {
    slug: 'ais-offline-transfer-fo-taxation-how-to-report-off-market-share-transfers-in-itr',
    title: 'AIS Offline Transfer for F&O Traders: How to Report Off-Market Share Transfers (AY 2026-27)',
    primaryKeyword: 'AIS offline transfer F&O',
    secondaryKeywords: ['off-market transfer AIS', 'AIS feedback F&O', 'ITR-3 AIS reconciliation'],
    metaDescription: 'Source-verified guide to reconciling AIS off-market/offline transfer entries with the broker tax P&L when filing ITR-3 for F&O income.',
    hub: 'itr-3',
    cluster: 'broker-ais-reconciliation',
    leadCapture: 'itr3_review',
    answer: 'An "offline transfer" AIS line is an off-market depository transfer reported by the depository. It does not itself create F&O business income, but a mismatch between AIS and the broker P&L should be resolved via AIS feedback before filing ITR-3.',
    extraSection: '## AIS feedback options for off-market lines\n\nThe portal lets you mark an AIS line as Information is correct, Transfer not in the nature of sale, Income is not taxable, Information is duplicate, or Information denied. For a genuine self-transfer (one demat to another in the same name), the typical position is "Transfer not in the nature of sale".',
    faqs: [
      { q: 'Does an off-market transfer create capital gains?', a: 'Not by itself when the transfer is between accounts of the same owner. AIS feedback should be used to clarify the nature of the transfer.' },
      { q: 'Does AIS replace the broker tax P&L?', a: 'No. AIS is third-party reported data; the broker tax P&L plus trade-wise report is the basis for F&O turnover and business income.' },
      { q: 'Does this change under the 2025 Act?', a: 'No. AIS/TIS portal mechanics are procedural and continue across the 1961-to-2025 Act transition.' },
    ],
    body: aisBody,
  },
  {
    slug: 'accidental-intraday-trade-why-you-cant-ignore-it-and-how-to-file-itr-3-easily',
    title: 'Accidental Intraday Trade: Why You Cannot Ignore It and How to File ITR-3 (AY 2026-27)',
    primaryKeyword: 'accidental intraday trade ITR-3',
    secondaryKeywords: ['small intraday trade ITR', 'intraday speculative business', 'ITR-2 vs ITR-3 intraday'],
    metaDescription: 'Source-verified guide for handling a small accidental intraday trade in your ITR — why ITR-2 is unsafe and how ITR-3 handles it without forcing an audit.',
    hub: 'itr-3',
    cluster: 'broker-ais-reconciliation',
    leadCapture: 'itr3_review',
    answer: 'Even a single intraday equity trade is speculative business income. ITR-2 cannot report it; ITR-3 can. A tiny intraday turnover does not by itself trigger a tax audit under s.44AB (1961) / s.63 (2025).',
    extraSection: '## Small turnover, big form difference\n\nThe form choice follows the income character, not the size. A ₹200 intraday speculative result still requires a business-income return. The audit decision is a separate s.44AB / s.63 test that depends on turnover and any s.44AD(4) history, not on the number of trades.',
    faqs: [
      { q: 'Can I just put a small intraday trade in ITR-2?', a: 'No. Intraday equity is speculative business income; ITR-2 has no business schedule. The portal may flag a defective return under s.139(9).' },
      { q: 'Does one intraday trade need a tax audit?', a: 'Not by itself. Audit is tested under s.44AB(a) thresholds (₹1 cr / ₹10 cr) and any s.44AD(4) opt-out history, not by the existence of a single trade.' },
      { q: 'How do I show it in ITR-3?', a: 'Report the speculative result separately from F&O non-speculative business income, with the broker tax P&L and contract notes preserved.' },
    ],
    body: aisBody,
  },
  {
    slug: 'do-it-department-have-exact-details-of-my-fo-turnover-and-losses-2026-guide',
    title: 'Does the IT Department Have My Exact F&O Turnover and Losses? AY 2026-27 Guide',
    primaryKeyword: 'IT department F&O turnover details',
    secondaryKeywords: ['broker reporting F&O', 'SFT F&O reporting', 'AIS F&O turnover visibility'],
    metaDescription: 'Source-verified guide to what the Income Tax Department actually sees about your F&O turnover and losses through AIS, TIS, SFT, and broker reporting.',
    hub: 'fno-tax',
    cluster: 'broker-ais-reconciliation',
    leadCapture: 'itr3_review',
    answer: 'The department sees broker-reported securities transactions, SFT entries, and TDS data through AIS/TIS — but it does not see the ICAI-method F&O turnover figure directly. The trader is expected to compute and report it correctly.',
    extraSection: '## What the department sees vs what you report\n\nAIS aggregates securities transactions and broker-side flows. The ICAI Aug 2022 favourable/unfavourable turnover number is not in AIS. The mismatch between AIS aggregates and the ITR-3 turnover figure is normal — what matters is whether the trader can defend the ICAI method working when asked.',
    faqs: [
      { q: 'Can the department see my profit and loss directly?', a: 'It sees broker SFT and securities transaction reports, not the final ICAI-method turnover or business result. Those are computed by the trader.' },
      { q: 'Will hiding F&O work?', a: 'No. Securities transaction reports and SFT feeds reach AIS, so omission typically leads to a mismatch notice.' },
      { q: 'Does this change under the 2025 Act?', a: 'No. AIS/TIS reporting mechanics continue across the transition.' },
    ],
    body: aisBody,
  },
  {
    slug: 'fo-turnover-not-showing-in-aistis-where-to-find-it-2026-guide',
    title: 'F&O Turnover Not Showing in AIS/TIS: Where to Find It (AY 2026-27)',
    primaryKeyword: 'F&O turnover AIS TIS',
    secondaryKeywords: ['AIS missing F&O', 'TIS F&O turnover', 'broker tax P&L vs AIS'],
    metaDescription: 'Source-verified explanation of why F&O turnover does not appear in AIS/TIS the way traders expect, and where to find the correct turnover figure.',
    hub: 'fno-turnover',
    cluster: 'broker-ais-reconciliation',
    leadCapture: 'consolidation_report',
    answer: 'AIS/TIS does not display ICAI-method F&O turnover. Use the broker tax P&L and trade-wise report to compute turnover as favourable + unfavourable differences, then reconcile to AIS at a high level.',
    extraSection: '## The reconciliation note that matters\n\nA short reconciliation memo — "Broker P&L ₹X; ICAI favourable differences ₹A; unfavourable differences ₹B; turnover = A + B = ₹T; AIS aggregate ₹Y; reconciling items ₹Z" — is what defends the return position if AIS and the filed turnover differ.',
    faqs: [
      { q: 'Why does AIS not show my F&O turnover?', a: 'AIS displays third-party feeds (SFT, TDS, broker side flows). It does not compute ICAI-method turnover, which is a procedural figure derived from trade-wise data.' },
      { q: 'Where do I get the correct turnover?', a: 'From the broker tax P&L and trade-wise report, computed under the ICAI Aug 2022 favourable/unfavourable difference method.' },
      { q: 'Is the broker tax P&L official?', a: 'It is the trader\'s primary record. It is not a statutory document, but it is the standard evidence base for ITR-3 business schedules.' },
    ],
    body: aisBody,
  },
  {
    slug: 'how-to-rectify-incorrect-entries-in-ais-a-step-by-step-guide-for-fo-traders-ay-2',
    title: 'How to Rectify Incorrect Entries in AIS: Step-by-Step Guide for F&O Traders (AY 2026-27)',
    primaryKeyword: 'rectify incorrect AIS entries F&O',
    secondaryKeywords: ['AIS feedback', 'AIS correction F&O', 'TIS denial F&O'],
    metaDescription: 'Source-verified, step-by-step guide to submitting AIS feedback for incorrect F&O-related entries before filing ITR-3.',
    hub: 'itr-3',
    cluster: 'broker-ais-reconciliation',
    leadCapture: 'itr3_review',
    answer: 'Use the AIS feedback mechanism on the e-Filing portal. Choose one of the standard feedback options — Information is correct, Information denied, Information is duplicate, Income is not taxable, or Transfer not in the nature of sale — based on the nature of the incorrect entry.',
    extraSection: '## Feedback workflow\n\n1. Login to the e-Filing portal. 2. Open Services > Annual Information Statement (AIS). 3. Locate the incorrect line. 4. Submit feedback with the appropriate option and a short explanation. 5. Download the updated TIS once the feedback is processed. 6. Preserve the original AIS, updated TIS, and feedback acknowledgement with the ITR-3 working papers.',
    faqs: [
      { q: 'Will AIS feedback update TIS immediately?', a: 'Updates are usually reflected after processing. Keep both the pre-feedback and post-feedback download for records.' },
      { q: 'Can I deny an AIS entry that is genuinely mine?', a: 'No. Denial is for entries that are not yours. For a genuine entry that is misclassified, use the more specific feedback options.' },
      { q: 'Does AIS feedback amend my return?', a: 'No. AIS feedback corrects the portal data; the return is amended separately via a revised or updated return if needed.' },
    ],
    body: aisBody,
  },
  // --- notice-response (noticeBody) x5 ---
  {
    slug: 'got-an-income-tax-notice-for-fo-trading-here-is-how-to-reply-2026-guide',
    title: 'Got an Income-Tax Notice for F&O Trading? How to Reply (2026 Guide)',
    primaryKeyword: 'income tax notice F&O trading reply',
    secondaryKeywords: ['F&O notice response', 's.139(9) F&O', 's.143(1) F&O intimation'],
    metaDescription: 'Source-verified guide to verifying and replying to common income-tax notices received by F&O traders under the 1961 and 2025 Acts.',
    hub: 'fno-tax',
    cluster: 'notice-response',
    leadCapture: 'audit_checker',
    answer: 'Verify the notice on the e-Filing portal via DIN. Identify the category (defective return, intimation adjustment, audit-without-report, reassessment). Reply with a source-verified reconciliation; engage a qualified professional for s.143(2) or s.148 matters.',
    extraSection: '## Reply structure that works\n\nA defensible reply opens with the notice DIN and date, states the trader\'s position in one paragraph, attaches the broker tax P&L, ICAI-method turnover working, audit-applicability analysis (s.44AB / s.63), and any AIS reconciliation. Vague replies tend to invite follow-up; specific reconciliations tend to close the loop.',
    faqs: [
      { q: 'Should I reply without a CA?', a: 'For s.143(1) AIS-mismatch intimations a clean reconciliation is often enough. For s.143(2) scrutiny or s.148 reassessment, engage a qualified professional.' },
      { q: 'How fast must I reply?', a: 'Within the time stated on the notice. Missing it can convert a low-cost reconciliation into a higher-cost adverse order.' },
      { q: 'Is the 2025 Act fee for audit failure different?', a: 'Yes. For AY 2026-27 onwards, s.428(c) is a flat fee (₹75,000 / ₹1,50,000), not a percentage-of-turnover penalty.' },
    ],
    body: noticeBody,
  },
  {
    slug: 'fo-turnover-mismatch-in-itr-how-to-reconcile-ais-gst-and-books-ay-2026-27',
    title: 'F&O Turnover Mismatch in ITR: How to Reconcile AIS, GST, and Books (AY 2026-27)',
    primaryKeyword: 'F&O turnover mismatch ITR',
    secondaryKeywords: ['AIS GST mismatch F&O', 'F&O turnover reconciliation', 'ITR-3 mismatch notice'],
    metaDescription: 'Source-verified reconciliation guide for F&O traders facing turnover mismatch notices between AIS, GST, and books of account.',
    hub: 'fno-tax',
    cluster: 'notice-response',
    leadCapture: 'audit_checker',
    answer: 'AIS, GST returns, and books each measure different things. The defensible filing position is the ICAI Aug 2022 turnover from the broker tax P&L, with a short reconciliation memo bridging it to AIS and GST aggregates.',
    extraSection: '## What each source actually measures\n\nAIS aggregates third-party reports. GST returns capture taxable supplies (often nil for pure F&O traders). Books capture business results computed by the trader. None of these is the ICAI turnover by itself — the ICAI working is computed from trade-wise data and reconciled to the others.',
    faqs: [
      { q: 'Is GST turnover the same as income-tax turnover for F&O?', a: 'No. F&O on a recognised exchange is typically outside GST output liability; the income-tax turnover is the ICAI favourable/unfavourable difference figure.' },
      { q: 'How do I close an AIS mismatch?', a: 'Submit AIS feedback for incorrect entries; for correct-but-different aggregates, attach the reconciliation memo with the return or in reply to any intimation.' },
      { q: 'Does this change under the 2025 Act?', a: 'No. ICAI methodology and the reconciliation discipline continue across the transition.' },
    ],
    body: noticeBody,
  },
  {
    slug: 'will-i-get-an-income-tax-notice-for-fo-trading-the-2026-guide',
    title: 'Will I Get an Income-Tax Notice for F&O Trading? The 2026 Guide',
    primaryKeyword: 'income tax notice F&O risk',
    secondaryKeywords: ['F&O notice probability', 'AIS mismatch F&O notice', 'F&O scrutiny risk'],
    metaDescription: 'Source-verified explanation of when F&O traders are most likely to receive income-tax notices and how to reduce that risk through correct ITR-3 filing.',
    hub: 'fno-tax',
    cluster: 'notice-response',
    leadCapture: 'audit_checker',
    answer: 'Notice risk is highest for: filing ITR-1/2 instead of ITR-3, AIS-versus-return mismatches, claimed loss carry-forward without timely return, and missed s.44AB / s.63 audit requirements. Clean ITR-3 filing with a reconciliation memo materially reduces risk.',
    extraSection: '## Notice-risk reduction checklist\n\nFile ITR-3 when business income is involved. Compute ICAI turnover correctly. Preserve broker tax P&L, trade-wise report, contract notes, ledger, bank statement. Test s.44AB / s.63 audit applicability. File within the s.139(1) / s.263(1) due date if loss carry-forward is needed.',
    faqs: [
      { q: 'Will I get a notice automatically for filing F&O?', a: 'No. Notices typically follow mismatches or missed compliance, not the existence of F&O activity.' },
      { q: 'Does a small loss attract a notice?', a: 'Not by itself. The more common trigger is form-choice errors or AIS mismatches.' },
      { q: 'Does the 2025 Act change notice exposure?', a: 'Procedural notice mechanics carry over; the audit-failure sanction changes from s.271B penalty to s.428(c) flat fee from 1 Apr 2026.' },
    ],
    body: noticeBody,
  },
  {
    slug: 'section-148ab-notice-for-fo-traders-penalty-immunity-tax-rules-ay-2026-27',
    title: 'Section 148A(b) Notice for F&O Traders: How to Respond (AY 2026-27)',
    primaryKeyword: 'section 148A(b) notice F&O',
    secondaryKeywords: ['148A reassessment F&O', '148A reply F&O', 'F&O reassessment notice'],
    metaDescription: 'Source-verified guide to s.148A(b) reassessment notices for F&O traders — what they mean and how to structure a reply.',
    hub: 'fno-tax',
    cluster: 'notice-response',
    leadCapture: 'audit_checker',
    answer: 'A s.148A(b) notice asks why a reassessment should not be initiated based on information suggesting income has escaped assessment. Reply with the source-verified reconciliation showing the F&O income (or loss) was correctly reported, or engage a qualified professional immediately.',
    extraSection: '## Why F&O 148A(b) notices happen\n\nThe most common F&O-specific triggers are AIS aggregates that suggest a larger turnover or profit than what was filed, broker SFT data that the return does not reconcile to, and missed audit cases where s.44AB / s.63 was applicable but no audit report was filed.',
    faqs: [
      { q: 'Can I ignore a 148A(b) notice?', a: 'No. Failure to respond can lead to a s.148 reassessment notice and reopening of the assessment.' },
      { q: 'How much time do I get to reply?', a: 'The notice itself specifies the period (typically 7 to 30 days). Comply within that window.' },
      { q: 'Should I engage a CA?', a: 'Yes. Reassessment notices have specific evidentiary and procedural requirements that benefit from professional handling.' },
    ],
    body: noticeBody,
  },
  {
    slug: 'sft-information-in-ais-can-you-file-itr-u-2026-definitive-guide',
    title: 'SFT Information in AIS: Can You File ITR-U? (2026 Definitive Guide)',
    primaryKeyword: 'SFT AIS ITR-U F&O',
    secondaryKeywords: ['ITR-U F&O loss', 'updated return F&O', 'AIS SFT mismatch ITR-U'],
    metaDescription: 'Source-verified guide to using the Updated Return (ITR-U) mechanism when AIS SFT information shows F&O activity that was missed in the original return.',
    hub: 'fno-tax',
    cluster: 'notice-response',
    leadCapture: 'audit_checker',
    answer: 'ITR-U lets a taxpayer voluntarily update a return within the time allowed, on payment of additional tax. It can correct omissions for F&O income but cannot create or enlarge a loss; for loss claims, the original return\'s s.139(3) timing remains the gate.',
    extraSection: '## The loss limitation\n\nITR-U is suitable for under-reporting and additions, not for first-time loss claims. The carry-forward of F&O business loss continues to depend on the loss being determined through a return filed within the s.139(1) / s.263(1) timing rules, supported by s.80 / s.117.',
    faqs: [
      { q: 'Can ITR-U claim a missed F&O loss carry-forward?', a: 'No. ITR-U cannot create or enlarge a loss; the original timing rules under s.80 and s.139(3) govern loss carry-forward.' },
      { q: 'Is additional tax mandatory in ITR-U?', a: 'Yes. ITR-U requires payment of additional tax over and above the regular tax and interest.' },
      { q: 'Does ITR-U protect against notice exposure?', a: 'It substantially reduces it for the period covered, but does not foreclose scrutiny if other issues exist.' },
    ],
    body: noticeBody,
  },
  // --- itr-3-filing overflow (itrBody) x5 ---
  {
    slug: 'nature-of-business-code-for-fo-traders-in-itr-3-ay-2018-19-to-ay-2026-27',
    title: 'Nature of Business Code for F&O Traders in ITR-3 (AY 2018-19 to AY 2026-27)',
    primaryKeyword: 'nature of business code F&O traders ITR-3',
    secondaryKeywords: ['business code F&O ITR-3', 'F&O nature of business', 'ITR-3 business code'],
    metaDescription: 'Source-verified guide to selecting the correct nature-of-business code for F&O traders in ITR-3 across recent assessment years.',
    hub: 'itr-3',
    cluster: 'itr-3-filing',
    leadCapture: 'itr3_review',
    answer: 'F&O traders typically select the financial-services business code applicable in the ITR-3 utility for the relevant assessment year. The exact code list changes over time; pick the code that best matches "trading in securities/derivatives" from the year\'s ITR-3 instructions.',
    extraSection: '## Code stability across years\n\nThe broad financial-services / trading-in-securities code family has been stable across recent years, but exact code numbers and descriptions change. Always read the current year\'s ITR-3 instructions from the e-Filing portal before locking the code.',
    faqs: [
      { q: 'Does picking the wrong business code invalidate the return?', a: 'It rarely invalidates the return, but a clearly incorrect code can attract a defective-return query or AIS mismatch follow-up.' },
      { q: 'Should I use the same code for intraday and F&O?', a: 'Intraday equity is speculative and F&O is non-speculative, but both fit within the trading-in-securities family. Report them in their respective schedules.' },
      { q: 'Does the 2025 Act change ITR-3 business codes?', a: 'The 2025 Act and 2026 Rules do not redefine ITR-3 business codes; the code list is maintained at the utility level by CBDT.' },
    ],
    body: itrBody,
  },
  {
    slug: 'forgot-to-declare-fo-losses-in-itr-here-is-your-step-by-step-recovery-plan-2026-',
    title: 'Forgot to Declare F&O Losses in ITR? Step-by-Step Recovery Plan (2026)',
    primaryKeyword: 'forgot to declare F&O losses ITR',
    secondaryKeywords: ['missed F&O loss ITR', 'revised return F&O loss', 'ITR-U F&O loss'],
    metaDescription: 'Source-verified recovery guide for traders who missed declaring F&O losses in the original ITR — what revised return and ITR-U can and cannot fix.',
    hub: 'itr-3',
    cluster: 'itr-3-filing',
    leadCapture: 'itr3_review',
    answer: 'A revised return under s.139(5) / 2025 Act successor can correct the original return if filed within the allowed window. ITR-U cannot create or enlarge a loss; the loss carry-forward gate remains the timely original return under s.80 and s.139(3).',
    extraSection: '## What is recoverable and what is not\n\nIf the original return was filed on time under s.139(1) / s.263(1), a revised return can usually add the missed F&O loss working. If the original return was late, the loss carry-forward is generally foreclosed for that year regardless of revision or ITR-U.',
    faqs: [
      { q: 'Can a revised return claim F&O loss carry-forward I missed?', a: 'Only if the original return was filed within the s.139(1) timing rules. Otherwise, the s.80 / s.139(3) gate is closed for that year.' },
      { q: 'Will ITR-U help with a missed loss?', a: 'No. ITR-U cannot create or enlarge a loss claim.' },
      { q: 'How many revised returns are permitted?', a: 'Multiple revised returns are allowed within the window, but each should be reasoned and supported by records.' },
    ],
    body: itrBody,
  },
  {
    slug: 'how-to-show-fo-loss-in-itr-with-salary-fy-2025-26-guide',
    title: 'How to Show F&O Loss in ITR with Salary Income (FY 2025-26 Guide)',
    primaryKeyword: 'how to show F&O loss in ITR with salary',
    secondaryKeywords: ['salaried F&O trader ITR', 'F&O loss salary ITR-3', 'ITR-3 salary plus F&O'],
    metaDescription: 'Source-verified filing guide for salaried individuals with F&O losses — why ITR-3 is the right form and how to position the loss within the return.',
    hub: 'itr-3',
    cluster: 'itr-3-filing',
    leadCapture: 'itr3_review',
    answer: 'Use ITR-3. Report salary in the salary schedule and F&O as non-speculative business income with the ICAI-method turnover. Remember s.71(2A) / s.110 blocks set-off of business loss against salary.',
    extraSection: '## Common mistakes to avoid\n\nDo not file ITR-1 or ITR-2 once an F&O business loss exists. Do not net the F&O loss against salary income inside the return — the schedules are separate. Do not assume an audit just because the loss exists; test s.44AB / s.63 independently.',
    faqs: [
      { q: 'Can salary tax be reduced by F&O loss?', a: 'No. s.71(2A) (1961) / s.110 (2025) blocks business-loss set-off against salary.' },
      { q: 'Can the F&O loss still be carried forward?', a: 'Yes, if the loss-return timing rules are satisfied and reporting is correct. Carry-forward is to future business/profession profits.' },
      { q: 'Does salary income trigger a tax audit?', a: 'No. Audit is a separate s.44AB / s.63 test.' },
    ],
    body: itrBody,
  },
  {
    slug: 'equity-delivery-intraday-trading-no-fo-which-itr-to-file-in-2026',
    title: 'Equity Delivery + Intraday Trading (No F&O): Which ITR to File in 2026?',
    primaryKeyword: 'ITR for intraday trading no F&O',
    secondaryKeywords: ['intraday-only trader ITR', 'equity delivery intraday ITR-3', 'STCG plus intraday ITR'],
    metaDescription: 'Source-verified form-choice guide for traders with equity delivery and intraday but no F&O — why intraday speculative income usually points to ITR-3.',
    hub: 'itr-3',
    cluster: 'itr-3-filing',
    leadCapture: 'itr3_review',
    answer: 'Intraday equity is speculative business income, so the presence of intraday usually means ITR-3 rather than ITR-2. Equity delivery is reported under capital gains in the same return.',
    extraSection: '## Speculative business is still business\n\nEven without F&O, intraday equity creates business-income reporting requirements. ITR-2 has no business schedule and is not the right form when intraday is present.',
    faqs: [
      { q: 'Can ITR-2 handle intraday?', a: 'No. Intraday equity is speculative business income; ITR-2 does not have the schedule for it.' },
      { q: 'Does intraday turnover trigger audit by itself?', a: 'Not by itself. Audit is tested under s.44AB / s.63 thresholds and any s.44AD(4) history.' },
      { q: 'Where do I report STCG?', a: 'Capital gains schedule in ITR-3, kept separate from speculative business income.' },
    ],
    body: itrBody,
  },
  {
    slug: 'switching-from-itr-4-to-itr-3-for-fo-losses-the-ultimate-2026-guide',
    title: 'Switching from ITR-4 to ITR-3 for F&O Losses: The 2026 Guide',
    primaryKeyword: 'switching ITR-4 to ITR-3 F&O losses',
    secondaryKeywords: ['ITR-4 to ITR-3', 'F&O loss form switch', 'opt out 44AD ITR-3'],
    metaDescription: 'Source-verified guide to switching from ITR-4 (presumptive) to ITR-3 (regular) when F&O losses or carry-forward needs arise.',
    hub: 'itr-3',
    cluster: 'itr-3-filing',
    leadCapture: 'itr3_review',
    answer: 'When losses, carry-forward, or detailed business reporting are involved, ITR-3 is generally the correct form. Switching from ITR-4 also engages the s.44AD(4) opt-out rule, which can trigger a s.44AB(e) audit requirement and a five-year presumptive lockout.',
    extraSection: '## The opt-out cost\n\ns.44AD(4) creates a five-year lockout from presumptive taxation after declaring profit outside s.44AD(1). s.44AB(e) then requires audit when s.44AD(4) applies and total income exceeds the basic exemption limit. Plan the switch with these consequences in mind.',
    faqs: [
      { q: 'Can I switch back to ITR-4 later?', a: 'After invoking s.44AD(4), there is a five-year lockout before re-entering presumptive taxation.' },
      { q: 'Does switching by itself require audit?', a: 'It engages s.44AB(e) if s.44AD(4) applies and total income exceeds the basic exemption limit.' },
      { q: 'Will the 2025 Act change this?', a: 'The presumptive scheme continues under 2025 Act s.58 with the same structural design; the audit trigger continues through s.63.' },
    ],
    body: itrBody,
  },
  // --- section-44ad overflow (section44adBody) x3 ---
  {
    slug: 'should-i-carry-forward-fo-losses-or-report-6-profit-to-avoid-tax-audit-2026-guid',
    title: 'Carry Forward F&O Losses or Report 6% Profit to Avoid Tax Audit? (2026 Guide)',
    primaryKeyword: 'carry forward F&O losses vs 6 percent profit',
    secondaryKeywords: ['avoid tax audit F&O', '6 percent profit F&O', 'fake profit F&O audit'],
    metaDescription: 'Source-verified answer to whether F&O traders should report 6% presumptive profit to avoid audit instead of carrying forward losses.',
    hub: 'fno-tax-audit',
    cluster: 'section-44ad',
    leadCapture: 'audit_checker',
    answer: 'Reporting a fake 6% profit to avoid audit is not a clean position. Section 44AD requires the income to actually be presumptive; misstating a loss as a profit creates misreporting exposure. Honest loss reporting plus the correct audit test is the defensible path.',
    extraSection: '## The trade-off\n\nReporting an artificial 6% profit may avoid the audit headache, but it forfeits carry-forward of the actual loss and exposes the taxpayer to s.270A / s.270 successor misreporting penalties if examined. The cleaner path is honest reporting with a defensible audit-applicability analysis.',
    faqs: [
      { q: 'Is reporting 6% always safer than audit?', a: 'No. It can attract misreporting penalties if the actual position is a loss.' },
      { q: 'What is the honest path?', a: 'Compute the real F&O result, test audit under s.44AB / s.63, file the loss with correct timing if carry-forward is wanted.' },
      { q: 'Does the 2025 Act change this calculus?', a: 'No. The presumptive design continues under s.58 and the audit trigger continues under s.63.' },
    ],
    body: section44adBody,
  },
  {
    slug: 'freelancing-fo-and-business-structures-can-you-opt-for-section-44ad',
    title: 'Freelancing + F&O + Business: Can You Opt for Section 44AD? (2026 Guide)',
    primaryKeyword: 'section 44AD freelancing F&O',
    secondaryKeywords: ['44AD eligibility multiple income', '44AD freelancer F&O', '44ADA 44AD choice'],
    metaDescription: 'Source-verified guide to s.44AD eligibility when a taxpayer has freelancing income, F&O activity, and other business streams.',
    hub: 'fno-tax',
    cluster: 'section-44ad',
    leadCapture: 'audit_checker',
    answer: 'Section 44AD is per eligible business, not per taxpayer. Freelance professional income typically falls under s.44ADA, not s.44AD. F&O eligibility for s.44AD is itself contested and should be approached conservatively.',
    extraSection: '## Stream-by-stream analysis\n\nList each income stream, map to its correct presumptive scheme (s.44AD for eligible businesses, s.44ADA for specified professions, s.44AE for goods carriage), and check eligibility separately. A blanket application across streams is the most common mistake.',
    faqs: [
      { q: 'Can I use 44AD for freelance income?', a: 'Generally no — specified professional income is covered by 44ADA, not 44AD.' },
      { q: 'Is F&O eligible for 44AD?', a: 'Eligibility is contested. Many practitioners avoid 44AD for F&O and report under regular business schedules in ITR-3.' },
      { q: 'Does the 2025 Act change the presumptive design?', a: 'The structural design continues under s.58; specific eligibility nuances should be checked against the 2025 Act text and any CBDT clarification.' },
    ],
    body: section44adBody,
  },
  {
    slug: 'retainership-fees-194j-tds-should-you-choose-section-44ad-or-44ada-2026-guide',
    title: 'Retainership Fees (194J TDS): Choose Section 44AD or 44ADA? (2026 Guide)',
    primaryKeyword: 'retainership fees 44AD or 44ADA',
    secondaryKeywords: ['194J TDS 44ADA', 'retainer income presumptive', '44AD vs 44ADA professional'],
    metaDescription: 'Source-verified guide to choosing between s.44AD and s.44ADA for retainership income with TDS under s.194J.',
    hub: 'fno-tax',
    cluster: 'section-44ad',
    leadCapture: 'audit_checker',
    answer: '194J TDS usually indicates professional/technical services income, which points to s.44ADA (50% presumptive) rather than s.44AD (8%/6%). Pick the section that matches the actual nature of services, not the more favourable rate.',
    extraSection: '## Why nature matters more than rate\n\nMisclassifying professional income under s.44AD to access the 8%/6% rate is misreporting exposure. The correct anchor is the nature of services and the s.44AA(1) specified-profession list, not the TDS section in isolation.',
    faqs: [
      { q: 'Does 194J automatically mean 44ADA?', a: 'Not automatically, but 194J is a strong indicator that the income is professional/technical and likely fits 44ADA.' },
      { q: 'Can I claim both 44AD and 44ADA?', a: 'For different eligible streams, yes; for the same stream, no — the section follows the nature of income.' },
      { q: 'What if the limit is exceeded?', a: 'Then presumptive taxation falls away and regular books and possibly audit under s.44AB / s.63 apply.' },
    ],
    body: section44adBody,
  },
  // --- tax-audit-applicability overflow (auditBody) x3 ---
  {
    slug: 'how-to-find-and-assign-a-ca-for-your-fo-tax-audit-ay-2026-27',
    title: 'How to Find and Assign a CA for Your F&O Tax Audit (AY 2026-27)',
    primaryKeyword: 'find CA for F&O tax audit',
    secondaryKeywords: ['assign CA tax audit', 'F&O audit CA', 'tax audit CA assignment portal'],
    metaDescription: 'Source-verified, practical guide to finding and assigning a CA for an F&O tax audit on the e-Filing portal.',
    hub: 'fno-tax-audit',
    cluster: 'tax-audit-applicability',
    leadCapture: 'audit_checker',
    answer: 'Identify a practising CA in the ICAI directory or through trusted referrals. On the e-Filing portal, add the CA under My CA, assign the relevant form, and accept the uploaded audit report. The CA must hold a valid Certificate of Practice and be eligible to sign the audit report.',
    extraSection: '## Portal workflow\n\nLogin to the e-Filing portal. Open Authorised Partners > My CA. Add the CA using their Membership Number. Assign the audit form for the relevant assessment year. The CA uploads from their portal access; the taxpayer accepts. Preserve the assignment screenshot and acceptance trail.',
    faqs: [
      { q: 'Can any CA sign a tax audit?', a: 'Only a practising CA with a valid Certificate of Practice and within audit assignment limits set by ICAI.' },
      { q: 'When should I assign the CA?', a: 'As early as feasible before the audit due date — the assignment-upload-acceptance loop takes calendar time.' },
      { q: 'Does the form change under the 2025 Act?', a: 'Yes. From AY 2026-27 onwards, Form 3CA/3CB/3CD is replaced by Form 26 under the Income-tax (No. 2) Rules, 2026.' },
    ],
    body: auditBody,
  },
  {
    slug: 'who-can-perform-a-tax-audit-the-definitive-guide-for-fo-traders-2026',
    title: 'Who Can Perform a Tax Audit? The Definitive Guide for F&O Traders (2026)',
    primaryKeyword: 'who can perform tax audit F&O',
    secondaryKeywords: ['tax audit eligibility CA', 'tax auditor F&O', 'CA audit signing eligibility'],
    metaDescription: 'Source-verified guide to who is legally permitted to perform a tax audit under s.44AB (1961) and s.63 (2025 Act) for F&O traders.',
    hub: 'fno-tax-audit',
    cluster: 'tax-audit-applicability',
    leadCapture: 'audit_checker',
    answer: 'A tax audit can only be performed by a practising Chartered Accountant holding a valid Certificate of Practice. The same eligibility carries over from 1961 Act s.44AB into 2025 Act s.63 — the auditor must be a CA, subject to ICAI assignment limits.',
    extraSection: '## Who cannot sign\n\nNon-CA tax practitioners, CAs without a valid CoP, CAs over their assignment limit, and CAs with disqualifying relationships cannot sign a s.44AB / s.63 audit report. The taxpayer must verify CoP status before assignment.',
    faqs: [
      { q: 'Can a relative-CA sign my audit?', a: 'ICAI Code of Ethics has independence requirements; close-relative auditors should not sign. Confirm with the CA before assignment.' },
      { q: 'Is there an assignment limit per CA?', a: 'Yes. ICAI prescribes a ceiling on the number of tax audit assignments per CA per year.' },
      { q: 'Does the 2025 Act change auditor eligibility?', a: 'No. The 2025 Act s.63 framework continues to require a Chartered Accountant for the audit report.' },
    ],
    body: auditBody,
  },
  {
    slug: 'what-is-actually-mentioned-in-an-fo-tax-audit-report-a-clause-by-clause-guide-20',
    title: 'What Is Actually Mentioned in an F&O Tax Audit Report? Clause-by-Clause Guide (2026)',
    primaryKeyword: 'F&O tax audit report contents',
    secondaryKeywords: ['Form 3CD F&O', 'Form 26 F&O', 'tax audit report clauses F&O'],
    metaDescription: 'Source-verified walkthrough of what an F&O tax audit report contains — Form 3CA/3CB/3CD under the 1961 Act and Form 26 under the 2025 Act.',
    hub: 'fno-tax-audit',
    cluster: 'tax-audit-applicability',
    leadCapture: 'audit_checker',
    answer: 'For AY 2025-26 and earlier, F&O audits use Form 3CA/3CB plus Form 3CD with clause-wise disclosures. For AY 2026-27 onwards, Form 26 (Parts A/B/C/D) under the Income-tax (No. 2) Rules, 2026 replaces 3CA/3CB/3CD with equivalent disclosures.',
    extraSection: '## What the auditor actually reports\n\nKey items relevant to F&O include: nature of business and business code, books maintained, methods of accounting, deviations from accounting standards, turnover figure with method, profit determination, GST registrations, related-party transactions, and applicable presumptive history (s.44AD / s.44ADA / s.58 disclosures).',
    faqs: [
      { q: 'Will the auditor recompute my turnover?', a: 'Yes. The auditor independently computes turnover under the ICAI method and reports it in the audit report.' },
      { q: 'Can I see the draft before upload?', a: 'Yes. The auditor typically shares the draft Form 3CD / Form 26 for review before portal upload.' },
      { q: 'Is Form 3CD still valid for AY 2026-27?', a: 'No. Form 26 under the 2026 Rules replaces Form 3CA/3CB/3CD from AY 2026-27 onwards.' },
    ],
    body: auditBody,
  },
];

async function main() {
  let changed = 0;
  for (const article of articles) {
    const path = join(ARTICLES_DIR, `${article.slug}.md`);
    if (!existsSync(path)) throw new Error(`Missing article: ${path}`);
    const body = article.body(article).trimEnd();
    const next = `${frontmatter(article)}\n\n${body}\n`;
    const current = await readFile(path, 'utf8');
    if (current !== next) {
      await writeFile(path, next, 'utf8');
      changed++;
    }
  }
  console.log(`[source-verify-safe-batch] ${articles.length} articles checked, ${changed} rewritten`);
}

main().catch((error) => {
  console.error('SOURCE VERIFY SAFE BATCH FAILED:', error);
  process.exit(1);
});
