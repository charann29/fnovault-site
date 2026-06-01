import { defineConfig } from 'astro/config';
import sitemap from '@astrojs/sitemap';
import { readdirSync, readFileSync, existsSync, statSync } from 'node:fs';
import { join } from 'node:path';

const SITE_URL = 'https://fnotax.com';
const articlesDir = join(process.cwd(), 'src/content/articles');

function indexableArticlePaths() {
  if (!existsSync(articlesDir)) return new Set();
  return new Set(
    readdirSync(articlesDir)
      .filter((file) => file.endsWith('.md'))
      .filter((file) => /^noindex:\s*false\s*$/m.test(readFileSync(join(articlesDir, file), 'utf8')))
      .map((file) => `/articles/${file.replace(/\.md$/, '')}/`)
  );
}

function articleLastmodMap() {
  const map = new Map();
  if (!existsSync(articlesDir)) return map;
  for (const file of readdirSync(articlesDir)) {
    if (!file.endsWith('.md')) continue;
    const raw = readFileSync(join(articlesDir, file), 'utf8');
    const updatedMatch = raw.match(/^updated:\s*['"]?(\d{4}-\d{2}-\d{2})['"]?\s*$/m);
    const lastmod = updatedMatch
      ? new Date(updatedMatch[1])
      : statSync(join(articlesDir, file)).mtime;
    map.set(`/articles/${file.replace(/\.md$/, '')}/`, lastmod);
  }
  return map;
}

const indexableArticles = indexableArticlePaths();
const lastmodByPath = articleLastmodMap();
const buildDate = new Date();

// https://astro.build/config
export default defineConfig({
  site: SITE_URL,
  trailingSlash: 'always',
  build: {
    format: 'directory',
  },
  integrations: [sitemap({
    filter: (page) => {
      const path = new URL(page).pathname;
      if (path.startsWith('/articles/') && path !== '/articles/') return indexableArticles.has(path);
      return true;
    },
    serialize: (item) => {
      const path = new URL(item.url).pathname;
      const lastmod = lastmodByPath.get(path) ?? buildDate;
      const priority = path === '/' ? 1.0
        : path.match(/^\/(fno-tax|fno-loss|fno-tax-audit|fno-turnover|itr-3-for-traders)\/$/) ? 0.9
        : path.startsWith('/tools/') ? 0.8
        : path.startsWith('/articles/') ? 0.7
        : 0.6;
      const changefreq = path === '/' ? 'daily'
        : path.match(/^\/(fno-tax|fno-loss|fno-tax-audit|fno-turnover|itr-3-for-traders)\/$/) ? 'weekly'
        : 'monthly';
      return {
        url: item.url,
        lastmod: lastmod.toISOString(),
        changefreq,
        priority,
      };
    },
  })],
});
