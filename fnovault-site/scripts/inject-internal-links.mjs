#!/usr/bin/env node
/**
 * inject-internal-links.mjs
 *
 * Two-pass internal linking:
 *   1. Hub-spoke pass: every source-verified article links to its hub pillar
 *      via canonical anchor text (top of body, contextual).
 *   2. Spoke-spoke pass: each article links to up to 6 other source-verified
 *      articles via primary_keyword, secondary_keywords, or alt_titles —
 *      whichever matches first inside body prose.
 *
 * Constraints:
 *   - Max 8 internal links per article (avoids over-optimisation signal).
 *   - Skip headings, code fences, frontmatter, existing links.
 *   - One link per target per article.
 *   - Source-verified articles only act as link targets.
 *   - Hub links emitted only if the article doesn't already mention the hub URL.
 */
import { readFile, writeFile, readdir } from 'node:fs/promises';
import { existsSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = dirname(fileURLToPath(import.meta.url));
const ARTICLES_DIR = join(__dirname, '..', 'src/content/articles');

const HUB_PILLARS = {
  'fno-tax': { url: '/fno-tax/', anchors: ['F&O taxation', 'F&O tax rules', 'F&O income tax'] },
  'fno-loss': { url: '/fno-loss/', anchors: ['F&O loss set-off', 'F&O loss carry-forward', 'F&O loss rules'] },
  'fno-tax-audit': { url: '/fno-tax-audit/', anchors: ['F&O tax audit', 'tax audit for F&O', 'Section 44AB audit'] },
  'fno-turnover': { url: '/fno-turnover/', anchors: ['F&O turnover', 'F&O turnover calculation', 'options turnover'] },
  'itr-3': { url: '/itr-3-for-traders/', anchors: ['ITR-3 for traders', 'ITR-3 filing', 'ITR-3'] },
};

const MAX_LINKS_PER_ARTICLE = 8;
const MAX_SPOKE_LINKS = 6;

function parseFrontmatter(raw) {
  const m = raw.match(/^---\n([\s\S]*?)\n---\n([\s\S]*)$/);
  if (!m) return { fmRaw: '', body: raw, data: {} };
  const yaml = m[1];
  const body = m[2];
  const data = {};
  const grab = (key) => {
    const r = new RegExp(`^${key}:\\s*"?([^"\\n]+)"?`, 'm');
    const mm = yaml.match(r);
    return mm ? mm[1].trim().replace(/^["']|["']$/g, '') : null;
  };
  data.title = grab('title');
  data.primary_keyword = grab('primary_keyword');
  data.review_status = grab('review_status');
  data.hub = grab('hub');

  const arrMatch = (key) => {
    const r = new RegExp(`^${key}:\\s*\\[([^\\]]+)\\]`, 'm');
    const mm = yaml.match(r);
    if (!mm) return [];
    return mm[1]
      .split(',')
      .map((s) => s.trim().replace(/^["']|["']$/g, ''))
      .filter(Boolean);
  };
  data.secondary_keywords = arrMatch('secondary_keywords');
  data.alt_titles = arrMatch('alt_titles');

  return { fmRaw: m[1], body, data, full: raw };
}

function escapeRegex(s) {
  return s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
}

function lineIsInsideCodeFence(line, state) {
  if (/^```/.test(line.trim())) {
    state.inCodeFence = !state.inCodeFence;
    return true;
  }
  return state.inCodeFence;
}

function isVerifiedTarget(article) {
  return article.data.review_status === 'source_verified' || article.data.review_status === 'ca_reviewed';
}

function hasLinkToUrl(body, url) {
  return body.includes(`](${url})`);
}

/**
 * Try to inject ONE link for `anchor -> url` into body.
 * Returns updated body, or null if no safe injection point found.
 */
function tryInjectLink(body, anchor, url) {
  if (!anchor || anchor.length < 4) return null;
  if (/[\[\]()]/.test(anchor)) return null;
  if (hasLinkToUrl(body, url)) return null;

  const re = new RegExp(
    `(^|[^\\[\\w])(${escapeRegex(anchor)})(?=[^\\w\\]]|$)`,
    'i'
  );

  const lines = body.split('\n');
  const state = { inCodeFence: false };
  for (let i = 0; i < lines.length; i++) {
    const line = lines[i];
    if (lineIsInsideCodeFence(line, state)) continue;
    if (/^#{1,6}\s/.test(line)) continue;
    // Skip lines that are dominantly a link (more than one link already there)
    const existingLinks = (line.match(/\]\(/g) || []).length;
    if (existingLinks >= 2) continue;
    // Skip frontmatter-style lines (defensive)
    if (/^\s*[a-z_]+:\s/.test(line)) continue;
    if (line.length < anchor.length + 5) continue;

    const m = re.exec(line);
    if (!m) continue;

    // Ensure not inside an existing [..](..) link
    const before = line.slice(0, m.index + m[1].length);
    const opens = (before.match(/\[/g) || []).length;
    const closes = (before.match(/\]/g) || []).length;
    if (opens > closes) continue;

    const link = `[${m[2]}](${url})`;
    lines[i] =
      line.slice(0, m.index + m[1].length) +
      link +
      line.slice(m.index + m[1].length + m[2].length);
    return lines.join('\n');
  }
  return null;
}

async function main() {
  if (!existsSync(ARTICLES_DIR)) {
    console.log('No articles dir yet.');
    return;
  }
  const files = (await readdir(ARTICLES_DIR)).filter((f) => f.endsWith('.md'));
  if (files.length < 2) {
    console.log(`[link-injector] Only ${files.length} article(s); skipping.`);
    return;
  }

  const articles = [];
  for (const f of files) {
    const raw = await readFile(join(ARTICLES_DIR, f), 'utf8');
    const parsed = parseFrontmatter(raw);
    const slug = f.replace(/\.md$/, '');
    articles.push({ slug, file: f, raw, ...parsed });
  }

  const linkTargets = articles.filter(isVerifiedTarget);

  let totalHubLinks = 0;
  let totalSpokeLinks = 0;
  let articlesUpdated = 0;

  for (const article of articles) {
    if (!isVerifiedTarget(article)) continue;
    let body = article.body;
    let linksInThisArticle = 0;

    // --- Pass 1: hub-spoke link ---
    const hubKey = article.data.hub;
    const hub = hubKey && HUB_PILLARS[hubKey];
    if (hub) {
      for (const anchor of hub.anchors) {
        if (linksInThisArticle >= MAX_LINKS_PER_ARTICLE) break;
        const updated = tryInjectLink(body, anchor, hub.url);
        if (updated) {
          body = updated;
          linksInThisArticle++;
          totalHubLinks++;
          break; // one hub link per article
        }
      }
    }

    // Also link to one OTHER hub pillar if a different cluster keyword appears.
    for (const [otherKey, otherHub] of Object.entries(HUB_PILLARS)) {
      if (linksInThisArticle >= MAX_LINKS_PER_ARTICLE) break;
      if (otherKey === hubKey) continue;
      if (hasLinkToUrl(body, otherHub.url)) continue;
      for (const anchor of otherHub.anchors) {
        const updated = tryInjectLink(body, anchor, otherHub.url);
        if (updated) {
          body = updated;
          linksInThisArticle++;
          totalHubLinks++;
          break;
        }
      }
    }

    // --- Pass 2: spoke-spoke links ---
    const usedTargets = new Set();
    let spokeLinks = 0;
    for (const target of linkTargets) {
      if (spokeLinks >= MAX_SPOKE_LINKS) break;
      if (linksInThisArticle >= MAX_LINKS_PER_ARTICLE) break;
      if (target.slug === article.slug) continue;
      if (usedTargets.has(target.slug)) continue;
      const targetUrl = `/articles/${target.slug}/`;
      if (hasLinkToUrl(body, targetUrl)) {
        usedTargets.add(target.slug);
        continue;
      }

      const candidates = [
        target.data.primary_keyword,
        ...(target.data.alt_titles ?? []),
        ...(target.data.secondary_keywords ?? []),
      ].filter(Boolean);

      for (const anchor of candidates) {
        const updated = tryInjectLink(body, anchor, targetUrl);
        if (updated) {
          body = updated;
          usedTargets.add(target.slug);
          spokeLinks++;
          linksInThisArticle++;
          totalSpokeLinks++;
          break;
        }
      }
    }

    if (linksInThisArticle > 0) {
      const newRaw = `---\n${article.fmRaw}\n---\n${body}`;
      if (newRaw !== article.raw) {
        await writeFile(join(ARTICLES_DIR, article.file), newRaw, 'utf8');
        articlesUpdated++;
      }
    }
  }

  console.log(
    `[link-injector] ${articles.length} scanned, ${articlesUpdated} updated, ${totalHubLinks} hub links + ${totalSpokeLinks} spoke links = ${totalHubLinks + totalSpokeLinks} total`
  );
}

main().catch((e) => {
  console.error('LINK INJECTOR FAILED:', e);
  process.exit(1);
});
