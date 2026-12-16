-- A forgotten value must not be re-proposed by automatic extraction.
-- No body, evidence, embedding, or personal identifier is retained.
-- A normalized digest is not anonymization; full clear removes this table's rows too.
CREATE TABLE memory_tombstones(
 norm_hash TEXT PRIMARY KEY CHECK(length(norm_hash)=64),
 deleted_at INTEGER NOT NULL
);
