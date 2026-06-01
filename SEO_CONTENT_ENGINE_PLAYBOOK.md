# The Generic SEO-Native Content Engine Playbook

A reusable, technical, end-to-end playbook for building a source-verified, AI-assisted, programmatic SEO site in any niche. Distilled from a real F&O tax build, generalized so the same prompt structure can be reused for finance, legal, medical, devtools, B2B SaaS, local services, or any high-stakes informational niche.

Use this as a master spec. Each phase has inputs, outputs, tools, prompts, and quality gates.

---

## PHASE -1 — Save This Playbook First (Meta-Step)

Before doing anything else, materialize the playbook as a file in the repo.

- Create `PLAYBOOK.md` (or `SEO_CONTENT_ENGINE_PLAYBOOK.md`) at the repo root.
- Commit it before Phase 1. This is your contract.
- Every phase output that is a document (BRAND.md, AUDIENCE.md, etc.) goes in the repo as a markdown file, not in a Notion/Doc/Slack message.
- Markdown-first discipline:
  - Files are diffable.
  - Files are greppable.
  - Files are LLM-ingestible (paste the whole file into context).
  - Files survive tool churn.
- Every contributor (human or AI) reads from these files. No tribal knowledge.
- Re-read this playbook at the start of every new phase. The playbook is the source of truth, not memory.

**Quality gate:** `PLAYBOOK.md`, `BRAND.md`, `AUDIENCE.md`, `SCOPE.md`, `SOURCES.md`, `IA.md`, `DESIGN.md` all exist as committed files before any content work begins.

---

## PHASE 0 — Foundational Principles

Non-negotiable across every niche. Internalize before any work.

- **Corpus is demand, not truth.** Scraped/aggregated content tells you what users ask. It never tells you what is correct.
- **Only primary sources can support claims.** Government, regulator, vendor docs, original research, official APIs, court rulings, peer-reviewed studies.
- **Drafts are not routable.** A draft must be physically incapable of being indexed.
- **Trust signals must be real.** No fake reviewers, no fake credentials, no false schema.
- **Brand boundary is enforced in CI.** Internal names never leak to production.
- **Tools must be verified in a real browser.** Static HTML inspection is insufficient.
- **String scans run on the built artifact, not the source.** Source can lie; `dist/` cannot.
- **Every published page must pass every gate.** No exceptions for "we'll fix it later."
- **Niche depth beats breadth.** 100 verified pages outrank 1000 unverified ones.
- **Long-tail before head terms.** Backlinks come from being useful first.
- **Optimize for both SEO and GEO.** Google still drives volume; AI answer engines drive intent. Both need to cite you.

---

## PHASE 1 — Niche Definition and Boundary

**Goal:** Lock the product, audience, scope, and what you will refuse to do.

**Activities:**
- Write a one-sentence product definition: who, what problem, what outcome.
- Define the audience persona: their job, their confusion, their search behavior, their failure modes.
- Define non-goals explicitly. What you are NOT.
- Separate the internal codename from the public brand. The codename can stay in folder names; the brand is what the world sees.
- Define forbidden language: competitor names you can't claim parity with, reviewer titles you don't have, certifications you lack.
- Define the legal/compliance posture: educational, advisory, regulated, etc.

**Outputs:**
- `BRAND.md`: public name, voice, forbidden terms, legal disclaimers.
- `AUDIENCE.md`: persona, intents, failure modes.
- `SCOPE.md`: in-scope topics, out-of-scope topics, non-goals.

**Quality gate:** A new contributor can reject an out-of-scope article using only these three files.

---

## PHASE 2 — Demand Discovery (Corpus Building)

**Goal:** Build a structured corpus of real user demand.

**Tools and APIs:**
- **SERP API** (SerpAPI, DataForSEO, ScaleSerp, Serper.dev, BrightData): pulls live Google SERPs for seed queries. Captures top 20 organic, People Also Ask, related searches, autocomplete, SERP features (featured snippet, knowledge panel, AI Overview presence, video carousel, sitelinks). Cache aggressively; SERP calls are the expensive line item.
- **Keyword API** (Ahrefs, Semrush, DataForSEO Keywords, Keywords Everywhere): volume, KD, CPC, parent topic, intent.
- **Autocomplete scrapers**: Google Suggest, YouTube Suggest, Bing, Amazon. Alphabet expansion (`{seed} a..z`), question modifiers (`how/what/why/when/can/should`), comparison modifiers (`vs/or/alternative`), commercial modifiers (`best/top/review/price`).
- **Forum/community scrapers**: Reddit (Pushshift/API), Quora, Stack Exchange, Discord public servers, Hacker News, niche forums. Real user language is gold.
- **Competitor crawl**: `sitemap.xml` of top 5 ranking competitors. Extract URLs, H1s, meta.
- **Support ticket mining**: own helpdesk, GitHub issues, support emails. Highest-signal demand.
- **YouTube transcript scraping**: long-tail in titles and timestamps.
- **AI Overview / Perplexity / ChatGPT capture**: query AI engines for your seeds, log which sources they cite. This is the GEO ground truth.

