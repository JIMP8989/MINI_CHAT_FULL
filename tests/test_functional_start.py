"""Synthetic packaging and resume regressions; real Windows launch remains CI/physical."""
from pathlib import Path
import os
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import functional_start as f
from package_release import build
import test_package_release as fixture_package


class FunctionalTests(unittest.TestCase):
    def fixture(self, d):
        p, exe, cpu = fixture_package.PackageTests().fixture(d)
        archive = p / "candidate.zip"
        row = build(exe, cpu, None, archive, "a" * 64)
        return p, archive, row["sha256"]

    def synthetic_install(self, archive, app, sha):
        f.verify_candidate(archive, sha)
        with zipfile.ZipFile(archive) as z:
            z.extractall(app)  # only controlled synthetic fixture

    def test_exact_resume_unicode_and_preservation(self):
        with tempfile.TemporaryDirectory(prefix="Javier Iván Moya ") as d:
            p, archive, sha = self.fixture(d)
            lab = p / "Prueba local"
            with patch.object(f, "install", self.synthetic_install):
                one = f.stage(archive, sha, "a"*64, lab)
                data = Path(one["data"]); data.mkdir(parents=True); (data/"history.sqlite3").write_bytes(b"synthetic")
                two = f.stage(archive, sha, "a"*64, lab)
            self.assertEqual(one, two)
            self.assertEqual((data/"history.sqlite3").read_bytes(), b"synthetic")
            self.assertTrue((Path(one["app"])/f.MARKER).is_file())
            self.assertEqual(one["physical_certification"], "NOT_RUN")

    def test_wrong_sha_or_revision_never_creates_destination(self):
        with tempfile.TemporaryDirectory() as d:
            p, archive, sha = self.fixture(d); lab=p/"lab"
            for h,s in [("b"*64,sha),("a"*64,"0"*64)]:
                with self.assertRaises(ValueError): f.stage(archive,s,h,lab)
                self.assertFalse(lab.exists())

    def test_existing_unknown_or_tampered_candidate_preserved(self):
        with tempfile.TemporaryDirectory() as d:
            p, archive, sha = self.fixture(d); lab=p/"existing"; lab.mkdir()
            marker=lab/"keep"; marker.write_bytes(b"keep")
            with self.assertRaises(OSError): f.stage(archive,sha,"a"*64,lab)
            self.assertEqual(marker.read_bytes(),b"keep")
            with patch.object(f,"install",self.synthetic_install):
                row=f.stage(archive,sha,"a"*64,p/"lab")
            exe=Path(row["app"])/"mini-chat-full.exe";exe.write_bytes(b"altered")
            with self.assertRaises(ValueError):f.stage(archive,sha,"a"*64,p/"lab")
            self.assertEqual(exe.read_bytes(),b"altered")

    def test_unexpected_dll_refused_and_child_environment_scoped(self):
        with tempfile.TemporaryDirectory() as d:
            p, archive, sha = self.fixture(d); lab=p/"lab"
            with patch.object(f,"install",self.synthetic_install):
                row=f.stage(archive,sha,"a"*64,lab)
            with patch.dict(os.environ,{"webview2_user_data_folder":"unsafe","MCF_TEST_SESSION":"outside"}):
                env=f.child_env(row)
                self.assertEqual(env["MCF_TEST_SESSION"],row["session"])
                self.assertEqual(env["WEBVIEW2_USER_DATA_FOLDER"], str(Path(row["data"])/"webview"))
            (Path(row["app"])/"unknown.dll").write_bytes(b"fixture")
            with self.assertRaises(ValueError):f.stage(archive,sha,"a"*64,lab)


if __name__ == "__main__":
    unittest.main()
