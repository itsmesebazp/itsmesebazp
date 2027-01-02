-- CRM / prospect database schema for Opportunity 01 (Governed AI Academy)
-- Target: SQLite for prototyping (tools/lead_scoring.py), Postgres in production.
-- Data minimisation: business contact data only; no personal social profiles, no purchased lists.

PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS accounts (
  account_id        INTEGER PRIMARY KEY,
  company_name      TEXT NOT NULL,
  website           TEXT,
  industry          TEXT,                 -- e.g. 'hr_tech','fintech','insurtech','saas','health_tech','public_sector'
  hq_country        TEXT,
  hq_region         TEXT,                 -- e.g. 'CO','NY','EU-DE'
  employee_band     TEXT,                 -- '1-99','100-499','500-1999','2000+'
  sells_into_eu     INTEGER DEFAULT 0,    -- evidence-based flag (0/1)
  consequential_use TEXT,                 -- 'hiring','lending','insurance','housing','none','unknown'
  training_need     TEXT,                 -- free text, must cite evidence
  est_audience      INTEGER,              -- estimated learners
  source_url        TEXT NOT NULL,        -- where the evidence was found
  discovered_at     TEXT NOT NULL,        -- ISO date
  discovered_by     TEXT NOT NULL,        -- 'job_J01_jobs','job_J02_news','inbound','manual'
  lead_score        INTEGER,
  lead_tier         TEXT CHECK (lead_tier IN ('HOT','WARM','COLD')),
  do_not_contact    INTEGER DEFAULT 0,
  UNIQUE (company_name, website)
);

-- Each scoring input is a row of evidence; no evidence row => no points (no invented intent).
CREATE TABLE IF NOT EXISTS evidence (
  evidence_id   INTEGER PRIMARY KEY,
  account_id    INTEGER NOT NULL REFERENCES accounts(account_id),
  signal        TEXT NOT NULL CHECK (signal IN (
                  'job_posting_ai_governance','job_posting_privacy_ai','eu_market_presence',
                  'consequential_decision_ai','colorado_or_nyc_exposure','iso42001_pursuit',
                  'recent_funding_or_expansion','ai_product_launch','existing_privacy_program',
                  'public_procurement_notice','inbound_interest')),
  detail        TEXT NOT NULL,
  source_url    TEXT NOT NULL,
  observed_at   TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS contacts (
  contact_id      INTEGER PRIMARY KEY,
  account_id      INTEGER NOT NULL REFERENCES accounts(account_id),
  role_title      TEXT NOT NULL,          -- 'Head of Privacy', 'General Counsel', ...
  full_name       TEXT,                   -- only if publicly listed in a business capacity
  business_email  TEXT,                   -- role or published business address only
  email_verified  INTEGER DEFAULT 0,
  source_url      TEXT NOT NULL,
  lawful_basis    TEXT NOT NULL CHECK (lawful_basis IN ('legitimate_interest_b2b','consent','existing_customer')),
  lia_reference   TEXT,                   -- legitimate-interest assessment ID (required for EU/UK)
  jurisdiction    TEXT NOT NULL,          -- drives outreach rules (US CAN-SPAM; EU/UK ePrivacy)
  created_at      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS suppression (
  email        TEXT PRIMARY KEY,
  reason       TEXT NOT NULL,             -- 'unsubscribe','bounce','complaint','request_erasure'
  received_at  TEXT NOT NULL,
  processed_at TEXT                       -- must be <= 10 business days after received (CAN-SPAM)
);

CREATE TABLE IF NOT EXISTS campaigns (
  campaign_id     INTEGER PRIMARY KEY,
  name            TEXT NOT NULL,
  segment         TEXT NOT NULL,
  message_version TEXT NOT NULL,
  claims_check_id TEXT NOT NULL,          -- claims-register review ID (17_LEGAL)
  approved_by     TEXT,                   -- human approver; NULL => cannot send
  approved_at     TEXT,
  daily_cap       INTEGER DEFAULT 50
);

CREATE TABLE IF NOT EXISTS outreach (
  outreach_id   INTEGER PRIMARY KEY,
  campaign_id   INTEGER NOT NULL REFERENCES campaigns(campaign_id),
  contact_id    INTEGER NOT NULL REFERENCES contacts(contact_id),
  step          INTEGER NOT NULL,
  status        TEXT NOT NULL CHECK (status IN ('drafted','approved','sent','replied','bounced','unsubscribed','blocked')),
  sent_at       TEXT,
  blocked_reason TEXT
);

CREATE TABLE IF NOT EXISTS opportunities (
  opp_id        INTEGER PRIMARY KEY,
  account_id    INTEGER NOT NULL REFERENCES accounts(account_id),
  stage         TEXT NOT NULL CHECK (stage IN (
                 '01_discovered','02_qualified','03_contact_verified','04_outreach_prepared',
                 '05_outreach_sent','06_responded','07_needs_identified','08_proposal_sent',
                 '09_proposal_accepted','10_paid','11_enrolled','12_completed','13_followup_upsell',
                 'lost')),
  products      TEXT,                     -- 'P1x4,P2x150'
  amount_usd    REAL,
  discount_pct  REAL DEFAULT 0,
  needs_human_approval INTEGER DEFAULT 0, -- set when discount > policy or non-standard terms
  approved_by   TEXT,
  updated_at    TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS learners (
  learner_id    INTEGER PRIMARY KEY,
  account_id    INTEGER REFERENCES accounts(account_id),  -- NULL for individual buyers
  email         TEXT NOT NULL UNIQUE,
  full_name     TEXT NOT NULL,
  role_track    TEXT,
  created_at    TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS enrollments (
  enrollment_id INTEGER PRIMARY KEY,
  learner_id    INTEGER NOT NULL REFERENCES learners(learner_id),
  product       TEXT NOT NULL CHECK (product IN ('P1','P2','P3','P4')),
  course_version TEXT NOT NULL,
  enrolled_at   TEXT NOT NULL,
  completed_at  TEXT,
  final_score   REAL,
  artefacts_passed INTEGER DEFAULT 0,
  refresh_due   TEXT
);

CREATE TABLE IF NOT EXISTS certificates (
  cert_id       TEXT PRIMARY KEY,         -- e.g. GAA-P1-2026-7F3K9Q
  enrollment_id INTEGER NOT NULL UNIQUE REFERENCES enrollments(enrollment_id),
  cert_type     TEXT NOT NULL CHECK (cert_type = 'COMPLETION'),  -- only type we are authorised to issue
  issued_at     TEXT NOT NULL,
  signature     TEXT NOT NULL,            -- HMAC over canonical payload
  revoked_at    TEXT,
  revoke_reason TEXT
);

CREATE TABLE IF NOT EXISTS audit_log (
  id         INTEGER PRIMARY KEY,
  at         TEXT NOT NULL,
  actor      TEXT NOT NULL,               -- 'ai:job_J05', 'human:<email>'
  action     TEXT NOT NULL,
  entity     TEXT NOT NULL,
  detail     TEXT
);
