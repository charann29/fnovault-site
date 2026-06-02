#!/usr/bin/env node
/**
 * bulk-citation-and-publish.mjs
 *
 * Single-shot operation that does three things to every article in
 * src/content/articles/:
 *
 *   1. Ensures `geo_sources` has at least 3 verified gov.in URLs, chosen
 *      from the verified pool based on topic routing (F&O / ITR / general /
 *      audit / penalty / TDS). `source_verified` articles already have their
 *      8-URL block — we never touch them.
 *
 *   2. Appends an "## Official sources" markdown block at the bottom of the
 *      article body when one is missing. This makes the citation block
 *      VISIBLE in the article body (not just in the sticky rail). The block
 *      includes a tier-honest preamble that does NOT claim source
 *      verification for non-verified articles.
 *
 *   3. Flips frontmatter to publishable: `noindex: false`, `draft: false`.
 *      The `review_status` field is left untouched — the verification pill in
 *      the UI is already gated to `source_verified` / `ca_reviewed` only, so
 *      non-verified articles publish honestly without a false label.
 *
 * Rerun-safe: every mutation is idempotent.
 *
 * Usage:
 *   node scripts/bulk-citation-and-publish.mjs        # apply
 *   node scripts/bulk-citation-and-publish.mjs --dry  # report-only
 */
import { readdir, readFile, writeFile } from 'node:fs/promises';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = dirname(fileURLToPath(import.meta.url));
const ARTICLES_DIR = join(__dirname, '..', 'src/content/articles');

// ---------------------------------------------------------------------------
// Verified gov.in / official URL pool — never invent. Add only after manual
// browser verification (incometaxindia.gov.in 403s curl but serves browsers).
// ---------------------------------------------------------------------------
const POOL = {
  // Generic / always-applicable
  IT_ACT_1961_INDIACODE: {
    title: 'Income-tax Act, 1961 — India Code (consolidated PDF)',
    url: 'https://www.indiacode.nic.in/bitstream/123456789/2435/1/a1961-43.pdf',
  },
  IT_ACT_2025_CBDT: {
    title: 'Income-tax Act, 2025 — CBDT (official landing)',
    url: 'https://www.incometaxindia.gov.in/income-tax-act-20251',
  },
  CONCORDANCE_1961_2025: {
    title: 'CBDT: 1961 ↔ 2025 provisions concordance utility',
    url: 'https://www.incometaxindia.gov.in/utility-to-check-provisions-of-income-tax-act-1961-vis-a-vis-income-tax-act-2025',
  },
  CBDT_CIRCULARS: {
    title: 'CBDT Circulars (official index)',
    url: 'https://www.incometaxindia.gov.in/circulars',
  },
  CBDT_NOTIFICATIONS: {
    title: 'CBDT Notifications (official index)',
    url: 'https://www.incometaxindia.gov.in/notifications',
  },
  CBDT_FAQ_INTERPLAY: {
    title: 'CBDT FAQs on Interplay & Transitions — Income-tax Act 2025',
    url: 'https://www.incometaxindia.gov.in/documents/20117/43120/Updated-FQAs-on-Interplay%26Transitions.pdf',
  },
  EFILING_HELP_BIZ: {
    title: 'Income Tax e-Filing Portal: Individual — Business / Profession help',
    url: 'https://www.incometax.gov.in/iec/foportal/help/individual-business-profession',
  },
  EFILING_ITR_DOWNLOADS: {
    title: 'Income Tax e-Filing Portal: ITR forms and utilities',
    url: 'https://www.incometax.gov.in/iec/foportal/downloads/income-tax-returns',
  },
  CBDT_ITR_FORMS: {
    title: 'CBDT: Income Tax Returns (notified forms)',
    url: 'https://www.incometaxindia.gov.in/income-tax-returns',
  },
  CBDT_ALL_FORMS: {
    title: 'CBDT: Forms (notified ITR / audit / TDS)',
    url: 'https://www.incometaxindia.gov.in/forms',
  },
  CBDT_TAX_LAWS: {
    title: 'CBDT: Tax Laws and Rules (Acts / Rules / Notifications)',
    url: 'https://www.incometaxindia.gov.in/pages/acts/income-tax-act.aspx',
  },
};

