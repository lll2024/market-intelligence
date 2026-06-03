CREATE TABLE IF NOT EXISTS product_snapshots (
    id              SERIAL PRIMARY KEY,
    snapshot_date   DATE NOT NULL DEFAULT CURRENT_DATE,
    asin            VARCHAR(10) NOT NULL,
    title           TEXT NOT NULL,
    short_name      VARCHAR(80),
    category        VARCHAR(20),
    price           NUMERIC(10,2),
    rating          NUMERIC(3,1),
    review_count    INTEGER,
    listing_rank    INTEGER,
    star_5          SMALLINT,  -- percentage
    star_4          SMALLINT,
    star_3          SMALLINT,
    star_2          SMALLINT,
    star_1          SMALLINT,
    bad_rate        SMALLINT GENERATED ALWAYS AS (star_2 + star_1) STORED,
    bsr             INTEGER,          -- Best Seller Rank (nullable until implemented)
    first_review_date DATE,            -- (nullable until implemented)
    negative_profile TEXT,             -- place holder for LLM-summarized negative profiles
    product_url     TEXT,
    product_intro   TEXT,
    source          VARCHAR(20) DEFAULT 'bestseller',  -- 'bestseller' or 'search'
    created_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (snapshot_date, asin, source)
);

CREATE INDEX IF NOT EXISTS idx_snapshots_asin ON product_snapshots(asin);
CREATE INDEX IF NOT EXISTS idx_snapshots_date ON product_snapshots(snapshot_date);
CREATE INDEX IF NOT EXISTS idx_snapshots_source ON product_snapshots(source);
CREATE INDEX IF NOT EXISTS idx_snapshots_listing_rank ON product_snapshots(listing_rank);

ALTER TABLE product_snapshots
    ADD COLUMN IF NOT EXISTS listing_rank INTEGER;
ALTER TABLE product_snapshots
    ADD COLUMN IF NOT EXISTS product_url TEXT;
ALTER TABLE product_snapshots
    ADD COLUMN IF NOT EXISTS product_intro TEXT;

CREATE TABLE IF NOT EXISTS negative_reviews (
    id              SERIAL PRIMARY KEY,
    snapshot_date   DATE NOT NULL DEFAULT CURRENT_DATE,
    asin            VARCHAR(10) NOT NULL,
    review_id       VARCHAR(30) NOT NULL,
    rating          SMALLINT,
    title           TEXT,
    content         TEXT,
    review_date     DATE,
    language        VARCHAR(10),
    country         VARCHAR(10) DEFAULT 'ES',
    created_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

ALTER TABLE negative_reviews
    ADD COLUMN IF NOT EXISTS country VARCHAR(10) DEFAULT 'ES';

CREATE UNIQUE INDEX IF NOT EXISTS idx_neg_reviews_asin_review
    ON negative_reviews(snapshot_date, asin, review_id);
CREATE INDEX IF NOT EXISTS idx_neg_reviews_asin ON negative_reviews(asin);
CREATE INDEX IF NOT EXISTS idx_neg_reviews_date ON negative_reviews(snapshot_date);