**LLM roles:**
- **Gemini**: bulk classification, clustering, intent labeling, deduplication, bulk migration. Preferred for corpus work because of 1M+ token context, cheap per-token cost, strong multilingual.
- **Claude / GPT**: high-stakes synthesis, source verification, drafting, schema generation. Quality over volume.
- **Embedding model** (OpenAI `text-embedding-3-large`, Voyage, Cohere, Gemini embeddings): cluster queries semantically. Store in SQLite + `sqlite-vec` or pgvector.

**Activities:**
- Generate 50-200 seed queries from the persona.
- For each seed: SERP top 20, PAA, related, autocomplete. Store raw JSON.
- Scrape competitor sitemaps.
- Mine forums for the same seeds.
- Alphabet/question/comparison/commercial expansion on autocomplete.
- Capture AI Overview citations for each seed.
- Embed every query. Cluster with HDBSCAN or k-means. Aim for 50-200 clusters.
- Label each cluster with Gemini: intent, parent topic, user pain, expected answer format.

**Outputs:**
- `corpus/raw/`: raw SERP, autocomplete, forum, AI-engine JSON.
- `corpus/queries.jsonl`: query, source, volume, KD, intent, cluster_id.
- `corpus/clusters.jsonl`: cluster_id, label, representative queries, suggested page type.
- `corpus/competitors.jsonl`: URL inventory with H1, meta, word count, schema types.
- `corpus/ai-citations.jsonl`: which domains AI engines cite for each query.

**Quality gate:** Every cluster has at least 5 queries, a named intent, a proposed page type, and AI-engine citation data.

---

## PHASE 3 — Content Gap Analysis

**Goal:** Find where demand exists and supply is weak.

**Activities:**
- For each cluster: supply score (competitor URL count, avg word count, avg DA, SERP feature saturation).
- For each cluster: demand score (total monthly volume, query diversity, forum mention count, recency).
- Gap score: `demand / supply`. High = opportunity.
- Classify the gap type:
  - **Missing content**: nobody covers it.
  - **Shallow content**: everyone covers it badly.
  - **Outdated content**: top results are 3+ years old in a changing field.
  - **Wrong format**: users want a tool, competitors offer essays.
  - **Wrong angle**: users ask a sub-question, competitors answer the parent.
  - **Trust gap**: top results lack sources, you can add them.
  - **GEO gap**: AI engines cite weak sources; you can become the cited source.
- Define the winning page archetype per cluster: pillar, long-tail Q&A, calculator, checker, comparison, glossary, directory, dataset.

**Outputs:**
- `gap-analysis.jsonl`: one row per cluster with demand, supply, gap, page type, win angle, priority, GEO opportunity score.
- `content-plan.md`: ranked pages to build, grouped by pillar.

**Quality gate:** Every planned page has a named gap type and a one-sentence "why we win" angle.

---

## PHASE 4 — Source Verification Schema

**Goal:** Define what "true" means in your niche before writing anything.

**Activities:**
- Enumerate primary source categories:
  - Finance/tax: statutes, regulator circulars, official forms, guidance notes.
  - Medical: peer-reviewed journals, regulator labels, official guidelines.
  - Legal: statutes, case law, official rules.
  - DevTools: official docs, RFCs, source code, release notes.
  - Local services: official licensing boards, registries.
- Define source tiers: tier 1 (canonical), tier 2 (supporting), tier 3 (context only).
- Citation density rules: minimum N tier-1 in body, M in JSON-LD `citation`.
- Source freshness: tier-1 older than X years requires revalidation.
- Schema honesty: when can you claim `MedicalScholarlyArticle`, `reviewedBy`, `factCheckedBy`. If you don't have the human, you don't get the schema.
- The "remove or replace" rule: any claim without a tier-1 source is removed or rewritten as a question.

**Outputs:**
- `SOURCES.md`: tier definitions, allowed domains, density rules.
- `schema-rules.md`: which schemas you may use, with required evidence.
- `verification-checklist.md`: per-article checklist.

**Quality gate:** A reviewer can mark `source_verified=true|false` in under 5 minutes using only the checklist.

---

## PHASE 5 — Information Architecture and Schema-Driven Internal Linking

**Goal:** Design the site so authority flows from pillars to long-tail, tools convert intent, and internal links are generated from structured data (not hand-written).

**Activities:**
- Map clusters to pillars. 5-15 pillars max.
- Under each pillar, place long-tail articles as supporting content.
- Place tools at decision points where users need to compute or check.
- Place comparison pages at commercial-intent decision points.
- Place glossary entries at definitional intent.
- URL taxonomy: `/{pillar}/`, `/articles/{slug}/`, `/tools/{tool}/`, `/compare/{a}-vs-{b}/`, `/glossary/{term}/`.

**Schema-driven internal linking (the key idea):**
- Internal links are not hand-written in article bodies. They are generated from frontmatter relationships.
- Every article frontmatter declares: `pillar`, `cluster_id`, `related_articles[]`, `related_tools[]`, `glossary_terms[]`, `supersedes` (for content that replaces older articles), `superseded_by`.
- A build-time script reads frontmatter and:
  - Generates "Related articles" sections.
  - Generates pillar pages from articles tagged with that pillar.
  - Generates "Used in" backlinks on tools and glossary terms.
  - Generates breadcrumbs from URL taxonomy.
  - Generates `relatedLink` and `mentions` JSON-LD from the same frontmatter.
