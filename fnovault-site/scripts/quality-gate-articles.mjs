#!/usr/bin/env node
/**
 * Adds publishing-quality metadata to pipeline articles.
 *
 * The pipeline can produce hundreds of overlapping drafts. This script keeps
 * the corpus output intact while making promotion explicit: only official-source
 * verified articles become indexable. Pipeline drafts stay noindex until their
 * claims are pinned to source-of-truth documents.
 */

import { readFile, writeFile, readdir, mkdir } from 'node:fs/promises';
import { existsSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = dirname(fileURLToPath(import.meta.url));
const SITE_ROOT = join(__dirname, '..');
const ARTICLES_DIR = join(SITE_ROOT, 'src/content/articles');
const RESEARCH_DIR = join(SITE_ROOT, 'public/research');
const TARGET_REVIEW_COUNT = 45;
const MANAGED_KEYS = new Set([
  'publish_tier',
  'canonical_cluster',
  'canonical_slug',
  'review_status',
  'source_confidence',
  'source_review_required',
  'needs_ca_review',
  'quality_notes',
  'noindex',
  'lead_capture',
  'reviewed_by',
  'draft',
]);
const GEO_KEYS = new Set(['geo_answer', 'geo_sources', 'geo_generated_at']);

const VERIFIED_STATUSES = new Set(['source_verified', 'ca_reviewed']);

function parseFrontmatter(raw) {
  const match = raw.match(/^---\n([\s\S]*?)\n---\n([\s\S]*)$/);
  if (!match) return { fmRaw: '', body: raw, data: {} };
  const fmRaw = match[1];
  const scalar = (key) => {
    const m = fmRaw.match(new RegExp(`^${key}:\\s*(.*)$`, 'm'));
    return m ? m[1].trim().replace(/^['"]|['"]$/g, '') : undefined;
  };
  return {
    fmRaw,
    body: match[2],
    data: {
      title: scalar('title') ?? '',
      primary_keyword: scalar('primary_keyword') ?? '',
      meta_description: scalar('meta_description') ?? '',
      hub: scalar('hub') ?? 'general',
      review_status: scalar('review_status'),
      reviewed_by: scalar('reviewed_by'),
    },
  };
}

function sanitizeBody(body) {
  const lines = body.split('\n');
  const reviewClaim = /\b(reviewed by|reviewed for accuracy by|reviewed for technical accuracy by|technically reviewed by|has been reviewed by|is reviewed by)\s+CA\s+[A-Z][A-Za-z.'-]+(?:\s+[A-Z][A-Za-z.'-]+){0,3}\b/i;
  const standaloneReview = /^\s*\*?\s*Reviewed by CA\b.*$/i;
  const replacement = '*Source basis: This research draft is checked against listed official sources where available. It is educational guidance, not personalized tax advice.*';

  for (let i = 0; i < Math.min(lines.length, 24); i++) {
    if (reviewClaim.test(lines[i]) || standaloneReview.test(lines[i])) {
      lines[i] = replacement;
    }
  }

  return lines.join('\n');
}

function removeManaged(fmRaw) {
  return fmRaw
    .split('\n')
    .filter((line) => {
      const top = line.match(/^([A-Za-z_][\w-]*):/);
      return !top || !MANAGED_KEYS.has(top[1]);
    })
    .join('\n')
    .trim();
}

function splitGeoBlock(fmRaw) {
  const rest = [];
  const geo = [];
  let collectingGeo = false;

  for (const line of fmRaw.split('\n')) {
    const top = line.match(/^([A-Za-z_][\w-]*):/);
    if (top) collectingGeo = GEO_KEYS.has(top[1]);
    if (collectingGeo) geo.push(line);
    else rest.push(line);
  }

  return {
    rest: rest.join('\n').trim(),
    geo: geo.join('\n').trim(),
  };
}

function yamlQuote(value) {
  return JSON.stringify(String(value ?? ''));
}

function textFor(article) {
  return `${article.data.title} ${article.data.primary_keyword} ${article.data.meta_description} ${article.slug}`.toLowerCase();
}

function classifyCluster(article) {
  const t = textFor(article);
  if (/(notice|148a|139\(9\)|defective|penalty|demand|intimation)/.test(t)) return 'notice-response';
  if (/(ais|tis|26as|sft|mismatch|reconcile|broker.*report|broker.*turnover|zerodha|groww|upstox)/.test(t)) return 'broker-ais-reconciliation';
  if (/(itr-?3|itr ?4|schedule bp|balance sheet|p&l|filing|return)/.test(t)) return 'itr-3-filing';
  if (/(44ad|presumptive|6%|8%|lock-in|lock in)/.test(t)) return 'section-44ad';
  if (/(tax audit|44ab|3cd|3ca|3cb|audit limit|audit applicability|audit fee)/.test(t)) return 'tax-audit-applicability';
  if (/(turnover|absolute profit|premium|icai|contract value)/.test(t)) return 'turnover-calculation';
  if (/(loss|carry forward|set off|set-off|cfl|salary income|capital gains)/.test(t)) return 'loss-setoff-carryforward';
  if (/(books|44aa|maintain books)/.test(t)) return 'books-records';
  return 'off-topic-or-general';
}

function leadCaptureFor(cluster) {
  if (cluster === 'notice-response') return 'notice_help';
  if (cluster === 'tax-audit-applicability' || cluster === 'section-44ad') return 'audit_checker';
  if (cluster === 'itr-3-filing' || cluster === 'loss-setoff-carryforward') return 'itr3_review';
  return 'consolidation_report';
}

function confidenceFor(cluster, isVerified) {
  if (isVerified) return 'high';
  if (['turnover-calculation', 'tax-audit-applicability', 'section-44ad', 'loss-setoff-carryforward', 'itr-3-filing', 'notice-response'].includes(cluster)) {
    return 'needs_source_verification';
  }
  if (cluster === 'broker-ais-reconciliation' || cluster === 'notice-response') return 'medium';
  if (cluster === 'off-topic-or-general') return 'low';
  return 'needs_source_verification';
}

function score(article) {
  const t = textFor(article);
  const cluster = classifyCluster(article);
  const clusterBase = {
    'tax-audit-applicability': 45,
    'turnover-calculation': 42,
    'loss-setoff-carryforward': 40,
    'itr-3-filing': 38,
    'broker-ais-reconciliation': 36,
    'section-44ad': 34,
    'notice-response': 32,
    'books-records': 22,
    'off-topic-or-general': 5,
  }[cluster];
  let s = clusterBase;
  if (/(do i need|mandatory|which itr|how to|can i|should i|what happens|guide)/.test(t)) s += 8;
  if (/(salary|loss|turnover|audit|itr-3|ais|broker|zerodha|notice|44ad|44ab)/.test(t)) s += 8;
  if (/(calculator|checklist|decision|matrix|flowchart|step-by-step|step by step)/.test(t)) s += 5;
  if (/(hardware|pipe fitting|political|vat|cst|transfer pricing|3ceb|gstr|hsn|slump sale|bearer cheque)/.test(t)) s -= 30;
  if (/(crypto|delta exchange)/.test(t)) s -= 8;
  return s;
}

function appendManagedFields(fmRaw, fields) {
  const clean = removeManaged(fmRaw);
  const { rest, geo } = splitGeoBlock(clean);
  const lines = [rest];
  for (const [key, value] of Object.entries(fields)) {
    if (typeof value === 'boolean') lines.push(`${key}: ${value}`);
    else lines.push(`${key}: ${yamlQuote(value)}`);
  }
  if (geo) lines.push(geo);
  return lines.join('\n');
}

async function writeSourceTruthDoc(summary) {
  await mkdir(RESEARCH_DIR, { recursive: true });
  const doc = `# F&O Tax Source-of-Truth Matrix

This file separates authoritative legal/tax sources from corpus evidence. The corpus is used for demand, pain language, and competitor-gap discovery. It is not treated as legal truth.

## Primary Authorities

| Claim Area | Source of Truth | URL | Status |
| --- | --- | --- | --- |
| Income-tax sections: 43(5), 44AA, 44AB, 44AD, 71, 72, 80, 139, 143, 271B | Income Tax Department Act page and India Code PDF | https://www.incometaxindia.gov.in/income-tax-act, https://www.indiacode.nic.in/bitstream/123456789/2435/1/a1961-43.pdf | Reachable; PDF extracted |
| ITR forms, ITR-3/ITR-4 applicability, utilities, schemas, validations | Income Tax e-Filing portal downloads | https://www.incometax.gov.in/iec/foportal/downloads/income-tax-returns | Reachable |
| Income-tax rules and form mechanics | Income Tax Department: Income-tax Rules, 1962 | https://www.incometaxindia.gov.in/income-tax-rules | Reachable |
| Yearly amendments and due-date changes | Finance Acts and CBDT circulars/notifications | https://www.incometaxindia.gov.in/finance-acts, https://www.incometaxindia.gov.in/circulars, https://www.incometaxindia.gov.in/notifications | Reachable |
| F&O turnover method and Section 44AB audit-threshold guidance | ICAI Guidance Note on Tax Audit under Section 44AB, revised 2023 | https://resource.cdn.icai.org/75812dtc61332.pdf | Extracted |
| Extracted excerpts for article verification | Source evidence artifact | /research/source_evidence.md | Generated |
| Final interpretation for personalized filing calls | Qualified tax professional review | Internal review | Optional extra gate, not a substitute for source verification |

## Rules For Publication

1. Corpus sources, YouTube transcripts, competitor blogs, and forum posts can prove market demand, but cannot prove tax correctness.
2. Any article about audit applicability, Section 44AD, Section 271B, ITR form choice, or loss carry-forward remains noindex until official source excerpts are pinned and reviewed.
3. Articles may discuss statutory due-date mechanics from Section 139 only in general terms unless the specific AY extension or notification is separately pinned.
4. Pages with old/stale citation URLs must be marked needs_source_update or refreshed by GEO enrichment before promotion.
5. Broker-specific facts must be checked against broker Tax P&L/AIS user documents before personalized advice.
6. The first publish batch is the source-verified queue, not the full archive.

## Current Gate Summary

- Total articles scanned: ${summary.total}
- Review candidates selected: ${summary.reviewCandidates}
- Support candidates: ${summary.supportCandidates}
- Archive drafts: ${summary.archive}
- Source-verified live articles: ${summary.sourceVerified}

## Corpus Quality Backlog

1. Add Reddit and forum data for trader pain language.
2. Add Quora/TradingQnA/manual community threads where APIs are unavailable.
3. Add broker help pages for Zerodha, Groww, Upstox, Angel One, Dhan, and ICICI Direct Tax P&L exports.
4. Add AIS/TIS official help pages once stable direct URLs are pinned.
5. Add official-source excerpts for edge cases: exact current 44AD enhanced threshold, broker/AIS workflows, and AY 2026-27 extension notifications.
6. Re-run competitor SERP expansion after SerpAPI quota resets or plan is upgraded.
`;
  const evidenceDoc = `# F&O Tax Source Evidence

This file pins the official excerpts currently used for source verification. It intentionally covers only claims that have been checked against official source documents.

## Official Documents Extracted

| Source | URL | Evidence Use |
| --- | --- | --- |
| India Code PDF: Income-tax Act, 1961 | https://www.indiacode.nic.in/bitstream/123456789/2435/1/a1961-43.pdf | Sections 43(5), 44AA, 44AB, 44AD, 71, 72, 80, 139, 143, 271B |
| Income Tax e-Filing Portal: Income Tax Returns downloads | https://www.incometax.gov.in/iec/foportal/downloads/income-tax-returns | ITR form availability and ITR-1/2/4 descriptions |
| Income Tax e-Filing Portal: Individual with Business/Profession help | https://www.incometax.gov.in/iec/foportal/help/individual-business-profession | ITR-3/ITR-4 applicability, ITR-4 restrictions, Form 3CB-CD overview |
| ICAI Guidance Note on Tax Audit under Section 44AB, revised 2023 | https://resource.cdn.icai.org/75812dtc61332.pdf | F&O turnover method, Section 44AB threshold text, Section 271B guidance |

## Extracted Excerpts

### Section 43(5): Derivatives on Recognised Stock Exchange

Income-tax Act, 1961, Section 43(5) defines a speculative transaction, then provides that an eligible transaction in respect of trading in derivatives referred to in the Securities Contracts (Regulation) Act, carried out in a recognised stock exchange, shall not be deemed to be a speculative transaction.

### Section 44AA: Books of Account

Income-tax Act, 1961, Section 44AA requires specified persons carrying on business or profession to keep and maintain books of account and other documents that enable the Assessing Officer to compute total income.

### Section 44AB: Audit of Accounts

Income-tax Act, 1961, Section 44AB(a) says a person carrying on business shall get accounts audited if total sales, turnover, or gross receipts in business exceed Rs. 1 crore in any previous year. ICAI Guidance Note para 3.1 quotes the Section 44AB(a) proviso: where aggregate cash receipts and aggregate cash payments each do not exceed 5% of the relevant totals, the clause has effect as if "one crore rupees" were substituted by "ten crore rupees". Section 44AB(e) separately applies where Section 44AD(4) applies and total income exceeds the maximum amount not chargeable to income-tax.

### Section 44AD: Presumptive Business Income

Income-tax Act, 1961, Section 44AD(1) deems 8% of turnover/gross receipts, or a higher claimed amount, as business profits for an eligible assessee in an eligible business. The proviso substitutes 6% for specified banking/electronic receipts. Section 44AD(4) creates the five-assessment-year lockout after opting out, and Section 44AD(5) requires books and audit when that lockout applies and income exceeds the basic exemption limit. The extracted India Code text states a Rs. 2 crore eligible-business turnover limit; ICAI notes Finance Act, 2023 revised Section 44AD/44ADA limits upward from AY 2024-25, so articles must not state a current Rs. 3 crore limit unless separately pinned.

### Sections 71 and 72: Set-off and Carry-forward

Income-tax Act, 1961, Section 71(2A) says business loss cannot be set off against salary income. Section 72 allows non-speculative business loss not set off under Section 71 to be carried forward and set off against future business/profession profits; Section 72(3) limits this to eight assessment years.

### Sections 80, 139 and 143: Return Timing for Loss Claims

Income-tax Act, 1961, Section 80 says a loss must be determined in pursuance of a return filed in accordance with Section 139(3) to be carried forward and set off under Section 72. Section 139(3) says a person claiming business/profession or capital-gains loss carry-forward may furnish a return of loss within the time allowed under Section 139(1). Section 143(1)(a)(iii) allows disallowance of a loss claimed where the return for the year for which set-off is claimed was furnished beyond the due date specified under Section 139(1). The extracted Act text contains statutory due-date categories, but AY-specific extensions must be separately checked.

### Section 271B: Failure to Get Accounts Audited

Income-tax Act, 1961, Section 271B states that failure to get accounts audited or furnish the audit report required under Section 44AB can attract a penalty equal to 0.5% of total sales, turnover, or gross receipts, or Rs. 1,50,000, whichever is less. ICAI Guidance Note para 8.2 also notes that Section 273B may protect the assessee where reasonable cause for the failure is proved. No pinned source supports describing Section 271B as a Finance Act 2026 "fee".

### ICAI Guidance Note: F&O Turnover

ICAI Guidance Note on Tax Audit under Section 44AB, revised 2023, para 5.10 says derivatives, futures, and options are squared up by receipts/payments of differences, and turnover is determined for tax-audit purposes by taking the total of favourable and unfavourable differences in squared-off transactions. It also says premium received on sale of options is to be included in turnover, but where the premium received is included for determining net profit, such net profit should not be separately included.

### ITR-3 and ITR-4 Applicability

The Income Tax e-Filing Portal business/profession help page says ITR-3 applies to individuals and HUFs having income under salary/pension, house property, profits or gains of business or profession, capital gains, or other sources, and who are not eligible for ITR-1, ITR-2, or ITR-4. It says ITR-4 applies to eligible resident individuals/HUFs/firms using presumptive income under Sections 44AD, 44ADA, or 44AE, subject to restrictions including brought-forward or carried-forward losses and total income above Rs. 50 lakh.

## Not Yet Source-Verified

- AY 2026-27 due-date extensions or any claim that non-audit ITR-3 is due on 31 August 2026.
- Any claim that Section 271B has been converted from a penalty to a fee.
- Any exact current Section 44AD Rs. 3 crore threshold claim unless separately pinned to official Finance Act/current Act text.
- Broker-specific Tax P&L/AIS mechanics for Zerodha, Groww, Upstox, Angel One, Dhan, or ICICI Direct.
`;
  await writeFile(join(RESEARCH_DIR, 'source_truth_matrix.md'), doc, 'utf8');
  await writeFile(join(RESEARCH_DIR, 'corpus_quality_backlog.md'), doc, 'utf8');
  await writeFile(join(RESEARCH_DIR, 'source_evidence.md'), evidenceDoc, 'utf8');
}

async function main() {
  if (!existsSync(ARTICLES_DIR)) return;
  const files = (await readdir(ARTICLES_DIR)).filter((file) => file.endsWith('.md')).sort();
  const articles = [];
  for (const file of files) {
    const raw = await readFile(join(ARTICLES_DIR, file), 'utf8');
    const parsed = parseFrontmatter(raw);
    if (!parsed.fmRaw || !parsed.data.title) continue;
    const slug = file.replace(/\.md$/, '');
    const cluster = classifyCluster({ slug, ...parsed });
    articles.push({ file, slug, raw, ...parsed, cluster, score: score({ slug, ...parsed }) });
  }

  const sorted = [...articles].sort((a, b) => b.score - a.score);
  const quotaByCluster = new Map();
  const selected = new Set();
  for (const article of sorted) {
    if (selected.size >= TARGET_REVIEW_COUNT) break;
    if (article.cluster === 'off-topic-or-general') continue;
    const used = quotaByCluster.get(article.cluster) ?? 0;
    if (used >= 8) continue;
    selected.add(article.slug);
    quotaByCluster.set(article.cluster, used + 1);
  }
  for (const article of sorted) {
    if (selected.size >= TARGET_REVIEW_COUNT) break;
    if (article.cluster === 'off-topic-or-general') continue;
    selected.add(article.slug);
  }

  const canonicalByCluster = new Map();
  for (const article of sorted) {
    if (!canonicalByCluster.has(article.cluster) && article.cluster !== 'off-topic-or-general') {
      canonicalByCluster.set(article.cluster, article.slug);
    }
  }

  let changed = 0;
  let reviewCandidates = 0;
  let supportCandidates = 0;
  let archive = 0;
  let sourceVerified = 0;

  for (const article of articles) {
    const isVerified = VERIFIED_STATUSES.has(article.data.review_status);
    const isCaReviewed = article.data.review_status === 'ca_reviewed';
    const isSelected = selected.has(article.slug);
    const isSupport = !isSelected && article.cluster !== 'off-topic-or-general' && article.score >= 35;
    const publishTier = isVerified || isSelected ? 'review_candidate' : isSupport ? 'support_candidate' : 'archive';
    const reviewStatus = isVerified ? article.data.review_status : isSelected ? 'pending_source_review' : 'pipeline_draft';
    const canonicalSlug = isVerified || isSelected ? article.slug : canonicalByCluster.get(article.cluster) ?? article.slug;
    const noindex = !isVerified;
    const fields = {
      draft: !isVerified,
      publish_tier: publishTier,
      canonical_cluster: article.cluster,
      canonical_slug: canonicalSlug,
      review_status: reviewStatus,
      source_confidence: confidenceFor(article.cluster, isVerified),
      source_review_required: !isVerified,
      quality_notes: isVerified
        ? 'Source verified against pinned official source evidence. Keep indexable while source excerpts remain current.'
        : isSelected
        ? 'Selected for the first source verification batch. Keep noindex until official source excerpts are pinned.'
        : isSupport
          ? 'Useful support draft, but not in the first source verification batch. Canonicalize before promotion.'
          : 'Pipeline archive draft. Do not promote without dedupe and official source review.',
      noindex,
      lead_capture: leadCaptureFor(article.cluster),
    };
    if (isCaReviewed && article.data.reviewed_by) fields.reviewed_by = article.data.reviewed_by;

    if (publishTier === 'review_candidate') reviewCandidates++;
    else if (publishTier === 'support_candidate') supportCandidates++;
    else archive++;
    if (isVerified) sourceVerified++;

    const nextFm = appendManagedFields(article.fmRaw, fields);
    const nextRaw = `---\n${nextFm}\n---\n${sanitizeBody(article.body)}`;
    if (nextRaw !== article.raw) {
      await writeFile(join(ARTICLES_DIR, article.file), nextRaw, 'utf8');
      changed++;
    }
  }

  await writeSourceTruthDoc({ total: articles.length, reviewCandidates, supportCandidates, archive, sourceVerified });
  console.log(`[quality-gate] ${articles.length} articles scanned, ${reviewCandidates} review candidates, ${supportCandidates} support candidates, ${archive} archived, ${sourceVerified} source verified, ${changed} changed`);
}

main().catch((error) => {
  console.error('QUALITY GATE FAILED:', error);
  process.exit(1);
});
