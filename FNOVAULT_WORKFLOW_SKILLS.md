# F&O Vault Workflow Skills

This file is guidance only. It must not be wired into the running research pipeline, auto-sync loop, build process, hooks, agents, or model configuration unless explicitly approved later.

The goal is to borrow the useful parts of ECC-style skills without adding ECC itself. Keep the operating system small: F&O corpus, tax accuracy, broker consolidation, CA workflow, SEO/GEO, and conversion.

## Non-Interference Rule

Do not change these without explicit approval:

- `complete/fno-research-pipeline/fno-research/run.py`
- `complete/fno-research-pipeline/fno-research/.env`
- `complete/fno-research-pipeline/fno-research/config.yaml`
- `complete/fno-research-pipeline/fno-research/data/corpus.db`
- running process PID from `data/logs/full-run.pid`
- `fnovault-site/scripts/auto-sync-loop.sh` while a watcher is already running
- any process launched under `caffeinate`

Allowed safe actions:

- read logs
- read counts from SQLite
- write standalone docs
- inspect generated output
- run Astro build only when not modifying the running research process

## 1. Search First

Use this before adding any parser, SEO automation, schema helper, or filing workflow.

Checklist:

- Search the existing repo first.
- Search public libraries second.
- Search government, ICAI, broker, and tax portal sources before using blog claims.
- Prefer a small wrapper around a proven tool over new custom logic.
- If nothing good exists, build a small custom version with samples and tests.

Decision rule:

- Adopt if it solves 80% of the problem, is maintained, has a safe license, and does not store sensitive data.
- Wrap if it solves the hard part but needs F&O-specific normalization.
- Build if tax correctness, broker format variance, or privacy makes third-party code risky.

## 2. Tax Research Quality Gate

Every legal or compliance claim needs a source class.

Source classes:

- Primary: Income Tax Act, Rules, CBDT, Income Tax e-Filing Portal, ICAI guidance.
- Broker: Zerodha, Dhan, Groww, Upstox, 5paisa, Angel One, ICICI Direct docs.
- Professional interpretation: CA firm blogs, TaxGuru, ClearTax, Quicko, TaxBuddy.
- User pain: TradingQnA, Reddit, YouTube comments, forum questions.

Rules:

- Primary sources beat blogs.
- Blogs are useful for competitor-error detection, not final truth.
- User pain validates demand, not tax correctness.
- Any uncertain claim must be marked for CA review.
- Never present educational guidance as a filing guarantee.

Required fields for each important claim:

- claim
- source URL
- source class
- confidence
- CA review needed: yes/no
- business implication

## 3. F&O Article SEO/GEO Checklist

Use this for every Phase 5 article before publishing.

Article structure:

- Direct answer in the first 150 words.
- One primary search intent per URL.
- One clear H1.
- H2s that match real trader questions.
- FAQ section with short answers.
- Primary-source citations when discussing law, audit, turnover, ITR form, due date, loss set-off, or penalties.
- Internal links to hub pages and 3-5 related articles.
- Broker-specific examples where relevant.

GEO requirements:

- Include a `geo_answer` that answers the query in plain English.
- Include `geo_sources` with official or high-trust references.
- Prefer tables for comparison and decision logic.
- Use examples with numbers, not only definitions.
- Separate "what the law says" from "what your CA should verify".

Do not publish if:

- it gives a tax conclusion without source backing
- it says F&O can be filed separately from the full ITR
- it ignores other income sources in an ITR-3 context
- it promises notice-free filing
- it uses a stale turnover formula without checking ICAI guidance

## 4. Broker Parser Checklist

Use this before building or changing broker import logic.

Inputs to collect:

- tax P&L report
- tradebook
- ledger
- contract note sample
- charges/taxes summary
- file format date/version

Normalization checks:

- broker name
- financial year
- segment: F&O, intraday equity, delivery, commodity, currency
- realized P&L
- charges
- turnover method
- option premium handling
- duplicate trade detection
- missing file warnings

Safety rules:

- v1 should use guided downloads and uploads, not broker credentials.
- Do not store broker passwords, TOTP, or session tokens.
- Treat PAN, AIS, broker files, and Form 16 as sensitive data.
- Every parser needs sample-file tests before it is trusted.
- If broker format changes, fail loudly with a human-readable error.

## 5. CA Workflow Checklist

The product should help the CA file the full ITR, not pretend F&O is a standalone return.

Minimum CA pack:

- consolidated broker summary
- broker-wise P&L
- F&O turnover working
- audit applicability memo
- AIS reconciliation checklist
- ITR-3 income-source intake checklist
- client document checklist
- assumptions and unresolved flags

Full ITR intake must ask about:

- salary/Form 16
- capital gains outside F&O
- interest and dividend
- house property
- business/professional income
- crypto/VDA
- foreign assets/RSUs
- deductions
- brought-forward losses
- prior-year filing status

Positioning rule:

- Say "CA-ready F&O consolidation and compliance report".
- Say "connect with verified CA partner".
- Do not say "we guarantee correct filing".

## 6. Pricing And Conversion Checklist

Consumer pricing should be complexity-based.

Recommended public framing:

- Free: consolidation report.
- Starts at `₹3,499 + GST`: simple ITR-3 filing with salary + F&O, no audit.
- Standard `₹4,999 + GST`: salary + F&O + capital gains/interest/dividend.
- Audit: quote or from `₹12,999 + GST`.
- Notice support: quote-based.

Rules:

- Do not make `₹3,499` sound like every full ITR-3 case is covered.
- Do not bundle notice defense into normal filing.
- Do not show too many packs above the fold.
- Use "starts at" language to avoid underpricing complex cases.
- Let free report build trust before asking for filing payment.

## 7. Competitor Research Checklist

Use this when comparing ClearTax, Quicko, TaxBuddy, or local CAs.

Track separately:

- headline price
- actual checkout price
- assisted filing price
- audit price
- notice support terms
- F&O-specific depth
- broker import support
- AIS reconciliation support
- CA assignment model
- refund/complaint pattern
- reviews mentioning delay, wrong filing, or notice handling

Do not assume:

- marketplace CA payout without verification
- user count equals paying users
- revenue equals profit
- generic tax product strength equals F&O depth

## 8. Content Distribution Checklist

Use corpus language, not formal tax language.

Good angles:

- "Cleartax is showing audit mandatory for my F&O loss. Is it right?"
- "Can I carry forward F&O loss if I have salary?"
- "How to download Zerodha tax P&L for ITR-3"
- "Dhan vs Zerodha F&O report mismatch"
- "Why your CA asks for broker reports before ITR-3"

Channels:

- SEO long-tail pages
- YouTube Shorts in Hinglish
- CA junior tutorials
- TradingQnA-style explainers
- WhatsApp shareable calculators/reports
- broker-specific download guides

Rule:

- Lead with the free consolidation report, not paid filing.

## 9. Verification Loop

Before publishing or deploying a change:

- Build passes.
- Important pages are crawlable.
- Sitemap includes intended pages.
- `llms.txt` includes article URLs.
- Article schema validates structurally.
- FAQ schema only reflects visible FAQs.
- Draft/legal disclaimer is present when article is not CA-reviewed.
- No secrets are exposed in public output.

Before changing pipeline code:

- Confirm running process status.
- Confirm whether the change affects current run or only future runs.
- Backup config or database if touching pipeline state.
- Prefer changes in site sync layer over changing a running scraper.

## 10. Security And Trust Checklist

High-risk data:

- PAN
- AIS JSON
- Form 16
- broker statements
- capital gains statements
- bank statements
- email/phone
- CA-client communications

Rules:

- Avoid direct broker login in v1.
- Upload flow must clearly say what is stored and why.
- Delete or anonymize files after report generation unless user consents.
- Use signed URLs or private storage for documents.
- Never use customer data in public examples.
- Keep CA partner responsibility and platform responsibility separate in terms.

## Operating Principle

The winning product is not "another tax filing website".

The winning product is:

> Free multi-broker F&O consolidation report, plus optional CA-assisted full ITR-3 filing through a controlled partner network.

Every workflow should make that sharper, safer, or easier to trust.