- Glossary auto-linking: any glossary term appearing in an article body is auto-linked on first mention via a build-time DOM transform.
- Orphan detection: CI fails if any published page has < 3 internal links in or < 3 out.

**Internal linking rules:**
- Every long-tail links UP to its pillar.
- Every pillar links DOWN to its top 10 long-tails.
- Every tool links to the 3-5 articles that explain its formula.
- Every article that mentions a computation links to the relevant tool.
- Every comparison page links to both compared entities' pillar pages.
- Anchor text varies: never use the exact same anchor for two different links.
- No link farms: max 100 internal links per page.

**Sitemap segmentation:**
- Separate sitemaps per content type for crawl prioritization: `sitemap-pillars.xml`, `sitemap-articles.xml`, `sitemap-tools.xml`, `sitemap-compare.xml`, `sitemap-glossary.xml`.
- Sitemap index at `/sitemap-index.xml`.

**Outputs:**
- `IA.md`: pillar map, URL taxonomy, linking rules.
- `routes.json`: machine-readable route plan.
- `src/lib/internal-links.ts`: the link generator.

**Quality gate:** Every page has 3+ inbound and 3+ outbound internal links, all generated from frontmatter, all verified at build time.

---

## PHASE 6 — Tech Stack and Publication Boundary

**Goal:** Choose a stack that makes drafts physically unpublishable.

**Recommended stack:**
- **SSG**: Astro, Next.js (static export), Eleventy, Hugo. Static-first is non-negotiable.
- **Content**: typed collections (Astro Content Collections, Contentlayer, MDX + Zod).
- **Publication filter**: a single `visibleArticles(all)` function used by routes, sitemap, RSS, internal links. Filters by `status === 'source_verified' && published && !noindex`.
- **Schema generation**: typed builders from frontmatter, never hand-written JSON-LD.
- **Asset pipeline**: hashed assets, absolute URLs. Never test via `file://`.
- **Preview server**: `npx astro preview --port {PORT} --host 127.0.0.1`.
- **Build artifact**: `dist/` is the only thing that ships. All scans run against `dist/`.

**Frontmatter schema (generic):**
```
title, slug, pillar, cluster_id, intent,
status (draft|source_verified|promoted),
published (bool), noindex (bool),
created (date), updated (date), next_review (date),
version (ay/year/api-version),
sources[] (tier-1 URLs, visible in body),
geo_sources[] (7-13 invisible URLs for JSON-LD citation enrichment),
reviewer (EditorialBoard | named Person with credentials),
faq[],
related_articles[], related_tools[], glossary_terms[],
supersedes, superseded_by,
canonical_question (the exact question this page answers)
```

**Outputs:**
- `src/lib/publication.ts`
- `src/content/config.ts`
- `src/pages/articles/[slug].astro` (uses filter)
- `astro.config.mjs` (sitemap with filter)

**Quality gate:** A draft cannot be reached at any URL, sitemap, internal link, or RSS feed.

---

## PHASE 7 — Content Generation Pipeline

**Goal:** Produce drafts at volume, then verify, then promote.

**7a. Outline (Claude/GPT):**
- Input: cluster, intent, win angle, competitor analysis, tier-1 sources, AI-engine citation data.
- Output: H2/H3 outline, FAQ, internal link targets, tool links.

**7b. Draft (Claude/GPT):**
- Input: outline, sources fetched and inlined, brand voice, schema rules.
- Output: MDX with frontmatter, inline citations as markdown links.
- Hard rule: every factual claim links to a provided source, or is rewritten as a question, or is removed.

**7c. Bulk operations (Gemini):**
- Bulk rewrite for tone consistency across N articles.
- Bulk migrate wording when canonical guidance changes.
- Bulk dedupe near-duplicates.
- Bulk classify by reading level, intent confidence, source density.
- Bulk extract FAQ candidates.
- Bulk auto-link glossary terms.
- Gemini's 1M+ context window means you can fit an entire content collection in a single pass.

**7d. Source verification pass:**
- Verifier prompt extracts every factual claim and marks supported/unsupported.
- Articles with unsupported claims go back to draft.

**7e. Schema generation:**
- Generate JSON-LD from frontmatter. Never hand-write.
- Validate against schema.org with a linter.
- Refuse to emit `reviewedBy`, `ca_reviewed`, `factCheckedBy` unless a real reviewer is in frontmatter.

**7f. Promotion:**
- Move from `source_verified` → `promoted` only after human review.
- Promotion triggers inclusion in pillar pages, homepage, high-priority internal links.

**Quality gate:** No publish without source verification + schema validation + human promotion.

---

## PHASE 8 — Tool and Calculator Pipeline

**Goal:** Build interactive tools that capture commercial intent and earn backlinks.

