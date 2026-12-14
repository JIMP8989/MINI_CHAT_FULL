"""Fail-closed certification tests: synthetic fixtures do not certify hardware."""
import contextlib
import json
import pathlib
import sqlite3
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"tools/certification"))
import campaign
from evidence import (REQUIRED, check, digest, overall, read_json, receipt,
                      validate_identity, validate_probe, validate_receipt, write_new)
from desktop import snapshot_db, preserves, reject_missing_runtime
from physical import parse_offload_summary

IDENTITY = {"run_id": "a"*32, "git_head": "b"*64, "branch": "main",
            "profile": "PhysicalFull", "request_sha256": "c"*64,
            "candidate_sha256": "d"*64, "model_sha256": "e"*64,
            "runtime_revision": "f"*40, "lab_account_sha256": "1"*64}


class EvidenceTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = pathlib.Path(self.tmp.name)
        self.artifact = self.root/"preflight-observed.json"
        write_new(self.artifact, {"fixture": True})
        self.checks = [check(k, "PASS") for k in sorted(REQUIRED["preflight"])]

    def valid(self):
        return receipt(IDENTITY, "preflight", self.checks,
                       {self.artifact.name: digest(self.artifact)})

    def test_valid_structural_receipt(self):
        validate_receipt(self.valid(), IDENTITY, "preflight", self.root)

    def test_wrong_identity(self):
        for key in IDENTITY:
            changed = {**IDENTITY, key: "0"*64}
            with self.subTest(key=key), self.assertRaises(ValueError):
                validate_receipt(self.valid(), changed, "preflight", self.root)

    def test_sha1_or_sha256_git_only(self):
        validate_identity({**IDENTITY, "git_head": "a"*40})
        validate_identity(IDENTITY)
        with self.assertRaises(ValueError):
            validate_identity({**IDENTITY, "git_head": "a"*12})

    def test_missing_duplicate_checks(self):
        for checks in (self.checks[:-1], self.checks+[self.checks[0]]):
            value = receipt(IDENTITY, "preflight", checks, {self.artifact.name:digest(self.artifact)})
            with self.assertRaises(ValueError):
                validate_receipt(value, IDENTITY, "preflight", self.root)

    def test_skip_never_pass(self):
        for status in ("FAIL", "BLOCKED", "NOT_RUN", "NOT_APPLICABLE"):
            value = self.valid()
            value["checks"][0] = check(value["checks"][0]["id"], status)
            with self.assertRaises(ValueError):
                validate_receipt(value, IDENTITY, "preflight", self.root)
        self.assertEqual(overall([]), "BLOCKED")

    def test_artifact_missing_or_tampered(self):
        value = self.valid()
        self.artifact.write_text("changed")
        with self.assertRaises(ValueError):
            validate_receipt(value, IDENTITY, "preflight", self.root)
        value["artifacts"] = {}
        with self.assertRaises(ValueError):
            validate_receipt(value, IDENTITY, "preflight", self.root)

    def test_wrong_artifact_name(self):
        value = self.valid()
        value["artifacts"] = {"unrelated.json": digest(self.artifact)}
        with self.assertRaises(ValueError):
            validate_receipt(value, IDENTITY, "preflight", self.root)

    def test_no_overwrite(self):
        with self.assertRaises(FileExistsError):
            write_new(self.artifact, {"new": True})
        self.assertEqual(read_json(self.artifact), {"fixture": True})

    def test_json_rejects_duplicate_and_nan(self):
        for raw in ('{"a": 1,"a": 2}', '{"a":NaN}', '[]'):
            self.artifact.write_text(raw)
            with self.assertRaises(ValueError):
                read_json(self.artifact)

    def test_request_digest_binds_all_fields(self):
        self.assertEqual(campaign.request_digest({"b": 1, "a": 2}),
                         campaign.request_digest({"a": 2, "b": 1}))
        self.assertNotEqual(campaign.request_digest({"b": 1}), campaign.request_digest({"b": 2}))

    def test_missing_physical_evidence_cannot_certify(self):
        write_new(self.root/"run.json", {"identity": IDENTITY, "request": {}})
        self.assertEqual(campaign.certify(self.root), 70)
        result = read_json(self.root/"certification.json")
        self.assertEqual(result["technical_verdict"], "NO_GO")
        self.assertFalse(result["release_authorized"])
        self.assertEqual(result["owner_acceptance"], "PENDING")

    def test_plan_ci_explicit_noncertification(self):
        for mode in ("Plan", "CI"):
            result = subprocess.run([sys.executable, str(ROOT/"tools/certification/campaign.py"),
                                     "--profile", mode], check=True, capture_output=True, text=True)
            self.assertEqual(json.loads(result.stdout)["physical_verdict"], "NOT_RUN")


