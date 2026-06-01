# FnOTax India — Astro site

The launch website for FnOTax India. Built with Astro 4 (static site).

## Architecture

Mirrors `SEO_CONTENT_PLAN.md` in the research pipeline:

```
/                                  # homepage
/fno-tax/                          # pillar
/fno-loss/                         # hub
/fno-tax-audit/                    # hub
/fno-turnover/                     # hub
/itr-3-for-traders/                # hub
/tools/                            # tools index
/tools/fno-turnover-calculator/    # tool
/tools/fno-audit-checker/          # tool
/tools/fno-loss-set-off-checker/   # tool
/tools/itr-3-vs-itr-4-checker/     # tool
/compare/cleartax-fno-tax/         # comparison
/compare/quicko-fno-tax/           # comparison
/compare/taxbuddy-fno-tax/         # comparison
```

## Schema

Every page emits structured data via `BaseLayout.astro`:

- `Organization` schema (site-wide)
- `Article` / `CollectionPage` / `WebApplication` per page type
- `BreadcrumbList` via `Breadcrumbs.astro`
- `FAQPage` via `FAQ.astro` on hub/tool pages

## Internal linking model

- Every spoke article → its hub + the pillar
- Every spoke → at least 2 sibling spokes
- Every audit page → turnover calculator
- Every loss page → set-off checker + due-date page
- Every ITR page → form checker + audit checker
- Comparison pages → pillar + relevant tool

## Develop

```bash
npm install
npm run dev          # http://localhost:4321
npm run build        # static output → dist/
npm run preview      # serve dist/ locally
```

## Add a new article

1. Create `src/pages/<hub>/<slug>/index.astro`
2. Import `BaseLayout`, `Breadcrumbs`, `FAQ` as needed
3. Pass `schema` prop with the appropriate JSON-LD object
4. Always set `ay` and `updated` props for freshness signals

## Where content comes from

`/Users/charan/Desktop/fnotax_audit/complete/fno-research-pipeline/fno-research/output/`:

- `draft_articles/*.md` → fill hub spoke pages
- `canonical_qa/canonical_qa.md` → fill `FAQ` components
- `competitor_errors.md` → fill comparison pages
- `pain_quotes.md` → headlines and lede copy
- `content_gaps.md` → article publishing roadmap

## TODO

- Calculator UI (vanilla JS or Astro island) on each tool page
- Plug in real draft articles to hub spoke cards
- Per-URL teardown data in comparison pages
- Sitemap submission to Google Search Console / Bing Webmaster Tools
- Real publishing domain + CDN (Cloudflare Pages / Netlify / Vercel)
