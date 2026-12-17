"""Observed LAB replay, not a new semantic acceptance gate."""
import importlib.util
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("memory_propositional_lab", ROOT / "tools/memory_propositional_lab.py")
lab = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lab)
LabTests = lab.LabTests


class ReplayTests(unittest.TestCase):
    def test_observed_replay(self):
        report = lab.replay(ROOT / "tests/fixtures/memory_eval_holdout_v3.json",
                            ROOT / "tests/fixtures/memory_propositional_lab_v3.json")
        self.assertEqual(report["scope"], "OBSERVED_SINGLE_ANNOTATOR_ORACLE_NOT_BLIND")
        self.assertEqual(report["reader"], "NOT_RUN")
        self.assertEqual(report["automatic_extraction"], "NOT_RUN")
        self.assertEqual(report["metrics"]["full_pool"]["hit"], 97)
        self.assertEqual(report["metrics"]["full_pool"]["rej"], 75)

    def test_wrong_fixture_fails_closed(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "fixture.json"
            path.write_text("{}", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "fixture hash mismatch"):
                lab.replay(path, path)
