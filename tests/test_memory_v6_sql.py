"""Exercise actual repository migration SQL with SQLite, not Rust runtime wiring."""
import hashlib
import pathlib
import sqlite3
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1] / "src-tauri" / "src"


@unittest.skipIf(sqlite3.sqlite_version_info < (3, 42, 0),
                 "SQLite lacks the existing FTS secure-delete requirement")
class MemoryV6Sql(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.db.execute("PRAGMA foreign_keys=ON")
        self.db.execute("PRAGMA secure_delete=ON")
        for version in (2, 3, 4, 5):
            self.db.executescript((ROOT / f"memory_v{version}.sql").read_text(encoding="utf-8"))
        self.db.execute("PRAGMA user_version=5")
        self.db.execute(
            "INSERT INTO memories(id,text,category,importance,relevant_only,norm_hash,source,created_at,updated_at)"
            " VALUES(?,?,?,?,?,?,?,?,?)",
            ("note", "Mi laptop tiene 16 GB de RAM", "general", 3, 1, "a" * 64, "user", 1, 1),
        )
        self.db.execute("INSERT INTO memory_tombstones VALUES(?,1)", ("b" * 64,))
        self.db.commit()
        self.sql = (ROOT / "memory_v6.sql").read_text(encoding="utf-8")

    def tearDown(self):
        self.db.close()

    def migrate(self):
        self.db.executescript("BEGIN IMMEDIATE;\n" + self.sql)
        self.db.execute("INSERT INTO memory_schema_migrations VALUES(6,?,1)",
                        (hashlib.sha256(self.sql.encode()).hexdigest(),))
        self.db.execute("PRAGMA user_version=6")
        self.db.commit()

    def current(self):
        self.db.execute(
            "INSERT INTO memory_formal_current VALUES(?,?,?,?,?,?,?,?)",
            ("note", "c" * 64, '{"test_claim":true}', "mcf-literal-formal-v1", 1, 10, None, None),
        )

    def history(self):
        self.db.execute("INSERT INTO memory_revisions VALUES(?,?,?,?,?,?,?)",
                        ("revision", "note", "old source", "general", 3, 1, 2))
        self.db.execute(
            "INSERT INTO memory_formal_history VALUES(?,?,?,?,?,?,?,?,?)",
            ("revision", "d" * 64, '{"test_claim":true}', "mcf-literal-formal-v1", 1, 5, 10, None, None),
        )

    def test_migration_preserves_sources_revocations_and_fts(self):
        self.migrate()
        self.assertEqual(self.db.execute("PRAGMA user_version").fetchone(), (6,))
        self.assertEqual(self.db.execute("SELECT id,text FROM memories").fetchall(),
                         [("note", "Mi laptop tiene 16 GB de RAM")])
        self.assertEqual(self.db.execute("SELECT norm_hash FROM memory_tombstones").fetchall(), [("b" * 64,)])
        self.assertEqual(self.db.execute("SELECT sha256 FROM memory_schema_migrations").fetchone(),
                         (hashlib.sha256(self.sql.encode()).hexdigest(),))
        self.db.execute("INSERT INTO memories_fts(memories_fts,rank) VALUES('integrity-check',1)")

    def test_invalid_interval_source_identity_and_checksum_rejected(self):
        self.migrate()
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute("INSERT INTO memory_formal_current VALUES(?,?,?,?,?,?,?,?)",
                            ("nonexistent", "c" * 64, None, "mcf-literal-formal-v1", 1, 10, None, None))
        self.current()
        self.history()
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute("UPDATE memory_formal_current SET source_sha256=?", ("G" * 64,))
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute("UPDATE memory_formal_current SET valid_from=5,valid_to=5")
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute("UPDATE memory_formal_history SET known_to=known_from")
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute("UPDATE memory_schema_migrations SET sha256='bad'")
        self.assertEqual(self.db.execute("SELECT known_to FROM memory_formal_history").fetchone(), (10,))

    def test_delete_approved_source_and_revision_cascade(self):
        self.migrate()
        self.current()
        self.history()
        self.assertEqual(self.db.execute("SELECT count(*) FROM memory_formal_current").fetchone(), (1,))
        self.assertEqual(self.db.execute("SELECT count(*) FROM memory_formal_history").fetchone(), (1,))
        self.db.execute("DELETE FROM memory_revisions WHERE revision_id='revision'")
        self.assertEqual(self.db.execute("SELECT count(*) FROM memory_formal_history").fetchone(), (0,))
        self.history()
        self.db.execute("DELETE FROM memories WHERE id='note'")
        for table in ("memories", "memory_revisions", "memory_formal_current", "memory_formal_history"):
            self.assertEqual(self.db.execute(f"SELECT count(*) FROM {table}").fetchone(), (0,))
        self.assertEqual(self.db.execute("PRAGMA foreign_key_check").fetchall(), [])

    def test_failed_schema_migration_rolls_back(self):
        self.db.executescript("BEGIN IMMEDIATE;\n" + self.sql)
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute("INSERT INTO memory_schema_migrations VALUES(6,'bad',1)")
        self.db.rollback()
        self.assertEqual(self.db.execute("PRAGMA user_version").fetchone(), (5,))
        self.assertEqual(self.db.execute(
            "SELECT count(*) FROM sqlite_schema WHERE name LIKE 'memory_formal_%'").fetchone(), (0,))
        self.assertEqual(self.db.execute("SELECT count(*) FROM memories").fetchone(), (1,))


if __name__ == "__main__":
    unittest.main()
