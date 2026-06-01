#!/usr/bin/env node
/**
 * sync-pipeline-output.mjs
 *
 * Pulls latest output from the research pipeline into the Astro site:
 *   - output/draft_articles/*.md  →  src/content/articles/*.md  (with hub classification)
 *   - output/canonical_qa/*.json  →  src/content/qa/*.json
 *   - output/competitor_errors.md, content_gaps.md, top_questions.md, pain_quotes.md
 *       →  public/research/  (raw reference, link-able)
 *
 * Idempotent. Safe to run on a watch loop. Logs every change.
 */

import { readFile, writeFile, mkdir, readdir, stat, copyFile } from 'node:fs/promises';
import { existsSync } from 'node:fs';
import { join, basename, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = dirname(fileURLToPath(import.meta.url));
const SITE_ROOT = join(__dirname, '..');
const PIPELINE_OUT = '/Users/charan/Desktop/fnotax_audit/complete/fno-research-pipeline/fno-research/output';

const ARTICLES_DST = join(SITE_ROOT, 'src/content/articles');
const QA_DST = join(SITE_ROOT, 'public/research/qa');
const RESEARCH_DST = join(SITE_ROOT, 'public/research');
const FORCE_SYNC = process.env.FORCE_SYNC === '1';

// --- hub classification by keyword heuristic ---
function classifyHub(text) {
  const t = text.toLowerCase();
  if (/(tax\s*audit|44ab|271b|form\s*3cd)/.test(t)) return 'fno-tax-audit';
  if (/(turnover|icai|absolute\s*profit|premium)/.test(t)) return 'fno-turnover';
  if (/(loss|carry\s*forward|set\s*off|cfl|72\b|71\b)/.test(t)) return 'fno-loss';
  if (/(itr-?3|schedule\s*bp|schedule\s*cfl|filing|return)/.test(t)) return 'itr-3';
  if (/(calculator|tool|quiz|template|spreadsheet)/.test(t)) return 'tools';
  if (/(f&o|fno|futures|options|43\(5\)|speculative|business\s*income)/.test(t)) return 'fno-tax';
  return 'general';
}

// --- frontmatter parser/writer (lightweight, no deps) ---
function normalizePipelineMarkdown(raw) {
  const hadOpeningFence = /^\s*```(?:markdown|md|yaml)?\s*\n/i.test(raw);
  let text = raw.replace(/^\uFEFF/, '');

  if (hadOpeningFence) {
    text = text.replace(/^\s*```(?:markdown|md|yaml)?\s*\n/i, '');
    // Some LLM outputs fence only the YAML block as ```yaml ... ```.
    text = text.replace(/^(---\n[\s\S]*?\n---\n?)```\s*\n?/, '$1');
    // Others fence the entire markdown article as ```markdown ... ```.
    text = text.replace(/\n```\s*$/, '\n');
  }

  return text.trimStart();
}