**Rules:**
- Static HTML + inline vanilla JS. No frameworks, no backends, no input analytics.
- Every tool has:
  - Labeled inputs with units.
  - **Visible action button** (even if computation is live; users need a target).
  - Live recalculation on `input` events.
  - `aria-live="polite"` on result region.
  - Scoped DOM queries (`form.querySelector`), not brittle `form.elements[name]`.
  - `event.preventDefault()` on submit (no reload).
  - Number parsing handling commas, empty, negative, NaN.
  - "How it works" section with the formula and source.
  - Links to related articles.
  - FAQ.
  - JSON-LD `WebApplication`.
- Privacy claim: "Runs in your browser. Nothing is uploaded." Make it true.

**Generic tool template:**
```html
<form data-tool>
  <label>Input A <input name="a" inputmode="decimal" /></label>
  <label>Input B <input name="b" inputmode="decimal" /></label>
  <button type="submit">Calculate</button>
  <output data-result aria-live="polite">Result: 0</output>
</form>
<script is:inline>
  const form = document.querySelector('[data-tool]');
  if (form) {
    const a = form.querySelector('[name="a"]');
    const b = form.querySelector('[name="b"]');
    const out = form.querySelector('[data-result]');
    const read = (el) => {
      const v = Number.parseFloat(el.value.replace(/,/g, ''));
      return Number.isFinite(v) ? Math.max(v, 0) : 0;
    };
    const update = () => { out.textContent = `Result: ${read(a) + read(b)}`; };
    form.addEventListener('input', update);
    form.addEventListener('submit', (e) => { e.preventDefault(); update(); });
    update();
  }
</script>
```

**Quality gate:** Every tool is browser-verified with at least 3 input scenarios and 0 console errors.

---

## PHASE 9 — Comparison and Commercial Pages

**Goal:** Capture bottom-funnel intent without unverifiable claims.

**Rules:**
- Only verifiable claims (pricing from public pages, features from public docs).
- Date-stamp every claim.
- No quality judgments ("better", "worse") without evidence.
- No fake testimonials.
- Link to competitor's own page for their claims.
- Neutral language; "best for {use case}" segmentation only.

**Quality gate:** A competitor's lawyer finds nothing actionable.

---

## PHASE 10 — Trust and Authority Layer (E-E-A-T)

**Goal:** Make the site credible to humans, search engines, regulators, and AI engines.

**Required pages:**
- `/about/`: who runs this, why, credentials.
- `/about/editorial/`: editorial board, review process, correction policy.
- `/methodology/`: how content is researched, sourced, verified, updated.
- `/contact/`: real emails, response time commitment.
- `/privacy/`: GDPR/CCPA-compliant.
- `/terms/`: enforceable.
- `/disclaimer/`: scope of advice, jurisdictional limits, professional-advice carve-out.
- `/corrections/`: log with dates.

**Required infrastructure:**
- Real email addresses on a real domain, registered before launch.
- `Organization` JSON-LD sitewide.
- `Person` JSON-LD for any named author with real credentials.
- `sameAs` links to LinkedIn, professional registries.
- Author bios with verifiable credentials.

**Quality gate:** A skeptical user verifies the operator's identity in under 60 seconds.

---

## PHASE 11 — Design System

- Constrained palette. Mono + grays is a defensible default for trust niches.
- Two fonts: serif for body (readability), sans for UI (clarity).
- Type scale, spacing scale, border rules.
- One CTA style used everywhere.
- Callout styles: info, warning, success, danger.
- Table styles for comparison and data.
- Mobile-first breakpoints.
- No content animations; only interactive feedback.
- WCAG AA minimum, AAA for body text.

**Outputs:** `DESIGN.md`, `src/styles/`.

**Quality gate:** Every page uses only design tokens.

---

## PHASE 12 — Build and Preview

- `npm run build` produces `dist/`.
- Build is deterministic.
- Preview locally over HTTP (never `file://`).
- CI runs build on every PR; failure blocks merge.

**Quality gate:** Build green, preview serves, all pages return 200.

---

## PHASE 13 — Browser QA Layer (Detailed)

**Goal:** Verify behavior, not just markup. Catch what static analysis misses.

**Tools:**
- Headless browser CLI (Playwright, Puppeteer, or a wrapper).
- Lighthouse CI for performance budgets.
- axe-core for accessibility.
- Pa11y for additional a11y coverage.
- Broken-link-checker (`linkinator`, `lychee`).

**QA matrix per page type:**

**Articles:**
- H1 present and matches frontmatter title.
- Meta description present, 150-160 chars.
- Canonical URL correct.
- JSON-LD present, validates against schema.org.
- All internal links return 200.
- All external links return 200, `target=_blank rel=noopener` on outbound.
- All images have alt text, lazy-load, correct dimensions.
- FAQ schema validates in Google Rich Results Test.
- No console errors.
- No layout shift (CLS < 0.1).

**Tools/Calculators:**
- Navigate to page.
- Fill every input with realistic values.
- Click every action button.
- Toggle every checkbox/radio.
- Press Enter in forms (verify no reload).
- Check console for errors.
- Check network for failed requests.
- Verify output equals expected computation (parametric test cases).
- Test mobile viewport (375px wide).
- Test keyboard navigation (Tab through every input, Enter submits).
- Test with screen reader semantics (`aria-live` announces result).

**Comparison pages:**
- All competitor links work.
- All claims have date stamps.
- No empty cells in comparison table.

