-- A forgotten value must not be re-proposed by automatic extraction.
-- No body, evidence, embedding, or personal identifier is retained.
-- Also stores domain-separated digests of removed random note IDs for backup recovery.
-- Digests are not anonymization; full clear removes this table's rows too.
CREATE TABLE memory_tombstones(
 norm_hash TEXT PRIMARY KEY CHECK(length(norm_hash)=64),
 deleted_at INTEGER NOT NULL
);
