# F&O Tax Vault SEO Content Plan

Based on the current focused corpus, the next step is not more generic article generation. It is turning the verified F&O wedge into a tight site architecture that can win long-tail search, support product-led tools, and compound authority before audit season.

## Current Signal

- Corpus is now focused but narrow: 4 high-opportunity gaps, 4 canonical Q&A entries, 4 draft articles.
- Strongest live pain cluster is salaried traders with F&O losses.
- Strongest repeat confusion themes are:
  - how to report F&O loss in `ITR-3`
  - whether F&O loss can be set off against salary
  - whether audit is needed to carry forward loss
  - what changes if the trader does not want to carry forward the loss
- Competitor weakness is still clear and usable:
  - outdated audit thresholds
  - wrong F&O turnover calculation
  - poor `44AD` / `44AB(e)` nuance
  - weak explanations of due-date dependency for carry forward

## Immediate Positioning

Own this wedge first:

- `F&O loss with salary`
- `F&O audit applicability`
- `F&O turnover calculation`
- `ITR-3 reporting for traders`
- `carry forward / set-off rules`

Avoid broad generic tax content for now:

- GST
- generic `44ADA`
- freelance/professional tax pages
- non-F&O investing explainers

## Site Architecture

Build the content site in `Astro` around one pillar and four supporting hubs.

### Pillar

- `/fno-tax/`
  - definitive guide to F&O taxation in India
  - links to every calculator, explainer, deadline page, and comparison page

### Hubs

- `/fno-loss/`
  - loss reporting, same-year set-off, carry forward, salary interaction
- `/fno-tax-audit/`
  - turnover, `44AB`, `44AD(4)`, audit traps, deadlines, penalties/fees
- `/fno-turnover/`
  - formula, examples, broker statement mismatches, premium myths
- `/itr-3-for-traders/`
  - forms, schedules, filing path, due dates, common mistakes

### Tool Pages

- `/tools/fno-turnover-calculator/`
- `/tools/fno-audit-checker/`
- `/tools/fno-loss-set-off-checker/`
- `/tools/itr-3-vs-itr-4-checker/`

### Comparison / Wedge Pages

- `/compare/cleartax-fno-tax/`
- `/compare/quicko-fno-tax/`
- `/compare/taxbuddy-fno-tax/`

These should not be generic brand pages. They should show the exact F&O-specific gaps competitors leave open.

## Publishing Backlog

### Tier 1: Ship First

Use the existing draft set as the first cluster.

1. `How to Show F&O Loss in ITR with Salary`
2. `F&O Tax Audit for Salaried Individuals`
3. `How to Report F&O Loss If You Don't Want to Carry It Forward`
4. `F&O Taxation in India: Profits, Losses, Turnover, Audit`

### Tier 2: Build Next

These should be created next from the verified competitor-error themes.

1. `F&O Turnover Calculator with ICAI Formula and Examples`
2. `Do You Need Audit for F&O Loss Below Rs 10 Crore?`
3. `ITR-3 vs ITR-4 for F&O Traders`
4. `Can F&O Loss Be Set Off Against Salary, Interest, Rent, or Capital Gains?`
5. `F&O Tax Due Dates for AY 2026-27`
6. `What Happens If You File F&O Loss Return Late?`
7. `44AD for F&O Traders: When It Helps and When It Traps You`
8. `Books of Account for F&O Traders Under 44AA`

### Tier 3: Authority / Comparison

1. `Common F&O Tax Mistakes in India`
2. `Wrong F&O Turnover Formula Used by Popular Tax Blogs`
3. `Best Tax Filing Option for F&O Traders: DIY vs CA vs Product`
4. `ClearTax vs Quicko vs a trader-focused F&O workflow`

## Internal Linking Model

Every article should link up and down the same way.

- Each spoke links to exactly one hub and to the main pillar.
- Each spoke links to at least two sibling spokes.
- Every audit-related page links to the turnover calculator.
- Every loss-related page links to the set-off checker and the due-date page.
- Every ITR page links to the form checker and the audit checker.
- Comparison pages link into the pillar and one tool page, not only to sales CTAs.

## Schema Plan

Use schema surgically, not everywhere.

- Pillar and long-form guides: `Article`
- Hub pages: `CollectionPage` + `BreadcrumbList`
- Q&A sections: `FAQPage`
- calculators/checkers: `WebApplication`
- step-driven filing guides: `HowTo`
- site-wide brand entity: `Organization`

Minimum page bundle:

- title
- meta description
- canonical
- `BreadcrumbList`
- `Article` or `WebPage`
- visible `Last updated`
- visible `AY/FY covered`

## Freshness Plan

Freshness matters here because tax content decays fast.

- Add an `AY 2026-27` block near the top of each page.
- Add an `Updated for Finance Act 2026` note where applicable.
- Refresh deadline pages first when CBDT dates move.
- Re-run competitor-error checks monthly during filing season.
- Re-run phase `4,5` after any corpus/filtering change.

## Product-Led SEO

The easiest way to move from page `2-3` to page `1` on harder terms is likely tools, not more prose.

Ship these in order:

1. F&O turnover calculator
2. audit applicability checker
3. loss set-off / carry-forward checker
4. `ITR-3` vs `ITR-4` checker

Each tool page should include:

- a short answer above the fold
- worked example
- assumptions / caveats
- FAQ block
- links to the matching long-form guide

## Content Quality Rules

Every publishable page should explicitly cover these recurring gaps because competitors keep missing them.

- F&O is non-speculative business income
- salary set-off is not allowed
- carry forward requires filing before due date
- turnover is absolute profit plus absolute loss
- option premium is not added separately
- audit is not triggered only by loss; the trigger depends on turnover and `44AD(4)` history
- `ITR-3` is the default filing path unless presumptive and form eligibility genuinely allow `ITR-4`

## Recommended Next Execution Order

1. Regenerate the focused `top_questions.md` so the report matches the current downstream filter.
2. Review and polish the 4 existing draft articles into publishable outlines.
3. Build the `Astro` information architecture around the pillar, 4 hubs, and 4 tool pages.
4. Turn `canonical_qa.md` into reusable FAQ blocks on the relevant hub and spoke pages.
5. Use `competitor_errors.md` to create 3 comparison pages and 2 teardown-style authority posts.

## Success Criteria For The Next Sprint

- 4 published long-form pages
- 2 working calculators/checkers
- 1 pillar page
- 4 hub pages
- schema on all published pages
- one repeatable internal-linking pattern
- one refresh checklist for AY/FY updates
