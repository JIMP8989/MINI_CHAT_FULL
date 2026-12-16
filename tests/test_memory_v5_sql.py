"""Test actual additive migration SQL, not a simulated replacement memory schema."""
import pathlib
import sqlite3
import unittest

ROOT=pathlib.Path(__file__).resolve().parents[1]/"src-tauri"/"src"

@unittest.skipIf(sqlite3.sqlite_version_info<(3,42,0),"local SQLite lacks FTS secure-delete support")
class MemoryV5Sql(unittest.TestCase):
    def test_v4_data_preserved_by_v5_additive_migration(self):
        c=sqlite3.connect(":memory:")
        c.execute("PRAGMA foreign_keys=ON")
        c.execute("PRAGMA secure_delete=ON")
        for n in (2,3,4):
            c.executescript((ROOT/f"memory_v{n}.sql").read_text(encoding="utf-8"))
        c.execute("INSERT INTO memories(id,text,category,importance,relevant_only,norm_hash,source,created_at,updated_at) VALUES(?,?,?,?,?,?,?,?,?)",
                  ("old","Preserved synthetic note","general",3,1,"a"*64,"user",1,1))
        c.execute("PRAGMA user_version=4")
        c.commit()
        c.executescript("BEGIN IMMEDIATE;\n"+(ROOT/"memory_v5.sql").read_text(encoding="utf-8")+"\nPRAGMA user_version=5; COMMIT;")
        self.assertEqual(c.execute("PRAGMA user_version").fetchone(),(5,))
        self.assertEqual(c.execute("SELECT id,text FROM memories").fetchall(),[("old","Preserved synthetic note")])
        self.assertEqual(c.execute("SELECT count(*) FROM memory_tombstones").fetchone(),(0,))
        with self.assertRaises(sqlite3.IntegrityError):
            c.execute("INSERT INTO memory_tombstones VALUES('bad',1)")
        c.execute("INSERT INTO memory_tombstones VALUES(?,?)",("b"*64,1))
        self.assertEqual(c.execute("SELECT count(*) FROM memory_tombstones").fetchone(),(1,))
        c.execute("INSERT INTO memories_fts(memories_fts,rank) VALUES('integrity-check',1)")
        c.close()