**Trust pages:**
- All emails resolve (MX records exist).
- All `sameAs` links work.
- Editorial board photos load.

**QA automation:**
- Per-page assertion file: `qa/articles/{slug}.test.ts` declares expected H1, sources, tools, etc.
- Per-tool assertion file: `qa/tools/{tool}.test.ts` declares input/output pairs.
- CI runs Playwright across all assertion files.
- Failure blocks merge.

**Quality gate:** Zero console errors. Zero broken links. Zero schema warnings. Zero a11y violations. All tool assertions pass.

---

## PHASE 14 — String Scans on Built Artifact

Run every scan against `dist/`, not `src/`.

**Scan categories:**
- **Brand leaks**: internal codenames, old brand names, "vault", "internal", "private".
- **Draft language**: "TODO", "FIXME", "coming soon", "backlog", "draft", "WIP", "placeholder", "lorem".
- **Fake authority**: names not on editorial board, fake credentials, `ca_reviewed` without a CA.
- **Forbidden paths**: `/research/`, `/internal/`, `/admin/`, `/draft/`.
- **Stale guidance**: old regulation versions, deprecated API versions, outdated year references.
- **Competitor claims**: any unverifiable comparison statement.
- **PII**: emails, phones, internal Slack/Discord IDs.
- **Secrets**: API key regex (AWS, GCP, OpenAI, Stripe).

**Quality gate:** Every scan returns zero matches.

---

## PHASE 15 — Performance and Core Web Vitals

**Targets:**
- LCP < 2.5s on mobile 4G.
- INP < 200ms.
- CLS < 0.1.
- Total page weight < 200KB for content pages.
- Zero render-blocking JS on content pages.

**Activities:**
- Inline critical CSS.
- Preload fonts with `font-display: swap`.
- `<picture>` with AVIF/WebP, sized correctly.
- Lazy-load below-fold images.
- No client JS on pure content pages.
- Tool pages use inline vanilla JS only.
- Lighthouse CI with budgets; regression fails build.

**Quality gate:** Lighthouse mobile >= 95 on a representative sample.

---

## PHASE 16 — Schema and Structured Data

**Per page type:**
- Articles: `Article` or `BlogPosting` with `author`, `datePublished`, `dateModified`, `citation[]`, `mentions[]`, `about[]`.
- FAQs: `FAQPage` with real Q&A from the article.
- Tools: `WebApplication` with `applicationCategory`, `offers` (price 0 if free).
- Comparisons: `Article` with `mentions[]` for each compared entity.
- Glossary: `DefinedTerm` within `DefinedTermSet`.
- HowTo: `HowTo` with steps.
- Organization (sitewide): `Organization` with `sameAs`, `contactPoint`.
- Breadcrumbs: `BreadcrumbList` from URL taxonomy.

**Schema-driven internal linking via JSON-LD:**
- `Article.mentions[]` cross-references other entities (tools, glossary terms, organizations).
- `Article.citation[]` includes both visible body sources AND `geo_sources` (hidden tier-1 URLs for GEO).
- `Article.about[]` declares the primary topic as a `Thing` or `DefinedTerm`, reinforcing topical authority.
- `WebApplication.featureList[]` declares tool capabilities, helps AI engines summarize tools.
- `BreadcrumbList` establishes hierarchy for both Google and AI engines.

**Rules:**
- Generate from frontmatter; never hand-write.
- Validate every page in CI.
- Never use schema you can't substantiate.

**Quality gate:** Google Rich Results Test passes on every page type.

---

## PHASE 17 — GEO (Generative Engine Optimization)

**Goal:** Get cited by AI answer engines (Google AI Overview, ChatGPT, Perplexity, Claude, Gemini, Copilot, Brave Summarizer).

**Why GEO matters:**
- AI engines are the new SERP for high-intent informational queries.
- Citations from AI engines drive qualified traffic.
- Being cited establishes authority faster than backlinks.
- GEO optimization is mostly orthogonal to SEO; both can be done together.

**GEO tactics:**

**Content structure for AI extraction:**
- **Lead with the answer.** First paragraph answers the canonical question in 2-3 sentences. AI engines extract the first cohesive answer.
- **Use the canonical question as an H2.** Match how users phrase it, not how experts phrase it.
- **One claim per sentence.** AI engines extract sentences, not paragraphs.
- **Define terms inline on first use.** AI engines may extract a definition standalone.
- **Use numbered lists for procedures.** AI engines preserve list structure.
- **Use tables for comparisons.** AI engines extract tabular data well.
- **Date-stamp every claim.** AI engines prefer recent sources.
- **Cite sources inline.** AI engines follow citation links to verify.

**Content patterns AI engines reward:**
- **Definitive answers**: "The answer is X" beats "It depends on many factors."
- **Specific numbers**: "₹10 crore threshold" beats "a large amount."
- **Named entities**: "Section 44AB of the Income Tax Act" beats "the relevant section."
- **Direct quotes from sources**: AI engines prefer cite-able exact language.
- **FAQ schema with conversational Q&A**: matches how users prompt AI engines.
- **HowTo schema for procedures**: directly consumed by AI engines.

