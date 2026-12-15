"""Readiness is not certification; R3 uses original reviewed binary identities."""
import contextlib
import io
import json
import pathlib
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools" / "certification"))
import operator_start as op
import runtime_r3
import assemble_local
from evidence import digest


class OperatorEntryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = pathlib.Path(self.tmp.name)
        self.checkout = self.root / "repo"
        self.checkout.mkdir()
        self.ev = self.checkout / "EVIDENCIAS"
        self.ev.mkdir()
        self.folder = self.ev / "MCF_MEGACAMPANA_R3_fixture"
        self.folder.mkdir()
        self.disk = self.checkout / "bin"
        self.disk.mkdir()
        self.server = self.disk / "llama-server.exe"
        self.server.write_bytes(b"synthetic server must never execute")
        self.dll = self.disk / "ggml.dll"
        self.dll.write_bytes(b"synthetic DLL")
        self.inventory = runtime_r3.inventory(self.disk)
        self.servers = {}
        self.receipts = {}
        for profile in ("cpu", "gpu"):
            self.servers[profile] = digest(self.server)
            record = {"server_sha256": self.servers[profile], "files": self.inventory}
            path = self.folder / f"inventory-{profile}.json"
            path.write_text(json.dumps(record), encoding="utf-8")
            self.receipts[profile] = digest(path)
        for target in [
            patch.object(assemble_local, "RECEIPTS", self.receipts),
            patch.object(assemble_local, "SERVERS", self.servers),
            patch.object(runtime_r3, "ROOT", self.checkout),
        ]:
            target.start()
            self.addCleanup(target.stop)

    def test_auto_receipt_exact_pair(self):
        self.assertEqual(op.find_receipt(self.ev), self.folder)

    def test_changed_receipt_blocks(self):
        (self.folder / "inventory-gpu.json").write_bytes(b"{}")
        with self.assertRaises(op.campaign.Blocked):
            op.find_receipt(self.ev)

    def test_explicit_wrong_receipt_blocks(self):
        with self.assertRaises(ValueError):
            op.find_receipt(self.ev, self.root)

    def test_explicit_receipt_matches(self):
        self.assertEqual(op.find_receipt(self.ev, self.folder), self.folder)

    def test_entire_binary_inventory_matches(self):
        row = op.compare_runtime("cpu", self.folder, self.disk)
        self.assertEqual(row["binary_count"], 2)
        self.assertIn("NOT_PUBLISHER_ATTESTATION", row["scope"])

    def test_modified_non_server_dll_blocks(self):
        self.dll.write_bytes(b"changed DLL")
        with self.assertRaises(ValueError):
            op.compare_runtime("cpu", self.folder, self.disk)

    def test_extra_binary_blocks(self):
        (self.disk / "extra.dll").write_bytes(b"x")
        with self.assertRaises(ValueError):
            op.compare_runtime("cpu", self.folder, self.disk)

    def test_runtime_rechecks_inventory_before_version_execution(self):
        cpu = self.checkout / "core" / "build-ninja-cpu" / "bin"
        cpu.mkdir(parents=True)
        (cpu / self.server.name).write_bytes(self.server.read_bytes())
        (cpu / self.dll.name).write_bytes(b"changed")
        with patch.object(runtime_r3, "checked_capture") as launch:
            with self.assertRaises(ValueError):
                runtime_r3.runtime("cpu", self.servers["cpu"], self.root,
                                   reviewed_receipt=self.folder)
            launch.assert_not_called()

    def test_diagnostic_is_external_and_unique(self):
        with self.assertRaises(ValueError):
            op.new_diagnostic(self.checkout, self.checkout)
        a = op.new_diagnostic(self.root, self.checkout)
        b = op.new_diagnostic(self.root, self.checkout)
        self.assertNotEqual(a, b)
        self.assertTrue(a.is_dir() and b.is_dir())

    def test_diagnostic_sha_inventory_no_overwrite(self):
        out = op.new_diagnostic(self.root, self.checkout)
        (out / "READINESS.json").write_text("{}", encoding="utf-8")
        op.index_diagnostic(out)
        self.assertEqual(json.loads((out / "SHA256.json").read_text()),
                         {"READINESS.json": digest(out / "READINESS.json")})
        with self.assertRaises(FileExistsError):
            op.index_diagnostic(out)

    def test_independent_cpu_and_gpu_admission(self):
        required = ("source", "upstream", "hardware", "memory", "fixture_a", "receipt")
        rows = {k: op.report_row("PASS") for k in required}
        self.assertFalse(op.local_eligible(rows))
        rows["runtime_cpu"] = op.report_row("PASS")
        self.assertTrue(op.local_eligible(rows))
        rows["runtime_cpu"] = op.report_row("FAIL")
        rows["runtime_gpu"] = op.report_row("PASS")
        self.assertFalse(op.local_eligible(rows))
        rows["nvidia"] = op.report_row("PASS")
        self.assertTrue(op.local_eligible(rows))
        # B and formal inputs are not silently counted as passed.
        rows["fixture_b"] = op.report_row("BLOCKED")
        rows["formal_request"] = op.report_row("NOT_RUN")
        self.assertTrue(op.local_eligible(rows))
        rows["source"] = op.report_row("FAIL")
        self.assertFalse(op.local_eligible(rows))

    def test_readiness_record_does_not_fake_pass(self):
        rows = {}
        with contextlib.redirect_stdout(io.StringIO()):
            op.attempt(rows, "missing", lambda: (_ for _ in ()).throw(FileNotFoundError("x")))
            op.attempt(rows, "bad", lambda: (_ for _ in ()).throw(ValueError("x")))
            op.attempt(rows, "ok", lambda: {"scope": "observed"})
        self.assertEqual([r["status"] for r in rows.values()], ["BLOCKED", "FAIL", "PASS"])

    def test_r3_delegation_explicit_parameters(self):
        args = op.argparse.Namespace(expected_head="a" * 64, models=self.root,
                                     near_timeout_seconds=600, memory_wait_seconds=180,
                                     quick=False, tune=True, cache_reuse=True)
        values = op.r3_args(args, self.folder)
        self.assertIn("--execute", values)
        self.assertIn("--reviewed-receipt", values)
        self.assertIn("--tune", values)
        self.assertIn("--cache-reuse", values)
        self.assertIn("600", values)
        self.assertNotIn("--quick", values)

    def test_reviewed_receipt_rejects_conflicting_hashes_before_execution(self):
        with patch.object(runtime_r3, "run") as execute, contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit) as exc:
                runtime_r3.main(["--execute", "--expected-head", "a"*64, "--reviewed-receipt",
                                 str(self.folder), "--cpu-sha256", "0"*64,
                                 "--gpu-sha256", self.servers["gpu"]])
            self.assertEqual(exc.exception.code, 2)
            execute.assert_not_called()

    def test_source_rejects_wrong_remote_and_dirty(self):
        with patch.object(runtime_r3, "git", side_effect=["a"*64, "main", "https://example.org/repo"]):
            with self.assertRaises(op.campaign.Blocked):
                op.source_identity("a"*64)
        with patch.object(runtime_r3, "git", side_effect=["a"*64, "main", "https://github.com/JIMP8989/MINI_CHAT_FULL", "?? unknown"]):
            with self.assertRaises(op.campaign.Blocked):
                op.source_identity("a"*64)

    def test_local_run_persists_link_and_exact_exit(self):
        args = op.argparse.Namespace(profile="LocalR3", diagnostic_parent=self.root,
                                     expected_head="a"*64, models=self.root, receipt=None,
                                     request=None, near_timeout_seconds=600, memory_wait_seconds=180,
                                     quick=False, tune=False, cache_reuse=False)
        def observation(rows, name, action):
            if name == "receipt":
                action()  # set the reviewed directory on the actual orchestration path
            row = op.report_row("PASS")
            rows[name] = row
            return row
        def delegate(values, *, on_evidence):
            self.assertIn("--reviewed-receipt", values)
            on_evidence(self.folder)
            return 3
        with patch.multiple(op, ROOT=self.checkout), patch.object(op, "native_windows", return_value=True), \
                patch.object(op, "attempt", side_effect=observation), \
                patch.object(runtime_r3, "main", side_effect=delegate), contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(op.run(args), 3)
        out, = self.root.glob("MCF_DIAGNOSTICO_*")
        evidence = json.loads((out/"LOCAL_R3_EXECUTION.json").read_text())
        self.assertEqual(evidence["r3_evidence_directory"], str(self.folder))
        self.assertEqual(evidence["exit_code"], 3)
        self.assertEqual(evidence["gates_accepted"], 0)
        self.assertEqual(evidence["physical_certification"], "NOT_RUN")
        self.assertTrue((out/"SHA256.json").is_file())

    def test_local_blocked_never_delegates(self):
        args = op.argparse.Namespace(profile="LocalR3", diagnostic_parent=self.root,
                                     expected_head="a"*64, models=self.root, receipt=None,
                                     request=None)
        def blocked(rows, name, action):
            rows[name] = op.report_row("BLOCKED", "fixture")
            return rows[name]
        with patch.object(op, "ROOT", self.checkout), patch.object(op, "native_windows", return_value=True), \
                patch.object(op, "attempt", side_effect=blocked), patch.object(runtime_r3, "main") as delegate, \
                contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(op.run(args), 70)
            delegate.assert_not_called()
        out, = self.root.glob("MCF_DIAGNOSTICO_*")
        self.assertFalse(json.loads((out/"READINESS.json").read_text())["r3_eligible"])
        self.assertTrue((out/"SHA256.json").is_file())
        self.assertFalse((out/"LOCAL_R3_EXECUTION.json").exists())

    def test_isolated_campaign_entry_points(self):
        # Exercise the actual invocation mode of MCF_BACKEND_MASTER.ps1;
        # importing campaign inside this test process cannot detect missing HERE.
        for profile in ("Plan", "CI"):
            with self.subTest(profile=profile):
                result = subprocess.run(
                    [sys.executable, "-I", "-B", str(ROOT / "tools/certification/campaign.py"),
                     "--profile", profile], cwd=self.root, capture_output=True, text=True, timeout=30)
                self.assertEqual(result.returncode, 0, result.stderr)
                data = json.loads(result.stdout)
                self.assertEqual(data["scope"], profile)
                self.assertEqual(data["physical_verdict"], "NOT_RUN")
                self.assertEqual(data["owner_acceptance"], "PENDING")

    @unittest.skipIf(sys.platform == "win32", "non-Windows refusal only")
    def test_non_windows_refuses_physical(self):
        result = subprocess.run([sys.executable, "-I", "-B", str(ROOT/"tools/certification/operator_start.py"),
                                 "--profile", "LocalR3", "--expected-head", "a"*64],
                                capture_output=True, text=True, timeout=20)
        self.assertEqual(result.returncode, 70)
        self.assertIn("native Windows required", result.stderr)


if __name__ == "__main__":
    unittest.main()
