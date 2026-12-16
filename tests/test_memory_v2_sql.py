"""Actual bundled-style SQLite FTS5 schema integration (not Rust or physical E2E)."""
import sqlite3
import tempfile
import unittest
from pathlib import Path

SCHEMA = (Path(__file__).resolve().parents[1] / 'src-tauri/src/memory_v2.sql').read_text('utf-8')

@unittest.skipIf(sqlite3.sqlite_version_info < (3,54,0), 'SQLite < product minimum; Rust bundled tests remain authoritative')
class MemorySchemaTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='mcf-memory-v2-')
        self.path = Path(self.temp.name) / 'personal-memory.sqlite3'
        self.c = sqlite3.connect(self.path)
        self.c.executescript('PRAGMA trusted_schema=OFF; PRAGMA secure_delete=ON; PRAGMA foreign_keys=ON; PRAGMA journal_mode=DELETE;'+SCHEMA)

    def tearDown(self):
        self.c.close()
        self.temp.cleanup()

    def insert(self, uid, text, category='general', priority=3, scope=1):
        self.c.execute('INSERT INTO memories(id,text,category,importance,relevant_only,norm_hash,source,created_at,updated_at) VALUES(?,?,?,?,?,?,?,?,?)',
                       (uid,text,category,priority,scope,uid,'user',10,10))

    def search(self, expression):
        return self.c.execute('SELECT m.id,bm25(memories_fts,1.0,0.15) FROM memories_fts JOIN memories m ON m.rowid=memories_fts.rowid WHERE memories_fts MATCH ? ORDER BY bm25(memories_fts)',(expression,)).fetchall()

    def integrity(self):
        self.c.execute("INSERT INTO memories_fts(memories_fts,rank) VALUES('integrity-check',1)")

    def test_fts_accent_prefix_rank_and_update_delete(self):
        self.insert('a','Programación programación Rust','proyecto')
        self.insert('b','Programacion de aplicaciones en Python y JavaScript')
        self.insert('c','pizza')
        results=self.search('text : ("PROGRAMACION"*)')
        self.assertEqual({r[0] for r in results},{'a','b'})
        self.assertLessEqual(results[0][1],results[1][1])
        self.c.execute("UPDATE memories SET text='Cocina' WHERE id='a'")
        self.assertEqual([r[0] for r in self.search('text : ("programacion"*)')],['b'])
        self.c.execute("DELETE FROM memories WHERE id='b'")
        self.assertEqual(self.search('text : ("programacion"*)'),[])
        self.integrity()

    def test_stable_rowid_vacuum_and_external_content(self):
        self.insert('a','primer dato');self.insert('b','segundo dato')
        before=self.c.execute("SELECT rowid FROM memories WHERE id='b'").fetchone()
        self.c.execute("DELETE FROM memories WHERE id='a'");self.c.commit()
        self.c.execute('VACUUM')
        self.assertEqual(before,self.c.execute("SELECT rowid FROM memories WHERE id='b'").fetchone())
        self.assertEqual(self.search('text : ("segundo"*)')[0][0],'b')
        self.integrity()

    def test_usage_cascade_secure_delete_and_no_text_copy(self):
        marker='MCFUniqueSecretMarker947113'
        self.insert('a',marker);self.c.execute("INSERT INTO memory_usage(turn_id,memory_id,rank,chat_id,turn_index,ts) VALUES('turn','a',1,'chat',0,1)")
        self.c.commit()
        self.assertEqual(self.c.execute("SELECT v FROM memories_fts_config WHERE k='secure-delete'").fetchone(),(1,))
        self.c.execute("DELETE FROM memories WHERE id='a'")
        self.assertEqual(self.c.execute("SELECT count(*) FROM memory_usage").fetchone(),(0,))
        self.integrity();self.c.commit();self.c.close()
        # Observable logical deletion; scan this synthetic DB only, not a forensic guarantee.
        self.assertNotIn(marker.encode(),self.path.read_bytes())
        self.c=sqlite3.connect(self.path)
        self.assertEqual(self.search('text : ("MCFUniqueSecretMarker947113"*)'),[])

    def test_rollback_preserves_both_rows_and_index(self):
        self.insert('a','Rust local');self.insert('b','Rust local avanzado');self.c.commit()
        self.c.execute('BEGIN IMMEDIATE')
        self.c.execute("DELETE FROM memories WHERE id='b'")
        with self.assertRaises(sqlite3.IntegrityError):self.c.execute("UPDATE memories SET importance=99 WHERE id='a'")
        self.c.rollback()
        self.assertEqual(len(self.search('text : ("Rust"*)')),2)
        self.integrity()

    def test_metadata_and_constraints(self):
        self.assertEqual(self.c.execute('SELECT k,v FROM memory_meta ORDER BY k').fetchall(),[('enabled',1),('suggestions',0)])
        for category,priority,scope in [('bad',3,1),('general',9,1),('general',3,2)]:
            with self.assertRaises(sqlite3.IntegrityError):self.insert('a','text',category,priority,scope)
        with self.assertRaises(sqlite3.IntegrityError):self.insert('a','é'*513)
        self.assertEqual(self.c.execute('SELECT count(*) FROM memories').fetchone(),(0,))

if __name__=='__main__':unittest.main()
