"""Small hostile archive fixtures; actual 400-file intake is separately executed."""
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest
import warnings
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools/certification"))
from audit_upstream import audit, PREFIX, EXTRAS


class IntakeTests(unittest.TestCase):
    def fixture(self, directory, *, corrupt=False, extra=None, duplicate=False):
        data = b"original upstream source\n"
        path = "upstream/example/source/script.py"
        row = {"path": "script.py", "archive_path": path, "repo": "example/source",
               "commit": "a" * 40, "kind": "source", "mode": "100644",
               "size": len(data), "sha256": hashlib.sha256(data).hexdigest(),
               "sha": hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()}
        manifest = json.dumps({"schema_version": 1, "sources": [
            {"repo": "example/source", "commit": row["commit"], "files": [row]}
        ]}).encode()
        archive = directory / "test.zip"
        with zipfile.ZipFile(archive, "w") as z:
            for name in sorted(EXTRAS):
                z.writestr(name, manifest if name.endswith("MANIFEST.json") else b"not executed")
            z.writestr(PREFIX + path, b"Z" + data[1:] if corrupt else data)
            if extra:
                z.writestr(extra, b"unmanifested")
            if duplicate:
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore", UserWarning)
                    z.writestr(PREFIX + path, data)
        lock = {"archive_sha256": hashlib.sha256(archive.read_bytes()).hexdigest(),
                "manifest_sha256": hashlib.sha256(manifest).hexdigest(), "manifest_schema": 1,
                "repositories": {"example/source": {"commit": row["commit"], "files": 1,
                                                   "disposition": "REFERENCE_ONLY"}},
                "original_files": 1, "counts": {"source": 1, "license": 0},
                "original_bytes": len(data)}
        return archive, lock

    def test_exact_original(self):
        with tempfile.TemporaryDirectory() as d:
            path, lock = self.fixture(Path(d))
            result = audit(path, lock)
            self.assertEqual(result["status"], "PASS_ARCHIVE_INTEGRITY")
            self.assertEqual(result["original_files"], 1)
            self.assertEqual(result["files"][0]["disposition"], "REFERENCE_ONLY")

    def test_materialize_preserves_original_and_receipt(self):
        with tempfile.TemporaryDirectory() as d:
            parent=Path(d)
            path,lock=self.fixture(parent)
            result=audit(path,lock,evidence_root=parent/"evidence")
            target=Path(result["evidence_directory"])
            self.assertEqual(result["materialized_files"],1)
            self.assertEqual((target/"example/source/script.py").read_bytes(),b"original upstream source\n")
            self.assertEqual(json.loads((target/"SOURCE_RECEIPT.json").read_text()),result)
            second=audit(path,lock,evidence_root=parent/"evidence")
            self.assertNotEqual(second["evidence_directory"],str(target))

    def test_verify_all_before_materializing(self):
        with tempfile.TemporaryDirectory() as d:
            parent=Path(d)
            path,lock=self.fixture(parent,corrupt=True)
            with self.assertRaises(ValueError):audit(path,lock,evidence_root=parent/"evidence")
            self.assertFalse((parent/"evidence").exists())

    def test_unsafe_windows_paths_before_materialization(self):
        for extra in ("CON.py","x./abc","LPT1.txt","x /abc","script.py/child","UPSTREAM/other/a"):
            with self.subTest(extra=extra), tempfile.TemporaryDirectory() as d:
                parent=Path(d)
                name=PREFIX+("upstream/example/source/"+extra if not extra.startswith("UPSTREAM") else extra)
                path,lock=self.fixture(parent,extra=name)
                with self.assertRaises(ValueError):audit(path,lock,evidence_root=parent/"evidence")
                self.assertFalse((parent/"evidence").exists())

    def test_outer_hash_mismatch(self):
        with tempfile.TemporaryDirectory() as d:
            path, lock = self.fixture(Path(d))
            lock["archive_sha256"] = "0" * 64
            with self.assertRaisesRegex(ValueError, "archive SHA256"):
                audit(path, lock)

    def test_inner_hash_mismatch_even_with_matching_archive_hash(self):
        with tempfile.TemporaryDirectory() as d:
            path, lock = self.fixture(Path(d), corrupt=True)
            with self.assertRaisesRegex(ValueError, "original content mismatch"):
                audit(path, lock)

    def test_reject_unmanifested_traversal_and_case_collision(self):
        for extra in (PREFIX + "unexpected.py", PREFIX + "../outside", PREFIX + "UPSTREAM/example/source/script.py"):
            with self.subTest(extra=extra), tempfile.TemporaryDirectory() as d:
                path, lock = self.fixture(Path(d), extra=extra)
                with self.assertRaises(ValueError):
                    audit(path, lock)

    def test_duplicate_member(self):
        with tempfile.TemporaryDirectory() as d:
            path, lock = self.fixture(Path(d), duplicate=True)
            with self.assertRaisesRegex(ValueError, "duplicate"):
                audit(path, lock)

    def test_manifest_revision_mismatch(self):
        with tempfile.TemporaryDirectory() as d:
            path, lock = self.fixture(Path(d))
            lock["repositories"]["example/source"]["commit"] = "b" * 40
            with self.assertRaisesRegex(ValueError, "revision/count"):
                audit(path, lock)