**GEO-specific frontmatter:**
- `canonical_question`: the exact question this page answers, phrased as a user would.
- `tldr`: 2-3 sentence summary at the top, optimized for AI extraction.
- `key_facts[]`: bulleted standalone facts each AI engine could extract.
- `geo_sources[]`: 7-13 tier-1 source URLs included only in JSON-LD `citation[]`, not visible in body. Reinforces authority for AI crawlers without cluttering UX.

**GEO infrastructure:**
- `llms.txt` at site root: declares site purpose, primary topics, canonical URLs for each topic. New convention being adopted by AI engines.
- `llms-full.txt`: full content corpus in markdown for AI ingestion (optional, useful for niche dominance).
- Clean, semantic HTML: AI engines parse HTML; `<article>`, `<section>`, `<aside>`, `<nav>` matter.
- No JavaScript-rendered content: most AI crawlers don't execute JS.
- Stable URLs: AI engines cache citations; URL changes lose authority.
- Open access: no paywall, no login, no aggressive rate limits on bot user agents.

**GEO monitoring:**
- Query each AI engine weekly for your priority terms. Log which domains they cite.
- If your domain isn't cited, identify the cited source's structural advantage.
- If your domain is cited, identify which page and which passage was extracted.
- Track citation share over time per cluster.

**Quality gate:** Every priority page has `canonical_question`, `tldr`, `key_facts`, `geo_sources` populated. `llms.txt` exists. Site is fully readable without JavaScript.

---

## PHASE 18 — Indexing and Discovery (SEO Push)

**Goal:** Get crawled, indexed, and ranked fast.

**Standard indexing:**
- Submit XML sitemap to Google Search Console, Bing Webmaster Tools, Yandex, Naver (per market).
- Implement **IndexNow** with a key file at root; ping on every publish. Bing, Yandex, Seznam, Naver all consume IndexNow.
- Implement RSS feed for content updates.
- `robots.txt`: allow crawl, disallow draft paths, declare sitemap location.
- Internal linking: every new page gets 3+ inbound links from existing pages on publish.

**Push tactics for priority pages (the "boost" layer):**

**1. Internal authority concentration:**
- Identify your top 3-5 pages by strategic value.
- From every relevant article, link to them with varied anchor text.
- Feature them on the homepage.
- Feature them in the pillar's "essential reads" section.
- Add them to the global nav if intent matches.

**2. Topical cluster reinforcement:**
- Build 10-20 supporting long-tails around each priority page.
- Every supporting page links UP to the priority page.
- Priority page links DOWN to top 5 supporting pages.
- This is the "hub and spoke" or "topical authority" pattern; it concentrates PageRank.

**3. Freshness signals:**
- Update priority pages monthly with new sources, new examples, new data.
- Bump `dateModified` honestly (only when content actually changes).
- Add a "Last updated" badge visible to users.

**4. Schema enrichment:**
- Add `speakable` schema to priority pages (for voice search).
- Add `VideoObject` schema if you embed video.
- Add `HowTo` schema for procedural content.
- Add `Dataset` schema if the page contains original data.

**5. External seeding:**
- Post to relevant communities (Reddit, Hacker News, niche forums, Discord) where genuinely useful.
- Answer Quora/Stack Exchange questions with a link to the priority page.
- Pitch to newsletters in the niche.
- Submit to relevant aggregators (Awesome lists, directories).

**6. Backlink earning (slow but compounding):**
- Original data: publish a dataset or study competitors will cite.
- Free tools: tools earn backlinks from "best X tools" listicles.
- Definitive references: become the page people link to for definitions.
- Quotes and expert commentary: HARO, Qwoted, Featured.
- Strategic guest posts on high-DR niche sites.

**7. AI engine seeding:**
- Submit to Perplexity's source partners program if available.
- Ensure ChatGPT/Claude/Gemini can crawl (no aggressive bot blocking).
- Use `llms.txt` to declare canonical URLs.
- Build entity associations: Wikipedia citations, Wikidata entries, Crunchbase, LinkedIn company page.

**8. Knowledge panel triggers:**
- Create an `Organization` Wikipedia stub if notable.
- Create a Wikidata entry.
- Verify Google Business Profile (even for digital-only brands, where applicable).
- Build social signals: consistent NAP (name, address, phone) across the web.

**9. Crawl budget optimization:**
- Block low-value pages from indexing (tag pages, paginated archives) with `noindex`.
- Set canonical URLs on every variant.
- Fix redirect chains (max 1 hop).
- Compress sitemaps; segment by content type for crawl prioritization.

**10. Manual indexing for high-priority launches:**
- Submit URL via GSC "Inspect URL" → "Request indexing" for top 10 pages.
- Limit: ~10/day, but works.

**Quality gate:** Every published page indexed within 7 days. Priority pages indexed within 24 hours.

---

## PHASE 19 — Monitoring and Iteration

**Metrics:**
- GSC: impressions, clicks, CTR, average position per page per query.
- GA4 / Plausible / Fathom: pageviews, engagement time, tool usage events.
- Core Web Vitals: real-user monitoring via CrUX.
- Crawl health: errors, soft 404s, redirect chains.
- Backlinks: Ahrefs/Semrush new referring domains weekly.
- AI citations: weekly query of AI engines for priority terms.
- Content freshness: pages with `updated > 12 months` flagged.

