-- v6: derived formal observation index, restricted to approved note versions.
-- A source is never inferred to have been true merely because it was known.
-- Times are UTC microseconds, with half-open intervals [start,end). NULL valid
-- bounds mean no explicit real-world validity was established by this compiler.
-- Sources are not copied; exact evidence resides in the canonical note/revision.
CREATE TABLE memory_schema_migrations(
 version INTEGER PRIMARY KEY CHECK(version=6),
 sha256 TEXT NOT NULL CHECK(length(sha256)=64 AND sha256 NOT GLOB '*[^0-9a-f]*'),
 applied_at INTEGER NOT NULL CHECK(applied_at>=0)
) STRICT;

CREATE TABLE memory_formal_current(
 memory_id TEXT PRIMARY KEY NOT NULL REFERENCES memories(id) ON DELETE CASCADE,
 source_sha256 TEXT NOT NULL CHECK(length(source_sha256)=64 AND source_sha256 NOT GLOB '*[^0-9a-f]*'),
 claim_json TEXT CHECK(claim_json IS NULL OR (length(CAST(claim_json AS BLOB)) BETWEEN 2 AND 8192)),
 extractor TEXT NOT NULL CHECK(extractor='mcf-literal-formal-v1'),
 schema_version INTEGER NOT NULL CHECK(schema_version=1),
 known_from INTEGER NOT NULL CHECK(known_from>=0),
 valid_from INTEGER,
 valid_to INTEGER,
 CHECK(valid_from IS NULL OR valid_from>=0),
 CHECK(valid_to IS NULL OR valid_to>=0),
 CHECK(valid_from IS NULL OR valid_to IS NULL OR valid_from<valid_to)
) STRICT;

CREATE TABLE memory_formal_history(
 revision_id TEXT PRIMARY KEY NOT NULL REFERENCES memory_revisions(revision_id) ON DELETE CASCADE,
 source_sha256 TEXT NOT NULL CHECK(length(source_sha256)=64 AND source_sha256 NOT GLOB '*[^0-9a-f]*'),
 claim_json TEXT CHECK(claim_json IS NULL OR (length(CAST(claim_json AS BLOB)) BETWEEN 2 AND 8192)),
 extractor TEXT NOT NULL CHECK(extractor='mcf-literal-formal-v1'),
 schema_version INTEGER NOT NULL CHECK(schema_version=1),
 known_from INTEGER NOT NULL CHECK(known_from>=0),
 known_to INTEGER NOT NULL CHECK(known_to>known_from),
 valid_from INTEGER,
 valid_to INTEGER,
 CHECK(valid_from IS NULL OR valid_from>=0),
 CHECK(valid_to IS NULL OR valid_to>=0),
 CHECK(valid_from IS NULL OR valid_to IS NULL OR valid_from<valid_to)
) STRICT;
