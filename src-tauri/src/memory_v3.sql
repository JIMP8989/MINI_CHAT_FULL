-- Revisions are retained only when the user explicitly approves "revise".
-- The current UUID remains stable. Revisions never enter FTS or inference.
CREATE TABLE memory_revisions(
 revision_id TEXT PRIMARY KEY,
 memory_id TEXT NOT NULL REFERENCES memories(id) ON DELETE CASCADE,
 text TEXT NOT NULL CHECK(length(CAST(text AS BLOB)) BETWEEN 1 AND 1024),
 category TEXT NOT NULL,
 importance INTEGER NOT NULL CHECK(importance BETWEEN 1 AND 5),
 relevant_only INTEGER NOT NULL CHECK(relevant_only IN (0,1)),
 revised_at INTEGER NOT NULL
);
CREATE INDEX memory_revision_owner ON memory_revisions(memory_id,revised_at DESC,revision_id);
INSERT INTO memory_meta VALUES('intelligent',0);
-- A single verified embedding space. Exact cosine scan is bounded to 2000 x 384.
CREATE TABLE memory_vectors(
 memory_id TEXT PRIMARY KEY REFERENCES memories(id) ON DELETE CASCADE,
 model_sha TEXT NOT NULL CHECK(length(model_sha)=64),
 note_hash TEXT NOT NULL CHECK(length(note_hash)=64),
 vector BLOB NOT NULL CHECK(length(vector)=1536)
);
