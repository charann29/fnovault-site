-- ============================================================
-- F&O Tax Research — Corpus Database Schema
-- ============================================================

PRAGMA foreign_keys = ON;
PRAGMA journal_mode = WAL;
PRAGMA synchronous = NORMAL;

-- Main sources table
CREATE TABLE IF NOT EXISTS sources (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    source_type     TEXT NOT NULL,    -- blog, youtube, reddit, twitter, quora, telegram, govt, instagram
    url             TEXT UNIQUE NOT NULL,
    domain          TEXT,
    title           TEXT,
    author          TEXT,
    publish_date    TIMESTAMP,
    last_modified   TIMESTAMP,
    raw_content     TEXT,
    cleaned_markdown TEXT,
    word_count      INTEGER,
    engagement_score INTEGER DEFAULT 0,
    metadata        JSON,
    scraped_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    scrape_status   TEXT DEFAULT 'pending'  -- pending, success, failed, dead
);

CREATE INDEX IF NOT EXISTS idx_sources_type ON sources(source_type);
CREATE INDEX IF NOT EXISTS idx_sources_domain ON sources(domain);
CREATE INDEX IF NOT EXISTS idx_sources_status ON sources(scrape_status);
CREATE INDEX IF NOT EXISTS idx_sources_date ON sources(publish_date);

