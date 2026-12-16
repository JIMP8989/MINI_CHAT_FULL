-- Pending drafts are not memories and never participate in retrieval.
CREATE TABLE memory_candidates(
 id TEXT PRIMARY KEY,
 text TEXT NOT NULL CHECK(length(CAST(text AS BLOB)) BETWEEN 12 AND 512),
 evidence TEXT NOT NULL CHECK(length(CAST(evidence AS BLOB)) BETWEEN 12 AND 512),
 category TEXT NOT NULL CHECK(category IN ('general','preferencia','perfil','proyecto','hecho','instruccion','decision')),
 importance INTEGER NOT NULL CHECK(importance BETWEEN 1 AND 5),
 confidence INTEGER NOT NULL CHECK(confidence BETWEEN 3 AND 5),
 origin TEXT NOT NULL CHECK(origin IN ('gguf','explicit')),
 norm_hash TEXT NOT NULL UNIQUE,
 created_at INTEGER NOT NULL
);
CREATE INDEX memory_candidates_age ON memory_candidates(created_at);