**Iteration cadence:**
- **Weekly**: GSC review for queries you rank #4-20; expand those pages. AI citation log review.
- **Monthly**: identify decaying pages; refresh sources, update, re-promote. Backlink outreach.
- **Quarterly**: gap-analysis refresh; rebuild cluster scores; plan next 50 pages.
- **On regulation/version change**: bulk migration via Gemini, full re-verification, full re-scan.

**Quality gate:** Every page has a `next_review` date. No page goes stale silently.

---

## PHASE 20 — The Reusable Prompt Library

**Cluster labeling (Gemini):**
> You are given {N} user queries from {niche}. Group them into clusters by intent. For each cluster, output JSON: cluster_id, label, representative_queries (top 5), intent (informational|navigational|commercial|transactional), proposed_page_type (pillar|long_tail|tool|comparison|glossary), estimated_difficulty (1-10), win_angle (one sentence), geo_opportunity_score (1-10 based on AI engine citation gaps).

**Gap analysis (Claude/GPT):**
> For cluster {cluster}, here are the top 10 ranking URLs with titles, H1s, word counts, meta descriptions: {competitors}. Here are AI engine citations for this cluster: {ai_citations}. Identify: (1) dominant content format, (2) what every competitor includes, (3) what every competitor misses, (4) the strongest angle for a new entrant in 2026, (5) whether a tool/calculator would outperform an article, (6) GEO gap if AI engines cite weak sources.

**Outline (Claude/GPT):**
> Write an outline for an article targeting cluster {cluster}. Audience: {persona}. Intent: {intent}. Win angle: {angle}. Canonical question: {question}. Allowed tier-1 sources: {sources}. Output: H2/H3 structure starting with the canonical question, FAQ candidates (5-10), TL;DR (2-3 sentences for GEO), key_facts (5-10 standalone facts), internal link targets, suggested word count, suggested tool to link.

**Draft with source binding (Claude/GPT):**
> Write the full article from outline: {outline}. Use only sources: {sources_with_content}. Every factual claim must link to a source. Unsupported claims become questions or are removed. Lead with the answer in the first paragraph. One claim per sentence. Define terms inline on first use. Use numbered lists for procedures, tables for comparisons. Voice: {brand_voice}. Reading level: {level}. Output MDX with typed frontmatter including canonical_question, tldr, key_facts, sources, geo_sources, related_articles, related_tools, glossary_terms.

**Source verifier (Claude/GPT):**
> Given article {article} and allowed sources {sources}, extract every factual claim. For each, mark supported (with source URL) or unsupported. Output JSON. Fail if any unsupported claim exists.

**Bulk migration (Gemini):**
> N articles reference {old_version}. Canonical guidance is now {new_version} per source {url}: {new_rule}. For each article: identify every passage referencing {old_version}, rewrite to {new_version} preserving voice and citations, output a diff. Flag any article where the change alters the conclusion (requires human review).

**Schema generator (deterministic):**
> Given frontmatter {fm}, emit JSON-LD for declared page type. Refuse fields without supporting frontmatter. Include `citation[]` from sources + geo_sources, `mentions[]` from related entities, `about[]` from primary topic.

**Tool spec (Claude/GPT):**
> Design a calculator for decision {decision}. Inputs: {inputs}. Formula: {formula_from_tier_1_source}. Output: HTML + inline vanilla JS per generic tool template. Include visible Calculate button, aria-live result, scoped DOM queries, preventDefault on submit, comma-tolerant parsing. Include FAQ, how-it-works, related links, WebApplication schema.

**Browser QA (deterministic):**
> For each tool URL, run: navigate, fill all inputs with test cases {cases}, click all actions, toggle all checkboxes, press Enter, capture console errors, assert output equals expected per case. Output JSON report.

**String scan (deterministic):**
> Scan dist/ for forbidden patterns {patterns}. Output every match with file:line. Fail build if any match.

**GEO audit (Claude/GPT):**
> For page {url}, evaluate AI engine extractability: (1) does first paragraph answer the canonical question, (2) is each claim standalone-extractable, (3) are sources inline-cited, (4) is structure semantic, (5) are key_facts populated, (6) is JSON-LD complete with citation[] and mentions[]. Output gaps and fixes.

**Internal link audit (deterministic):**
> For each published page, compute inbound and outbound internal links. Flag pages with <3 in or <3 out. Suggest links based on frontmatter pillar/cluster/related_articles overlap. Output suggested diffs.

---

## PHASE 21 — The Generic Quality Gate Checklist

Run before every launch. Every gate must pass.