-- Keywords expanded from seeds
CREATE TABLE IF NOT EXISTS keywords (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    keyword         TEXT UNIQUE NOT NULL,
    parent_keyword  TEXT,
    source          TEXT,  -- seed, autocomplete, paa, related, llm_expanded
    estimated_volume INTEGER,
    serp_scraped    BOOLEAN DEFAULT FALSE,
    created_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_keywords_scraped ON keywords(serp_scraped);

-- SERP results linking keywords to URLs
CREATE TABLE IF NOT EXISTS serp_results (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    keyword_id      INTEGER NOT NULL,
    position        INTEGER NOT NULL,
    url             TEXT NOT NULL,
    title           TEXT,
    snippet         TEXT,
    serp_features   JSON,        -- featured snippet, video, image carousel, etc.
    scraped_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (keyword_id) REFERENCES keywords(id)
);

CREATE INDEX IF NOT EXISTS idx_serp_keyword ON serp_results(keyword_id);
CREATE INDEX IF NOT EXISTS idx_serp_url ON serp_results(url);

-- Extracted entities (sections, cases, circulars, etc.)
CREATE TABLE IF NOT EXISTS entities (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    source_id       INTEGER NOT NULL,
    entity_type     TEXT NOT NULL,   -- section, case, circular, act, person, tool, broker, form
    entity_name     TEXT NOT NULL,
    context_snippet TEXT,
    position_in_doc INTEGER,         -- character offset
    FOREIGN KEY (source_id) REFERENCES sources(id)
);

CREATE INDEX IF NOT EXISTS idx_entities_source ON entities(source_id);
CREATE INDEX IF NOT EXISTS idx_entities_type ON entities(entity_type);
CREATE INDEX IF NOT EXISTS idx_entities_name ON entities(entity_name);

-- Extracted factual claims for fact-checking
CREATE TABLE IF NOT EXISTS claims (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    source_id           INTEGER NOT NULL,
    claim_text          TEXT NOT NULL,
    claim_category      TEXT,        -- turnover, audit, ITR-form, deduction, set-off, deadline, penalty, threshold
    referenced_section  TEXT,        -- e.g. "44AB(e)", "43(5)"
    referenced_authority TEXT,       -- ICAI, CBDT, Income Tax Act
    confidence_level    REAL,        -- 0.0–1.0 from LLM extraction
    verified_status     TEXT,        -- unverified, correct, outdated, partial, wrong, ambiguous
    verification_notes  TEXT,
    authoritative_source_url TEXT,
    extracted_at        TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    verified_at         TIMESTAMP,
    FOREIGN KEY (source_id) REFERENCES sources(id)
);

CREATE INDEX IF NOT EXISTS idx_claims_source ON claims(source_id);
CREATE INDEX IF NOT EXISTS idx_claims_category ON claims(claim_category);
CREATE INDEX IF NOT EXISTS idx_claims_status ON claims(verified_status);

-- Questions extracted from communities (Reddit, Quora, YouTube comments, Twitter)
CREATE TABLE IF NOT EXISTS questions (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    question_text   TEXT NOT NULL,
    canonical_form  TEXT,            -- normalized version for clustering
    cluster_id      INTEGER,
    frequency       INTEGER DEFAULT 1,
    first_seen_date TIMESTAMP,
    last_seen_date  TIMESTAMP,
    primary_source_id INTEGER,
    extracted_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (primary_source_id) REFERENCES sources(id)
);

CREATE INDEX IF NOT EXISTS idx_questions_cluster ON questions(cluster_id);
CREATE INDEX IF NOT EXISTS idx_questions_frequency ON questions(frequency);

-- Question appearances across sources (for frequency counting)
CREATE TABLE IF NOT EXISTS question_appearances (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    question_id     INTEGER NOT NULL,
    source_id       INTEGER NOT NULL,
    verbatim_text   TEXT,
    appeared_at     TIMESTAMP,
    FOREIGN KEY (question_id) REFERENCES questions(id),
    FOREIGN KEY (source_id) REFERENCES sources(id)
);

-- Pain quotes for ad copy generation
CREATE TABLE IF NOT EXISTS pain_quotes (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    source_id       INTEGER NOT NULL,
    quote_text      TEXT NOT NULL,
    pain_category   TEXT,            -- tool_failure, ca_failure, deadline_anxiety, knowledge_gap, notice_received
    sentiment_score REAL,            -- -1.0 to 1.0
    extracted_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (source_id) REFERENCES sources(id)
);

CREATE INDEX IF NOT EXISTS idx_pain_category ON pain_quotes(pain_category);

-- Reddit-specific data
CREATE TABLE IF NOT EXISTS reddit_posts (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    source_id       INTEGER NOT NULL,
    reddit_id       TEXT UNIQUE,
    subreddit       TEXT,
    flair           TEXT,
    score           INTEGER,
    num_comments    INTEGER,
    upvote_ratio    REAL,
    is_self_post    BOOLEAN,
    top_comments    JSON,
    FOREIGN KEY (source_id) REFERENCES sources(id)
);

-- YouTube-specific data
CREATE TABLE IF NOT EXISTS youtube_videos (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    source_id       INTEGER NOT NULL,
    video_id        TEXT UNIQUE,
    channel_id      TEXT,
    channel_name    TEXT,
    view_count      INTEGER,
    like_count      INTEGER,
    comment_count   INTEGER,
    duration_seconds INTEGER,
    transcript      TEXT,
    top_comments    JSON,
    tags            JSON,
    FOREIGN KEY (source_id) REFERENCES sources(id)
);

-- Twitter-specific data
CREATE TABLE IF NOT EXISTS twitter_posts (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    source_id       INTEGER NOT NULL,
    tweet_id        TEXT UNIQUE,
    handle          TEXT,
    like_count      INTEGER,
    retweet_count   INTEGER,
    reply_count     INTEGER,
    is_thread       BOOLEAN,
    thread_id       TEXT,
    replies         JSON,
    FOREIGN KEY (source_id) REFERENCES sources(id)
);

-- Scrape job tracking (for resume capability)
CREATE TABLE IF NOT EXISTS scrape_jobs (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    job_type        TEXT NOT NULL,   -- google_serp, reddit, youtube, etc.
    job_key         TEXT NOT NULL,   -- the specific keyword/url/id being scraped
    status          TEXT DEFAULT 'pending',  -- pending, in_progress, success, failed
    attempts        INTEGER DEFAULT 0,
    last_error      TEXT,
    created_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    started_at      TIMESTAMP,
    completed_at    TIMESTAMP,
    UNIQUE(job_type, job_key)
);

CREATE INDEX IF NOT EXISTS idx_jobs_status ON scrape_jobs(status);
CREATE INDEX IF NOT EXISTS idx_jobs_type ON scrape_jobs(job_type);

-- API spend tracking
CREATE TABLE IF NOT EXISTS api_spend (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    api_service     TEXT NOT NULL,
    operation       TEXT,
    units_used      REAL,
    cost_usd        REAL,
    timestamp       TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_spend_service ON api_spend(api_service);
CREATE INDEX IF NOT EXISTS idx_spend_time ON api_spend(timestamp);

-- Drafted articles (Phase 5 output)
CREATE TABLE IF NOT EXISTS draft_articles (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    title           TEXT NOT NULL,
    slug            TEXT UNIQUE,
    primary_keyword TEXT,
    secondary_keywords JSON,
    target_intent   TEXT,            -- informational, commercial, transactional
    word_count      INTEGER,
    body_markdown   TEXT,
    schema_jsonld   TEXT,
    cited_claim_ids JSON,            -- which claims from the claims table this article uses
    review_status   TEXT DEFAULT 'draft',  -- draft, ca_reviewed, published
    created_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    reviewed_at     TIMESTAMP,
    published_at    TIMESTAMP
);

-- Canonical Q&A database for AEO
CREATE TABLE IF NOT EXISTS canonical_qa (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    question        TEXT NOT NULL,
    answer_short    TEXT,            -- 1-2 sentences
    answer_long     TEXT,            -- 100-300 words
    primary_citation TEXT,
    section_referenced TEXT,
    review_status   TEXT DEFAULT 'draft',
    created_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================================
-- Helpful views
-- ============================================================

-- Sources with content stats
CREATE VIEW IF NOT EXISTS v_source_stats AS
SELECT
    source_type,
    domain,
    COUNT(*) as doc_count,
    AVG(word_count) as avg_words,
    SUM(word_count) as total_words,
    MIN(publish_date) as earliest,
    MAX(publish_date) as latest
FROM sources
WHERE scrape_status = 'success'
GROUP BY source_type, domain;

-- Wrong claims by site
CREATE VIEW IF NOT EXISTS v_wrong_claims_by_domain AS
SELECT
    s.domain,
    c.claim_category,
    COUNT(*) as wrong_count,
    GROUP_CONCAT(c.claim_text, '; ') as examples
FROM claims c
JOIN sources s ON c.source_id = s.id
WHERE c.verified_status IN ('wrong', 'outdated')
GROUP BY s.domain, c.claim_category
ORDER BY wrong_count DESC;

-- Top questions by frequency
CREATE VIEW IF NOT EXISTS v_top_questions AS
SELECT
    q.id,
    q.canonical_form,
    q.frequency,
    COUNT(DISTINCT qa.source_id) as unique_sources,
    GROUP_CONCAT(DISTINCT s.source_type) as source_types
FROM questions q
LEFT JOIN question_appearances qa ON q.id = qa.question_id
LEFT JOIN sources s ON qa.source_id = s.id
GROUP BY q.id
ORDER BY q.frequency DESC;