function parseFrontmatter(raw) {
  const m = raw.match(/^---\n([\s\S]*?)\n---\n([\s\S]*)$/);
  if (!m) return { data: {}, body: raw };
  const yaml = m[1];
  const body = m[2];
  const data = {};
  // Very small YAML parser: top-level key: value (string/list/multiline)
  const lines = yaml.split('\n');
  let currentKey = null;
  let currentList = null;
  let currentObj = null;
  for (const line of lines) {
    if (!line.trim()) continue;
    const topMatch = line.match(/^([a-z_]+):\s*(.*)$/i);
    if (topMatch && !line.startsWith('  ')) {
      currentKey = topMatch[1];
      currentList = null;
      currentObj = null;
      const val = topMatch[2].trim();
      if (val === '') {
        // list or nested object follows
        data[currentKey] = [];
        currentList = data[currentKey];
      } else if (val.startsWith('[') && val.endsWith(']')) {
        try { data[currentKey] = JSON.parse(val.replace(/'/g, '"')); } catch { data[currentKey] = val; }
      } else {
        data[currentKey] = val.replace(/^["']|["']$/g, '');
      }
    } else if (line.startsWith('  - ') && currentList) {
      const item = line.slice(4).trim();
      // q: ... a: ... pair?
      const qm = item.match(/^q:\s*(.*)$/);
      if (qm) {
        currentObj = { q: qm[1].replace(/^["']|["']$/g, ''), a: '' };
        currentList.push(currentObj);
      } else {
        currentList.push(item.replace(/^["']|["']$/g, ''));
      }
    } else if (line.startsWith('    ') && currentObj) {
      const am = line.trim().match(/^a:\s*(.*)$/);
      if (am) currentObj.a = am[1].replace(/^["']|["']$/g, '');
    }
  }
  return { data, body };
}

function stringifyFrontmatter(data, body) {
  const lines = ['---'];
  for (const [k, v] of Object.entries(data)) {
    if (v === undefined || v === null) continue;
    if (Array.isArray(v)) {
      if (v.length === 0) { lines.push(`${k}: []`); continue; }
      if (typeof v[0] === 'object') {
        lines.push(`${k}:`);
        for (const item of v) {
          lines.push(`  - q: ${JSON.stringify(item.q ?? '')}`);
          lines.push(`    a: ${JSON.stringify(item.a ?? '')}`);
        }
      } else {
        lines.push(`${k}: ${JSON.stringify(v)}`);
      }
    } else if (typeof v === 'boolean' || typeof v === 'number') {
      lines.push(`${k}: ${v}`);
    } else {
      lines.push(`${k}: ${JSON.stringify(String(v))}`);
    }
  }
  lines.push('---');
  return lines.join('\n') + '\n' + body;
}

async function ensureDir(p) {
  if (!existsSync(p)) await mkdir(p, { recursive: true });
}

async function syncArticles() {
  const src = join(PIPELINE_OUT, 'draft_articles');
  if (!existsSync(src)) return { synced: 0, skipped: 0 };
  await ensureDir(ARTICLES_DST);
  const files = (await readdir(src)).filter((f) => f.endsWith('.md'));
  let synced = 0, skipped = 0;
  for (const fname of files) {
    const srcPath = join(src, fname);
    const dstPath = join(ARTICLES_DST, fname);
    const srcStat = await stat(srcPath);
    if (!FORCE_SYNC && existsSync(dstPath)) {
      const dstStat = await stat(dstPath);
      if (dstStat.mtimeMs >= srcStat.mtimeMs) { skipped++; continue; }
    }
    const raw = normalizePipelineMarkdown(await readFile(srcPath, 'utf8'));
    const { data, body } = parseFrontmatter(raw);
    if (!data.title) {
      console.warn(`[sync] skipped ${fname}: missing title frontmatter`);
      skipped++;
      continue;
    }
    // Astro reserves `slug` — strip it (filename becomes the slug)
    delete data.slug;
    // Inject hub classification + draft flag
    if (!data.hub) data.hub = classifyHub((data.title ?? '') + ' ' + (data.primary_keyword ?? ''));
    if (data.draft === undefined) data.draft = true;
    if (!data.updated) data.updated = new Date().toISOString().slice(0, 10);
    const out = stringifyFrontmatter(data, body);
    if (existsSync(dstPath)) {
      if (!FORCE_SYNC) {
        const dstStat = await stat(dstPath);
        if (dstStat.mtimeMs >= srcStat.mtimeMs) { skipped++; continue; }
      }
      const current = await readFile(dstPath, 'utf8');
      if (current === out) { skipped++; continue; }
    }
    await writeFile(dstPath, out, 'utf8');
    synced++;
  }
  return { synced, skipped };
}

async function syncQA() {
  const src = join(PIPELINE_OUT, 'canonical_qa');
  if (!existsSync(src)) return { synced: 0 };
  await ensureDir(QA_DST);
  let synced = 0;
  // FAQ schema JSON is the canonical output
  const faqJson = join(src, 'faq_schema.json');
  if (existsSync(faqJson)) {
    await copyFile(faqJson, join(QA_DST, 'faq_schema.json'));
    synced++;
  }
  // Also copy any individual Q&A markdowns
  try {
    const files = (await readdir(src)).filter((f) => f.endsWith('.md') || f.endsWith('.json'));
    for (const f of files) {
      await copyFile(join(src, f), join(QA_DST, f));
      synced++;
    }
  } catch {}
  return { synced };
}

async function syncResearchDocs() {
  await ensureDir(RESEARCH_DST);
  const docs = [
    'competitor_errors.md',
    'content_gaps.md',
    'top_questions.md',
    'pain_quotes.md',
    'smoke_report.md',
  ];
  let synced = 0;
  for (const d of docs) {
    const srcPath = join(PIPELINE_OUT, d);
    if (existsSync(srcPath)) {
      await copyFile(srcPath, join(RESEARCH_DST, d));
      synced++;
    }
  }
  return { synced };
}

async function main() {
  const start = Date.now();
  const a = await syncArticles();
  const q = await syncQA();
  const r = await syncResearchDocs();
  const ms = Date.now() - start;
  const ts = new Date().toISOString().slice(11, 19);
  console.log(`[${ts}] sync: articles +${a.synced} (skip ${a.skipped}) | qa ${q.synced} | research ${r.synced} | ${ms}ms`);
  return a.synced + (q.synced > 0 ? 1 : 0);
}

main().catch((e) => {
  console.error('SYNC FAILED:', e);
  process.exit(1);
});
