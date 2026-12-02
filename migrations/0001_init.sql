BEGIN;

CREATE TABLE source (
  id          bigserial PRIMARY KEY,
  kind        text NOT NULL,
  url         text,
  credibility smallint CHECK (credibility BETWEEN 1 AND 5),
  legal_basis text NOT NULL
);

CREATE TABLE document (
  id            bigserial PRIMARY KEY,
  source_id     bigint NOT NULL REFERENCES source,
  lang          text NOT NULL CHECK (lang IN ('fa','ar','en')),
  published_at  timestamptz NOT NULL,
  body_raw      text NOT NULL,
  body_search   text NOT NULL,
  simhash       bit(64),
  snapshot_uri  text NOT NULL,
  snapshot_hash bytea NOT NULL,
  synthetic     boolean NOT NULL DEFAULT false,
  normalizer_v  text NOT NULL
);
CREATE INDEX ON document (lang, published_at DESC);
CREATE INDEX ON document USING hash (simhash);

CREATE TABLE meme_unit (
  id          bigserial PRIMARY KEY,
  template_id bigint,
  canonical   text NOT NULL,
  first_seen  timestamptz NOT NULL
);

CREATE TABLE meme_variant (
  id           bigserial PRIMARY KEY,
  meme_unit_id bigint NOT NULL REFERENCES meme_unit,
  lang         text NOT NULL CHECK (lang IN ('fa','ar','en')),
  surface      text NOT NULL,
  phash        bit(64),
  UNIQUE (meme_unit_id, lang)
);

CREATE TABLE meme_instance (
  id             bigserial PRIMARY KEY,
  meme_variant_id bigint NOT NULL REFERENCES meme_variant,
  document_id    bigint NOT NULL REFERENCES document,
  seen_at        timestamptz NOT NULL
);
CREATE INDEX ON meme_instance (document_id);

CREATE TABLE vector (
  id           text PRIMARY KEY,
  family       text NOT NULL,
  definition   text NOT NULL,
  dim_c        smallint NOT NULL,
  dim_p        smallint NOT NULL,
  dim_s        smallint NOT NULL,
  alpha_current numeric(4,3),
  active       boolean NOT NULL DEFAULT true
);

CREATE TABLE classification (
  id               bigserial PRIMARY KEY,
  meme_instance_id bigint NOT NULL REFERENCES meme_instance,
  vector_id        text NOT NULL REFERENCES vector,
  p_raw            numeric(4,3) NOT NULL,
  p_calibrated     numeric(4,3) NOT NULL,
  method           text NOT NULL CHECK (method IN ('rule','knn','llm','human')),
  model_version    text NOT NULL,
  abstained        boolean NOT NULL DEFAULT false
);
CREATE INDEX ON classification (vector_id, p_calibrated DESC);

CREATE TABLE target_process (id smallint PRIMARY KEY, label text NOT NULL);
INSERT INTO target_process VALUES
  (1,'انتخاب توجه'),(2,'کنترل و حافظه'),(3,'وزن‌دهی شواهد'),
  (4,'رمزگذاری و دوام'),(5,'کالیبراسیون اطمینان'),(6,'حلقهٔ پاداش');

CREATE TABLE operation (
  id           bigserial PRIMARY KEY,
  window_start timestamptz NOT NULL,
  window_end   timestamptz NOT NULL,
  actor_id     bigint,
  CHECK (window_end > window_start)
);

CREATE TABLE trap (
  id           bigserial PRIMARY KEY,
  operation_id bigint NOT NULL REFERENCES operation,
  r_imm numeric, c_delay numeric, grad_r numeric,
  k_lock numeric, h_barrier numeric, exit_cost numeric,
  a_signal numeric,
  ti numeric, ti_organic numeric, ti_geo numeric,
  eta numeric, eta_ci_low numeric, eta_ci_high numeric,
  stage text CHECK (stage IN ('seeding','consolidation','stabilization')),
  archetype text,
  created_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE evidence (
  id           bigserial PRIMARY KEY,
  operation_id bigint NOT NULL REFERENCES operation,
  level        text NOT NULL CHECK (level IN ('E0','E1','E2','E3','E4','E5')),
  artifact_uri text NOT NULL,
  rater_id     text,
  recorded_at  timestamptz NOT NULL DEFAULT now(),
  UNIQUE (operation_id, level)
);

CREATE TABLE prediction (
  id           bigserial PRIMARY KEY,
  operation_id bigint NOT NULL REFERENCES operation,
  claim        text NOT NULL,
  horizon_days int NOT NULL,
  threshold    jsonb NOT NULL,
  made_at      timestamptz NOT NULL DEFAULT now(),
  outcome      text,
  scored_at    timestamptz
);

CREATE TABLE calibration_run (
  id           bigserial PRIMARY KEY,
  kind         text NOT NULL,
  lang         text,
  params       jsonb NOT NULL,
  metric       numeric,
  created_at   timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE audit_log (
  id      bigserial PRIMARY KEY,
  actor   text NOT NULL,
  action  text NOT NULL,
  payload jsonb NOT NULL,
  at      timestamptz NOT NULL DEFAULT now()
);

COMMIT;