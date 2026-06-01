#!/usr/bin/env node
/**
 * inject-icai-gn-2025-callout.mjs
 *
 * The ICAI Guidance Note on Tax Audit under Section 44AB (Revised 2025)
 * — Tenth Edition, Direct Taxes Committee — reverses the 2022 position:
 *
 *   GN 2022: "Premium received on sale of options is NOT to be included
 *             in turnover."  (option-sale premium EXCLUDED)
 *
 *   GN 2025: "Premium received on sale of options is ALSO to be included
 *             in turnover. However, where the premium received is included
 *             for determining net profit for transactions, then such net
 *             profit should not be separately included."  (INCLUDED with
 *             anti-double-count proviso)
 *
 * Effective for tax audits of FY 2025-26 (AY 2026-27) onwards.
 *
 * This script:
 *   1. Finds every source_verified article that mentions turnover, 44AB,
 *      or option premium.
 *   2. Injects a "GN 2025 — turnover formula reversal" callout at the
 *      top of the body (idempotent — re-runs do not duplicate).
 *   3. Updates frontmatter:
 *        - bumps `updated` to today
 *        - sets `icai_gn_edition: "2025"`
 *        - adds quality_note about the reversal
 *
 * Safe to re-run.
 */

import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const ARTICLES_DIR = path.join(__dirname, '..', 'src', 'content', 'articles');
const TODAY = new Date().toISOString().slice(0, 10);

const CALLOUT_MARKER = '<!-- icai-gn-2025-callout -->';
const CALLOUT_BLOCK = `${CALLOUT_MARKER}
> **ICAI Guidance Note on Tax Audit (Revised 2025) — turnover formula update.**
> The ICAI Direct Taxes Committee's Tenth Edition (Revised 2025) of the
> *Guidance Note on Tax Audit under Section 44AB* updates the F&O turnover
> method. For tax audits of **FY 2025-26 (AY 2026-27) onwards**, the
> turnover formula is:
>
> 1. Sum of favourable and unfavourable differences on squared-off trades; **plus**
> 2. **Premium received on sale of options** — with anti-double-count proviso:
>    if your broker P&L already nets the option-sale premium into the
>    per-trade profit/loss, do not add the premium separately.
> 3. Differences on reverse trades also count.
> 4. Open positions at year-end are picked up when squared off.
> 5. Delivery-settled derivatives use the trade-vs-settlement price difference;
>    if you held the underlying as stock-in-trade, the entire sale value is
>    business turnover.
>
> This **reverses the GN 2022 (Aug 2022, Ninth Edition reprint) position**
> that excluded option-sale premium. Audits for AY 2024-25 and AY 2025-26
> were governed by GN 2022. From AY 2026-27 onward, GN 2025 applies.
>
> Source: ICAI, *Guidance Note on Tax Audit under Section 44AB of the
> Income-tax Act, 1961 (Revised 2025)*, Direct Taxes Committee, Tenth
> Edition, para 5.11(b).
`;

const REVERSAL_REGEX = /(turnover|44AB|44 AB|premium.{0,30}options?|options?.{0,30}premium|favourable.{0,30}unfavourable)/i;

function processFile(filePath) {
  const raw = fs.readFileSync(filePath, 'utf8');
  const fmMatch = raw.match(/^---\n([\s\S]*?)\n---\n([\s\S]*)$/);
  if (!fmMatch) return { skipped: 'no-frontmatter' };
  const fm = fmMatch[1];
  const body = fmMatch[2];

  if (!/^review_status:\s*"source_verified"/m.test(fm)) {
    return { skipped: 'not-verified' };
  }
  if (!REVERSAL_REGEX.test(body) && !REVERSAL_REGEX.test(fm)) {
    return { skipped: 'no-turnover-topic' };
  }
  if (body.includes(CALLOUT_MARKER)) {
    return { skipped: 'already-injected' };
  }

  // 1. Inject callout at top of body (after any leading H1/H2 or directly at top)
  const lines = body.split('\n');
  // Find insertion point: after the first heading if it exists in the first 3 lines, else at top.
  let insertAt = 0;
  for (let i = 0; i < Math.min(lines.length, 5); i++) {
    if (/^#{1,3}\s/.test(lines[i])) {
      insertAt = i + 1;
      break;
    }
  }
  // Skip a blank line after the heading if present
  if (lines[insertAt] === '') insertAt++;
  const newBody = [
    ...lines.slice(0, insertAt),
    '',
    CALLOUT_BLOCK,
    ...lines.slice(insertAt),
  ].join('\n');

  // 2. Frontmatter updates (idempotent)
  let newFm = fm;
  newFm = newFm.replace(/^updated:\s*".*?"/m, `updated: "${TODAY}"`);
  if (!/^icai_gn_edition:/m.test(newFm)) {
    newFm += `\nicai_gn_edition: "2025"`;
  } else {
    newFm = newFm.replace(/^icai_gn_edition:\s*".*?"/m, `icai_gn_edition: "2025"`);
  }

  const out = `---\n${newFm}\n---\n${newBody}`;
  fs.writeFileSync(filePath, out);
  return { updated: true };
}

const files = fs
  .readdirSync(ARTICLES_DIR)
  .filter((f) => f.endsWith('.md'))
  .map((f) => path.join(ARTICLES_DIR, f));

const stats = { updated: 0, already: 0, notVerified: 0, noTopic: 0, noFm: 0 };
for (const f of files) {
  const r = processFile(f);
  if (r.updated) stats.updated++;
  else if (r.skipped === 'already-injected') stats.already++;
  else if (r.skipped === 'not-verified') stats.notVerified++;
  else if (r.skipped === 'no-turnover-topic') stats.noTopic++;
  else if (r.skipped === 'no-frontmatter') stats.noFm++;
}

console.log('ICAI GN 2025 callout injection complete:');
console.log(`  updated:           ${stats.updated}`);
console.log(`  already-injected:  ${stats.already}`);
console.log(`  not-verified:      ${stats.notVerified}`);
console.log(`  no-turnover-topic: ${stats.noTopic}`);
console.log(`  no-frontmatter:    ${stats.noFm}`);
console.log(`  total scanned:     ${files.length}`);
