"""Actual schema tests, not a simulation of Rust transaction code."""
import sqlite3, tempfile, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]/'src-tauri/src'
@unittest.skipIf(sqlite3.sqlite_version_info<(3,54,0),'SQLite below product minimum')
class SchemaV4(unittest.TestCase):
    def test_pending_is_not_indexed_and_purge_removes_actual_bytes(self):
        with tempfile.TemporaryDirectory() as temp:
            file=Path(temp)/'memory.sqlite3'
            c=sqlite3.connect(file)
            c.executescript("PRAGMA trusted_schema=OFF; PRAGMA secure_delete=ON; PRAGMA foreign_keys=ON;"+(ROOT/'memory_v2.sql').read_text()+(ROOT/'memory_v3.sql').read_text()+(ROOT/'memory_v4.sql').read_text())
            marker='MCFZEBRAQUARTZ7781'
            c.execute("INSERT INTO memory_candidates VALUES(?,?,?,?,?,?,?,?,?)",('pending',marker,marker,'general',3,5,'gguf','hash',100))
            c.commit()
            self.assertIn(marker.encode(),file.read_bytes())
            self.assertEqual(c.execute("SELECT count(*) FROM memories").fetchone(),(0,))
            self.assertEqual(c.execute("SELECT rowid FROM memories_fts WHERE memories_fts MATCH ?",(marker,)).fetchall(),[])
            with self.assertRaises(sqlite3.IntegrityError):
                c.execute("INSERT INTO memory_candidates VALUES(?,?,?,?,?,?,?,?,?)",('duplicate',marker,marker,'general',3,5,'gguf','hash',100))
            c.rollback()
            c.execute("DELETE FROM memory_candidates");c.commit()
            c.execute("VACUUM");c.close()
            self.assertNotIn(marker.encode(),file.read_bytes())
