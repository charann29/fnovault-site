#!/usr/bin/env node
/**
 * fix-stale-gn-2022-claims.mjs
 *
 * Surgically rewrites two specific FAQ strings that flatly contradict
 * GN 2025. Both currently say:
 *   "ICAI 8th Edition Guidance Note on Tax Audit (August 2022)" +
 *   "Option premiums are NOT added separately."
 *
 * These were correct under GN 2022 but FALSE under GN 2025 (Revised 2025,
 * Tenth Edition), which reinstated the inclusion of option-sale premium
 * with an anti-double-count proviso.
 *
 * Updates them to GN 2025-aware phrasing, preserving the anti-double-count
 * spirit that traders care about operationally.
 *
 * Idempotent: re-runnable.
 */

import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const ARTICLES_DIR = path.join(__dirname, '..', 'src', 'content', 'articles');

const REPLACEMENTS = [
  {
    find: 'No. As per the ICAI 8th Edition Guidance Note on Tax Audit (August 2022), F&O turnover is strictly the sum of absolute profits and absolute losses. Option premiums are not added separately.',
    replace: 'For tax audits of FY 2025-26 (AY 2026-27) onwards, the ICAI Revised 2025 Guidance Note (Tenth Edition, para 5.11(b)) says F&O turnover is the sum of favourable and unfavourable differences, and option-sale premium is also includable — with an anti-double-count proviso: if your broker P&L already nets the option-sale premium into the per-trade profit/loss, you do not add it again. For AY 2025-26 and earlier, the GN 2022 method (which excluded option-sale premium) applied.',
  },
  {
    find: 'Per the ICAI 8th Edition Guidance Note (Aug 2022), F&O turnover is the sum of absolute profits plus the sum of absolute losses. Option writing premiums are not added separately.',
    replace: 'From FY 2025-26 (AY 2026-27) onward, ICAI Revised 2025 (Tenth Edition, para 5.11(b)) restores the inclusion of option-sale premium in turnover, with the anti-double-count proviso that you must not add premium separately when the broker P&L net figure already reflects it. The GN 2022 position (option premium excluded) applied to AY 2024-25 and AY 2025-26 audits.',
  },
  {
    find: 'By understanding that option premium is not added to turnover, recognizing the Rs 10 crore digital threshold, and avoiding the Section 44AD presumptive trap, you can confidently file your ITR-3, carry forward your losses for 8 years, and save thousands of rupees in unnecessary CA audit fees.',
    replace: 'By understanding the post-GN 2025 turnover treatment of option premium (includable per para 5.11(b)(ii), with the anti-double-count proviso for broker P&L netting), recognizing the Rs 10 crore digital threshold, and avoiding the Section 44AD presumptive trap, you can confidently file your ITR-3, carry forward your losses for 8 years, and avoid unnecessary CA audit fees.',
  },
];

const files = fs
  .readdirSync(ARTICLES_DIR)
  .filter((f) => f.endsWith('.md'))
  .map((f) => path.join(ARTICLES_DIR, f));

let totalUpdated = 0;
let totalReplacements = 0;
for (const f of files) {
  let content = fs.readFileSync(f, 'utf8');
  let changed = false;
  for (const { find, replace } of REPLACEMENTS) {
    if (content.includes(find)) {
      content = content.split(find).join(replace);
      changed = true;
      totalReplacements++;
    }
  }
  if (changed) {
    fs.writeFileSync(f, content);
    totalUpdated++;
  }
}

console.log(`Stale GN 2022 claim fix:`);
console.log(`  files updated:      ${totalUpdated}`);
console.log(`  total replacements: ${totalReplacements}`);
console.log(`  files scanned:      ${files.length}`);
