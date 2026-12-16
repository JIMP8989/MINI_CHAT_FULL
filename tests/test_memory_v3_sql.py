import sqlite3
import tempfile
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]/'src-tauri/src'
@unittest.skipIf(sqlite3.sqlite_version_info<(3,54,0),'SQLite below product minimum')
class SchemaV3(unittest.TestCase):
    def test_migrate_and_purge_revisions_and_embeddings(self):
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp)/'memory.sqlite3'
            with sqlite3.connect(path) as c:
                c.executescript("PRAGMA trusted_schema=OFF; PRAGMA secure_delete=ON; PRAGMA foreign_keys=ON;"+(ROOT/'memory_v2.sql').read_text())
                c.execute("INSERT INTO memories(id,text,category,importance,relevant_only,norm_hash,source,created_at,updated_at) VALUES('id','oldMarker','general',3,1,'hash','user',1,1)")
                c.commit()
                c.executescript((ROOT/'memory_v3.sql').read_text())
                self.assertEqual(c.execute("SELECT v FROM memory_meta WHERE k='intelligent'").fetchone(),(0,))
                c.execute("INSERT INTO memory_revisions VALUES('rev','id','oldMarker','general',3,1,2)")
                c.execute("UPDATE memories SET text='newMarker' WHERE id='id'")
                self.assertEqual(c.execute("SELECT rowid FROM memories_fts WHERE memories_fts MATCH 'oldMarker'").fetchall(),[])
                c.execute("INSERT INTO memory_vectors VALUES(?,?,?,?)",('id','a'*64,'b'*64,bytes(1536)))
                c.execute("DELETE FROM memories WHERE id='id'")
                for table in ['memory_vectors','memory_revisions']:
                    self.assertEqual(c.execute(f'SELECT count(*) FROM {table}').fetchone(),(0,))
                c.execute("INSERT INTO memories_fts(memories_fts,rank) VALUES('integrity-check',1)")
            c.close()
            self.assertNotIn(b'oldMarker',path.read_bytes())