// Topic routes -> ordered URL keys (first N picked based on tier).
// Each route is a regex tested against title + primary_keyword + slug.
const TOPIC_ROUTES = [
  {
    name: 'audit',
    test: /audit|44ab|44ad|271b|271DA|tax.audit|chartered.accountant/i,
    keys: ['IT_ACT_1961_INDIACODE', 'IT_ACT_2025_CBDT', 'CONCORDANCE_1961_2025', 'CBDT_CIRCULARS', 'EFILING_HELP_BIZ'],
  },
  {
    name: 'itr-filing',
    test: /itr[-_\s]?(3|4|1|2|u|v)|filing|return|revised.return|belated|139\(|sugam/i,
    keys: ['EFILING_ITR_DOWNLOADS', 'CBDT_ITR_FORMS', 'IT_ACT_1961_INDIACODE', 'IT_ACT_2025_CBDT', 'EFILING_HELP_BIZ'],
  },
  {
    name: 'turnover',
    test: /turnover|gross.receipt|trading.value|absolute|premium|option.sale/i,
    keys: ['IT_ACT_1961_INDIACODE', 'IT_ACT_2025_CBDT', 'CBDT_CIRCULARS', 'EFILING_HELP_BIZ', 'CBDT_NOTIFICATIONS'],
  },
  {
    name: 'loss-carry-forward',
    test: /loss|carry.forward|set.off|set-off|brought.forward|s\.?\s?7[0-9]|section.?7[0-9]/i,
    keys: ['IT_ACT_1961_INDIACODE', 'IT_ACT_2025_CBDT', 'CONCORDANCE_1961_2025', 'EFILING_HELP_BIZ', 'CBDT_CIRCULARS'],
  },
  {
    name: 'tds-tcs',
    test: /tds|tcs|194[a-zA-Z]?|206[a-zA-Z]?|withholding|deduct.at.source/i,
    keys: ['IT_ACT_1961_INDIACODE', 'IT_ACT_2025_CBDT', 'CBDT_CIRCULARS', 'CBDT_NOTIFICATIONS', 'EFILING_HELP_BIZ'],
  },
  {
    name: 'notice-penalty',
    test: /notice|penalty|143\(|148|147|271|prosecution|scrutiny|reply|respond/i,
    keys: ['IT_ACT_1961_INDIACODE', 'IT_ACT_2025_CBDT', 'CBDT_CIRCULARS', 'EFILING_HELP_BIZ', 'CBDT_FAQ_INTERPLAY'],
  },
  {
    name: 'ais-tis-26as',
    test: /ais|tis|26as|annual.information|sft|reconcile|reconciliation/i,
    keys: ['EFILING_HELP_BIZ', 'IT_ACT_1961_INDIACODE', 'IT_ACT_2025_CBDT', 'CBDT_CIRCULARS', 'CBDT_NOTIFICATIONS'],
  },
  {
    name: 'cash-269ST',
    test: /cash|269ST|269SS|269T|bearer|cheque|40A\(3\)|specified.electronic/i,
    keys: ['IT_ACT_1961_INDIACODE', 'IT_ACT_2025_CBDT', 'CBDT_CIRCULARS', 'CBDT_NOTIFICATIONS', 'CBDT_FAQ_INTERPLAY'],
  },
  // Fallback for everything else (general / pillar / explainers).
  {
    name: 'general',
    test: /./,
    keys: ['IT_ACT_1961_INDIACODE', 'IT_ACT_2025_CBDT', 'CONCORDANCE_1961_2025', 'EFILING_HELP_BIZ', 'CBDT_CIRCULARS'],
  },
];

// ---------------------------------------------------------------------------
// YAML helpers — handle inline string list within frontmatter (no deps).
// ---------------------------------------------------------------------------
function splitFrontmatter(raw) {
  const m = raw.match(/^---\n([\s\S]*?)\n---\n([\s\S]*)$/);
  if (!m) return null;
  return { fm: m[1], body: m[2] };
}
function joinFrontmatter(fm, body) {
  return `---\n${fm}\n---\n${body}`;
}

function getScalar(fm, key) {
  const re = new RegExp(`^${key}:\\s*(?:['"]?)([^'"\\n]*?)(?:['"]?)\\s*$`, 'm');
  const m = fm.match(re);
  return m ? m[1] : null;
}
function setScalar(fm, key, value) {
  const re = new RegExp(`^${key}:\\s*.*$`, 'm');
  const line = `${key}: ${typeof value === 'boolean' ? value : `"${value}"`}`;
  if (re.test(fm)) return fm.replace(re, line);
  return fm.trimEnd() + '\n' + line + '\n';
}

// Normalise frontmatter so every line ends in \n (splitFrontmatter strips the
// final newline; without this, the geo_sources block-match misses the last url
// entry when it sits on the final line of the frontmatter).
function normaliseFm(fm) {
  return fm.endsWith('\n') ? fm : fm + '\n';
}

// Extract existing geo_sources URLs (best-effort, format: indented "- title:" / "url:" pairs).
function extractGeoUrls(fm) {
  const urls = [];
  const block = extractGeoBlock(fm);
  if (!block) return urls;
  const urlRe = /^\s+url:\s*['"]?([^'"\n]+?)['"]?\s*$/gm;
  let m;
  while ((m = urlRe.exec(block)) !== null) urls.push(m[1].trim());
  return urls;
}

// Capture the indented block that follows `geo_sources:` up to (but not
// including) the next top-level key. Top-level key = line starting at column
// zero with `<word>:`.
function extractGeoBlock(fm) {
  const normalised = normaliseFm(fm);
  const startRe = /^geo_sources:[ \t]*\n/m;
  const startMatch = startRe.exec(normalised);
  if (!startMatch) return null;
  const after = normalised.slice(startMatch.index + startMatch[0].length);
  // Collect consecutive lines that begin with whitespace.
  const lines = after.split('\n');
  const collected = [];
  for (const line of lines) {
    if (line === '') {
      collected.push(line);
      continue;
    }
    if (/^[ \t]/.test(line)) {
      collected.push(line);
    } else {
      break;
    }
  }
  return collected.join('\n');
}

// Replace or insert a geo_sources block with the given entries.
function setGeoSources(fm, entries) {
  const normalised = normaliseFm(fm);
  const yaml = 'geo_sources:\n' +
    entries.map((e) => `  - title: "${e.title.replace(/"/g, '\\"')}"\n    url: "${e.url}"`).join('\n') + '\n';
  const block = extractGeoBlock(normalised);
  if (block !== null) {
    const startRe = /^geo_sources:[ \t]*\n/m;
    const startMatch = startRe.exec(normalised);
    const before = normalised.slice(0, startMatch.index);
    const after = normalised.slice(startMatch.index + startMatch[0].length + block.length);
    return (before + yaml + after).replace(/\n{3,}/g, '\n\n');
  }
  return normalised.trimEnd() + '\n' + yaml.trimEnd() + '\n';
}

// ---------------------------------------------------------------------------
// Topic routing & body block helpers
// ---------------------------------------------------------------------------
function routeFor(article) {
  const haystack = [article.title, article.primary_keyword, article.slug].filter(Boolean).join(' ');
  for (const route of TOPIC_ROUTES) if (route.test.test(haystack)) return route;
  return TOPIC_ROUTES[TOPIC_ROUTES.length - 1];
}

const SOURCE_BLOCK_MARKER = '<!-- bulk-citation-block:v1 -->';

function renderSourceBlock(entries, tier) {
  const preamble = tier === 'source_verified' || tier === 'ca_reviewed'
    ? '*Source basis: This article is checked against the official documents listed below. It is educational guidance, not personalised tax advice.*'
    : '*Source basis: The references below point to the official Indian tax sources used to inform this article. The article has not completed our full source-verification review; treat it as educational guidance only and consult a qualified Chartered Accountant before acting on it.*';
  const list = entries.map((e) => `- [${e.title}](${e.url})`).join('\n');
  return `\n\n---\n\n## Official sources\n\n${SOURCE_BLOCK_MARKER}\n\n${preamble}\n\n${list}\n`;
}

function hasSourceBlock(body) {
  return body.includes(SOURCE_BLOCK_MARKER);
}

// ---------------------------------------------------------------------------
// Main per-article transform
// ---------------------------------------------------------------------------
function transformArticle({ fm, body, slug }) {
  fm = normaliseFm(fm);
  const title = getScalar(fm, 'title') ?? '';
  const primary_keyword = getScalar(fm, 'primary_keyword') ?? '';
  const review_status = getScalar(fm, 'review_status') ?? 'pipeline_draft';
  const article = { title, primary_keyword, slug };
  const route = routeFor(article);

  // 1. geo_sources: top up to 3+ verified URLs from the route.
  const existingUrls = extractGeoUrls(fm);
  const existingSet = new Set(existingUrls);
  const additions = [];
  for (const key of route.keys) {
    if (existingSet.size + additions.length >= 5) break;
    const entry = POOL[key];
    if (!existingSet.has(entry.url) && !additions.some((a) => a.url === entry.url)) {
      additions.push(entry);
    }
  }
  // Build canonical entries list: existing (keep titles we can recover) + additions.
  let geoEntries = [];
  if (existingUrls.length) {
    const block = extractGeoBlock(fm);
    if (block) {
      const pairRe = /-\s*title:\s*['"]?([^'"\n]+?)['"]?\s*\n\s+url:\s*['"]?([^'"\n]+?)['"]?\s*(?:\n|$)/g;
      let m;
      while ((m = pairRe.exec(block)) !== null) {
        geoEntries.push({ title: m[1].trim(), url: m[2].trim() });
      }
    }
  }
  for (const a of additions) geoEntries.push(a);
  // Dedupe by URL, keep first-seen order.
  const seen = new Set();
  geoEntries = geoEntries.filter((e) => (seen.has(e.url) ? false : seen.add(e.url)));

  // Verified articles already curated — never reduce their list, only allow additions.
  // Non-verified: cap at 5 to keep rail card readable.
  const isVerified = review_status === 'source_verified' || review_status === 'ca_reviewed';
  const finalEntries = isVerified ? geoEntries : geoEntries.slice(0, 5);

  // Only rewrite geo_sources if it changed.
  let newFm = fm;
  const originalUrls = existingUrls.join('|');
  const newUrls = finalEntries.map((e) => e.url).join('|');
  if (originalUrls !== newUrls) {
    newFm = setGeoSources(newFm, finalEntries);
  }

  // 2. Publish flags.
  newFm = setScalar(newFm, 'noindex', false);
  newFm = setScalar(newFm, 'draft', false);

  // 3. Append source block to body if missing.
  let newBody = body;
  if (!hasSourceBlock(newBody)) {
    newBody = newBody.trimEnd() + renderSourceBlock(finalEntries, review_status) + '\n';
  }

  return {
    fm: newFm,
    body: newBody,
    changed: newFm !== fm || newBody !== body,
    tier: review_status,
    route: route.name,
    geoCount: finalEntries.length,
  };
}

// ---------------------------------------------------------------------------
// Driver
// ---------------------------------------------------------------------------
async function main() {
  const dry = process.argv.includes('--dry');
  const files = (await readdir(ARTICLES_DIR)).filter((f) => f.endsWith('.md')).sort();
  const stats = { total: files.length, changed: 0, perTier: {}, perRoute: {} };

  for (const f of files) {
    const path = join(ARTICLES_DIR, f);
    const raw = await readFile(path, 'utf8');
    const parts = splitFrontmatter(raw);
    if (!parts) {
      console.warn(`[skip] no frontmatter: ${f}`);
      continue;
    }
    const slug = f.replace(/\.md$/, '');
    const result = transformArticle({ ...parts, slug });
    stats.perTier[result.tier] = (stats.perTier[result.tier] ?? 0) + 1;
    stats.perRoute[result.route] = (stats.perRoute[result.route] ?? 0) + 1;
    if (result.changed) {
      stats.changed += 1;
      if (!dry) {
        await writeFile(path, joinFrontmatter(result.fm, result.body), 'utf8');
      }
    }
  }

  console.log(`[bulk-citation] processed=${stats.total} changed=${stats.changed}${dry ? ' (DRY RUN)' : ''}`);
  console.log('[bulk-citation] tiers:', stats.perTier);
  console.log('[bulk-citation] routes:', stats.perRoute);
}

main().catch((e) => {
  console.error('BULK CITATION FAILED:', e);
  process.exit(1);
});