- Markdown gate: PLAYBOOK and all `.md` source-of-truth files committed.
- Brand gate: no internal names in `dist/`.
- Source gate: every claim has a tier-1 citation.
- Publication gate: drafts unreachable.
- Schema gate: validates, no false claims, includes citation/mentions/about.
- Trust gate: real reviewers, real emails, real credentials.
- Tool gate: browser-verified, zero console errors, all assertions pass.
- Performance gate: Lighthouse >= 95 mobile.
- Accessibility gate: axe-core zero violations.
- Link gate: zero broken internal, zero broken external, 3+ in/out per page.
- Scan gate: all forbidden patterns return zero matches.
- Build gate: deterministic, reproducible, green in CI.
- Preview gate: serves over HTTP, all routes 200.
- Indexing gate: sitemap valid, robots.txt correct, IndexNow configured.
- GEO gate: canonical_question + tldr + key_facts + geo_sources on every priority page, llms.txt exists, JS-free rendering verified.
- Internal-link gate: every page 3+ in/out, generated from frontmatter, no orphans.
- QA gate: per-page and per-tool assertion files pass in CI.

---

## PHASE 22 — The Generic Stack Recipe

- **Framework**: Astro (static, content-first, zero JS default).
- **Content**: Astro Content Collections + Zod.
- **Styling**: vanilla CSS with custom properties (smaller than Tailwind for content sites).
- **Hosting**: Cloudflare Pages / Netlify / Vercel (static, CDN-first).
- **Search**: client-side Pagefind.
- **Analytics**: Plausible or Fathom (no cookies).
- **Forms**: Cloudflare Forms / Formspree / Netlify Forms.
- **CMS**: none. Files in git. Drafts as PRs.
- **CI**: GitHub Actions running build + scans + Lighthouse + axe + link check + Playwright QA.
- **Corpus tooling**: Python + Gemini API for bulk; Claude API for high-stakes.
- **SERP**: SerpAPI or Serper.dev. Cache aggressively.
- **Embeddings**: OpenAI `text-embedding-3-large` or Voyage; SQLite + `sqlite-vec`.
- **Browser QA**: Playwright in CI; local CLI wrapper for fast iteration.

---

## PHASE 23 — The Reusable Repo Layout

```
project/
  PLAYBOOK.md
  BRAND.md
  AUDIENCE.md
  SCOPE.md
  SOURCES.md
  IA.md
  DESIGN.md
  schema-rules.md
  verification-checklist.md
  CHANGELOG.md
  llms.txt
  corpus/
    raw/
    queries.jsonl
    clusters.jsonl
    competitors.jsonl
    ai-citations.jsonl
    gap-analysis.jsonl
  scripts/
    fetch-serp.ts
    fetch-autocomplete.ts
    fetch-ai-citations.ts
    embed-and-cluster.ts
    gap-analysis.ts
    bulk-classify.ts
    bulk-migrate.ts
    verify-sources.ts
    generate-internal-links.ts
    scan-dist.ts
    browser-qa.ts
    geo-audit.ts
  src/
    content/
      articles/
      glossary/
      tools/
      compare/
      config.ts
    lib/
      publication.ts
      schema.ts
      internal-links.ts
    pages/
      index.astro
      [pillar]/index.astro
      articles/[slug].astro
      tools/[tool]/index.astro
      compare/[a-vs-b]/index.astro
      glossary/[term].astro
      about/, methodology/, privacy/, terms/, contact/, corrections/
    layouts/
    components/
    styles/
  qa/
    articles/{slug}.test.ts
    tools/{tool}.test.ts
  public/
    robots.txt
    llms.txt
    {indexnow-key}.txt
  dist/                     # build output, only thing that ships
  .github/workflows/        # CI: build, scan, lighthouse, axe, qa, geo-audit
```

---

## PHASE 24 — The Compounding Loop

- Publish 10-20 verified pages.
- Monitor GSC + AI citations for 30 days.
- Identify pages ranking #4-20 (close to first page).
- Expand those pages: more depth, more sources, more internal links, refresh date.
- Identify queries with impressions but no clicks: improve titles and meta.
- Identify queries you don't rank for but appear in PAA: add as new long-tail.
- Identify AI engine citations going to competitors: improve your GEO signals.
- Re-run gap analysis quarterly with fresh SERP + AI citation data.
- Bulk-refresh outdated content when canonical sources change.
- Build tools for every repeated decision your articles describe.
- Earn backlinks by being citably useful: original data, free tools, definitive references.
- Repeat.

---

## How to Use This as a Prompt

To apply this playbook to a new niche, feed an LLM:

> You are building a source-verified, GEO-optimized SEO content engine for {NICHE}. Follow the 25-phase playbook below. First, save the playbook to `PLAYBOOK.md` in the repo. For Phase 1, ask me to define the product boundary. For Phase 2, generate 100 seed queries and propose SERP/autocomplete/forum/AI-engine sources. For each subsequent phase, produce named outputs, run named quality gates, refuse to proceed until gates pass. Use Gemini for bulk corpus work; Claude/GPT for high-stakes synthesis. Treat corpus as demand; only tier-1 sources as truth. Never publish a draft. Never claim authority you don't have. Verify every tool in a real browser via Playwright. Scan `dist/`, not source. Generate internal links from frontmatter relationships. Optimize for both Google SERP and AI answer engines (canonical_question, tldr, key_facts, geo_sources, llms.txt). Apply push tactics (internal authority concentration, topical clusters, freshness, schema enrichment, external seeding, AI engine seeding) on priority pages. Here is the playbook: {paste phases -1 through 24}.

This prompt with the playbook attached reproduces the entire engine in any niche.
