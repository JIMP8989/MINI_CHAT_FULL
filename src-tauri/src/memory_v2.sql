CREATE TABLE memory_meta(k TEXT PRIMARY KEY, v INTEGER NOT NULL CHECK(v IN (0,1)));
INSERT INTO memory_meta VALUES('enabled',1),('suggestions',0);
CREATE TABLE memories(
 rowid INTEGER PRIMARY KEY,
 id TEXT NOT NULL UNIQUE,
 text TEXT NOT NULL CHECK(length(CAST(text AS BLOB)) BETWEEN 1 AND 1024),
 category TEXT NOT NULL CHECK(category IN ('general','preferencia','perfil','proyecto','hecho','instruccion','decision')),
 importance INTEGER NOT NULL CHECK(importance BETWEEN 1 AND 5),
 relevant_only INTEGER NOT NULL CHECK(relevant_only IN (0,1)),
 norm_hash TEXT NOT NULL,
 source TEXT NOT NULL CHECK(source IN ('user','suggested','migrated')),
 created_at INTEGER NOT NULL,
 updated_at INTEGER NOT NULL,
 last_used_at INTEGER,
 use_count INTEGER NOT NULL DEFAULT 0 CHECK(use_count>=0)
);
CREATE INDEX memories_hash ON memories(norm_hash);
CREATE VIRTUAL TABLE memories_fts USING fts5(text, category, content='memories', content_rowid='rowid', tokenize='unicode61 remove_diacritics 2');
INSERT INTO memories_fts(memories_fts,rank) VALUES('secure-delete',1);
CREATE TRIGGER memories_ai AFTER INSERT ON memories BEGIN
 INSERT INTO memories_fts(rowid,text,category) VALUES(new.rowid,new.text,new.category);
END;
CREATE TRIGGER memories_ad AFTER DELETE ON memories BEGIN
 INSERT INTO memories_fts(memories_fts,rowid,text,category) VALUES('delete',old.rowid,old.text,old.category);
END;
CREATE TRIGGER memories_au AFTER UPDATE OF text,category ON memories BEGIN
 INSERT INTO memories_fts(memories_fts,rowid,text,category) VALUES('delete',old.rowid,old.text,old.category);
 INSERT INTO memories_fts(rowid,text,category) VALUES(new.rowid,new.text,new.category);
END;
CREATE TABLE memory_usage(
 turn_id TEXT NOT NULL,
 memory_id TEXT NOT NULL REFERENCES memories(id) ON DELETE CASCADE,
 rank INTEGER NOT NULL,
 chat_id TEXT,
 turn_index INTEGER,
 ts INTEGER NOT NULL,
 PRIMARY KEY(turn_id,memory_id)
);
CREATE INDEX memory_usage_recent ON memory_usage(ts DESC,turn_id);