class ProbeTests(unittest.TestCase):
    def test_near_limit_required(self):
        valid = {"contract": "PASS", "context": 8192, "slots": 1, "prompt_tokens": 8144,
                 "output_limit": 16, "usage": {"prompt_tokens": 8144, "completion_tokens": 16},
                 "finish_reason": "length", "ttft_seconds": 1.0, "elapsed_seconds": 2.0,
                 "end_to_end_tokens_per_second": 8.0}
        validate_probe(valid)
        for key, value in (("slots", 2), ("context", 4096), ("prompt_tokens", 8145),
                           ("usage", {"prompt_tokens": 8144, "completion_tokens": 0}),
                           ("finish_reason", None), ("ttft_seconds", 3.0),
                           ("end_to_end_tokens_per_second", float("nan"))):
            with self.subTest(key=key), self.assertRaises(ValueError):
                validate_probe({**valid, key: value})


class GpuProfileTests(unittest.TestCase):
    def test_summary_distinguishes_partial_and_full(self):
        self.assertEqual(parse_offload_summary("load_tensors: offloaded 4/25 layers to GPU\n", 4),
                         {"observed": 4, "total": 25, "complete": False})
        self.assertEqual(parse_offload_summary("load_tensors: offloaded 25/25 layers to GPU\n", 25),
                         {"observed": 25, "total": 25, "complete": True})

    def test_no_requested_offload_on_cpu(self):
        self.assertEqual(parse_offload_summary("CPU ready", 0),
                         {"observed": 0, "total": None, "complete": False})
        with self.assertRaises(RuntimeError):
            parse_offload_summary("load_tensors: offloaded 1/25 layers to GPU", 0)

    def test_missing_mismatched_or_contradictory_summary_fails(self):
        for log in ("GPU ready", "offloading 4 layers to GPU", "offloaded 3/25 layers to GPU",
                    "offloaded 4/2 layers to GPU", "offloaded 4/25 layers to GPU\noffloaded 5/25 layers to GPU"):
            with self.subTest(log=log), self.assertRaises(RuntimeError):
                parse_offload_summary(log, 4)

    def test_calibration_includes_output_and_respects_limit(self):
        plan = campaign.calibration_profiles({str(i): 1 for i in range(24)})
        self.assertEqual(plan, [(1, "f16"), (13, "f16"), (25, "f16"), (13, "q8_0")])
        self.assertIn((128, "f16"), campaign.calibration_profiles({str(i): 1 for i in range(128)}))
        for bad in ({}, {"1": 1}, {"0": 1, "2": 1}):
            with self.subTest(blocks=bad), self.assertRaises(campaign.Blocked):
                campaign.calibration_profiles(bad)


class RollbackTests(unittest.TestCase):
    def test_native_rejection_contract_requires_both_conditions(self):
        model = pathlib.Path("synthetic.gguf")
        expected = {"runtime_rejected": True, "engine_unloaded": True}
        self.assertEqual(reject_missing_runtime(lambda *_: expected, model), expected)
        for observed in ({"runtime_rejected": False, "engine_unloaded": True},
                         {"runtime_rejected": True, "engine_unloaded": False}):
            with self.assertRaises(RuntimeError):
                reject_missing_runtime(lambda *_: observed, model)

    def test_structural_history_same_count_not_enough(self):
        with tempfile.TemporaryDirectory() as d:
            path = pathlib.Path(d)/"lab.sqlite3"
            with contextlib.closing(sqlite3.connect(path)) as con, con:
                con.execute("CREATE TABLE chats(id TEXT PRIMARY KEY,title TEXT,body TEXT)")
                con.execute("INSERT INTO chats VALUES(?,?,?)", ("synthetic","title",'[{"role":"user","content":"A"}]'))
            before = snapshot_db(path)
            with contextlib.closing(sqlite3.connect(path)) as con, con:
                con.execute("UPDATE chats SET body=?", ('[{"content":"A","role":"user"}]',))
            self.assertTrue(preserves(before, snapshot_db(path)))
            with contextlib.closing(sqlite3.connect(path)) as con, con:
                con.execute("UPDATE chats SET body=?", ('[{"content":"B","role":"user"}]',))
            self.assertFalse(preserves(before, snapshot_db(path)))

    def test_missing_or_empty_database_fails(self):
        with tempfile.TemporaryDirectory() as d:
            path = pathlib.Path(d)/"lab.sqlite3"
            with self.assertRaises(RuntimeError):
                snapshot_db(path)
            with contextlib.closing(sqlite3.connect(path)) as con, con:
                con.execute("CREATE TABLE chats(id TEXT PRIMARY KEY,title TEXT,body TEXT)")
            with self.assertRaises(RuntimeError):
                snapshot_db(path)

    def test_catalog_identity_change_is_not_preservation(self):
        before = {"schema": 1, "chats": {"a": "digest"},
                  "catalog": {"b": {"model_sha256": "first", "path_sha256": "path"}}}
        after = {"schema": 1, "chats": {"a": "digest"},
                 "catalog": {"b": {"model_sha256": "second", "path_sha256": "path"}}}
        self.assertFalse(preserves(before, after))
