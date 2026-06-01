#!/usr/bin/env node
/**
 * submit-indexnow.mjs
 *
 * Submits all source-verified article URLs + hub pillars + tools to the
 * IndexNow protocol (https://www.indexnow.org). Bing, Yandex, Naver and
 * (as of 2024) Microsoft-owned surfaces honour this; Google does not, but
 * Bing-indexed pages frequently get picked up by Google crawlers via
 * cross-network signals. Free, idempotent, run after every deploy.
 *
 * Key file: public/62ea413d168d4309aaca7bc511580f46.txt
 * Endpoint: https://api.indexnow.org/IndexNow
 *
 * Usage:
 *   node scripts/submit-indexnow.mjs           # submits all indexable URLs
 *   node scripts/submit-indexnow.mjs --dry     # prints URLs without submitting
 */
import { readdir, readFile } from 'node:fs/promises';
import { existsSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = dirname(fileURLToPath(import.meta.url));
const ARTICLES_DIR = join(__dirname, '..', 'src/content/articles');
const HOST = 'fnotax.com';
const KEY = '62ea413d168d4309aaca7bc511580f46';
const KEY_LOCATION = `https://${HOST}/${KEY}.txt`;
const ENDPOINT = 'https://api.indexnow.org/IndexNow';

const STATIC_URLS = [
  `https://${HOST}/`,
  `https://${HOST}/articles/`,
  `https://${HOST}/fno-tax/`,
  `https://${HOST}/fno-loss/`,
  `https://${HOST}/fno-tax-audit/`,
  `https://${HOST}/fno-turnover/`,
  `https://${HOST}/itr-3-for-traders/`,
  `https://${HOST}/tools/`,
  `https://${HOST}/tools/fno-turnover-calculator/`,
  `https://${HOST}/tools/fno-audit-checker/`,
  `https://${HOST}/tools/fno-loss-set-off-checker/`,
  `https://${HOST}/tools/itr-3-vs-itr-4-checker/`,
  `https://${HOST}/compare/cleartax-fno-tax/`,
  `https://${HOST}/compare/quicko-fno-tax/`,
  `https://${HOST}/compare/taxbuddy-fno-tax/`,
];

async function collectArticleUrls() {
  if (!existsSync(ARTICLES_DIR)) return [];
  const files = (await readdir(ARTICLES_DIR)).filter((f) => f.endsWith('.md'));
  const urls = [];
  for (const f of files) {
    const raw = await readFile(join(ARTICLES_DIR, f), 'utf8');
    if (!/^noindex:\s*false\s*$/m.test(raw)) continue;
    urls.push(`https://${HOST}/articles/${f.replace(/\.md$/, '')}/`);
  }
  return urls;
}

async function submit(urls) {
  // IndexNow accepts up to 10,000 URLs per request.
  const payload = {
    host: HOST,
    key: KEY,
    keyLocation: KEY_LOCATION,
    urlList: urls,
  };
  const res = await fetch(ENDPOINT, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json; charset=utf-8' },
    body: JSON.stringify(payload),
  });
  return { status: res.status, ok: res.ok, body: await res.text().catch(() => '') };
}

async function main() {
  const dry = process.argv.includes('--dry');
  const articleUrls = await collectArticleUrls();
  const urls = [...STATIC_URLS, ...articleUrls];

  console.log(`[indexnow] ${urls.length} URLs (${articleUrls.length} articles + ${STATIC_URLS.length} static)`);
  if (dry) {
    urls.forEach((u) => console.log(`  ${u}`));
    return;
  }

  const result = await submit(urls);
  console.log(`[indexnow] status=${result.status} ok=${result.ok}`);
  // 200 OK = accepted; 202 Accepted = accepted; 422 = invalid format;
  // 429 = too many requests; 403 = key mismatch (verify key file is reachable).
  if (!result.ok && result.body) console.log(`[indexnow] body: ${result.body.slice(0, 400)}`);
}

main().catch((e) => {
  console.error('INDEXNOW SUBMIT FAILED:', e);
  process.exit(1);
});
