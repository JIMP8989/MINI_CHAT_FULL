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

    def test_gpu_export_preserves_original_indexed_diagnostics_and_r3(self):
        import zipfile
        out = op.new_diagnostic(self.root, self.checkout)
        (out/"READINESS.json").write_text("{}", encoding="utf-8")
        (out/"nvidia-signature.log").write_text("synthetic denied", encoding="utf-8")
        op.index_diagnostic(out)
        (self.folder/"probe.json").write_text("{}", encoding="utf-8")
        index = {"probe.json": digest(self.folder/"probe.json")}
        report = {"scope": "LOCAL_RUNTIME_R3_NOT_CERTIFICATION", "artifact_sha256": index}
        (self.folder/"RESULTADOS.json").write_text(json.dumps(report), encoding="utf-8")
        with patch.object(op, "ROOT", self.checkout):
            target = op.export_gpu_evidence(out, self.folder)
            with zipfile.ZipFile(target) as archive:
                self.assertIsNone(archive.testzip())
                self.assertEqual(set(archive.namelist()), {
                    "diagnostic/READINESS.json", "diagnostic/nvidia-signature.log",
                    "diagnostic/SHA256.json", "r3/probe.json", "r3/RESULTADOS.json"})
                self.assertEqual(archive.read("r3/RESULTADOS.json"), (self.folder/"RESULTADOS.json").read_bytes())
            with self.assertRaises(FileExistsError):
                op.export_gpu_evidence(out, self.folder)
        self.assertEqual(digest(self.folder/"probe.json"), index["probe.json"])

    def test_gpu_export_refuses_changed_or_non_diagnostic_file(self):
        out = op.new_diagnostic(self.root, self.checkout)
        (out/"READINESS.json").write_text("{}", encoding="utf-8")
        op.index_diagnostic(out)
        (out/"READINESS.json").write_text('{"changed": true}', encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "hash mismatch"):
            op.export_gpu_evidence(out)
        self.assertFalse(list(self.root.glob("MCF_GPU_ENVIAR_*.zip")))

    def test_gpu_export_failed_zip_validation_never_publishes_final(self):
        import zipfile
        out = op.new_diagnostic(self.root, self.checkout)
        (out/"READINESS.json").write_text("{}", encoding="utf-8")
        op.index_diagnostic(out)
        with patch.object(zipfile.ZipFile, "testzip", return_value="diagnostic/READINESS.json"):
            with self.assertRaisesRegex(ValueError, "ZIP integrity"):
                op.export_gpu_evidence(out)
        self.assertFalse(list(self.root.glob("MCF_GPU_ENVIAR_*.zip")))
        self.assertEqual(len(list(self.root.glob("MCF_GPU_ENVIAR_*.partial"))), 1)

    def test_gpu_export_only_readiness_when_admission_blocked(self):
        import zipfile
        out = op.new_diagnostic(self.root, self.checkout)
        (out/"READINESS.json").write_text('{"r3_eligible": false}', encoding="utf-8")
        op.index_diagnostic(out)
        target = op.export_gpu_evidence(out)
        with zipfile.ZipFile(target) as archive:
            self.assertEqual(set(archive.namelist()), {"diagnostic/READINESS.json", "diagnostic/SHA256.json"})
            self.assertFalse(json.loads(archive.read("diagnostic/READINESS.json"))["r3_eligible"])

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

    def test_gpu_directed_readiness_cannot_fall_back_to_cpu(self):
        required = ("source", "upstream", "hardware", "memory", "fixture_a", "receipt")
        rows = {k: op.report_row("PASS") for k in required}
        rows["runtime_cpu"] = op.report_row("PASS")
        rows["runtime_gpu"] = op.report_row("PASS")
        self.assertTrue(op.local_eligible(rows))
        self.assertFalse(op.local_eligible(rows, require_gpu=True))
        rows["nvidia"] = op.report_row("PASS")
        self.assertTrue(op.local_eligible(rows, require_gpu=True))
        rows["runtime_gpu"] = op.report_row("FAIL")
        self.assertFalse(op.local_eligible(rows, require_gpu=True))

    def test_gpu_only_argument_is_forwarded(self):
        args = op.argparse.Namespace(expected_head="a"*64, models=self.root,
                                     near_timeout_seconds=600, memory_wait_seconds=180,
                                     quick=True, tune=False, cache_reuse=False, gpu_only=True)
        values = op.r3_args(args, self.folder)
        self.assertIn("--quick", values)
        self.assertIn("--gpu-only", values)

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



class MegaEntryTests(unittest.TestCase):
    def setUp(self):
        import struct
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = pathlib.Path(self.tmp.name)
        self.cpu = self.root/"cpu"
        self.cpu.mkdir()
        self.exe = self.root/"mini-chat-full.exe"
        b = bytearray(70)
        b[:2] = b"MZ"
        struct.pack_into("<I", b, 60, 64)
        b[64:70] = b"PE\0\0\x64\x86"
        self.exe.write_bytes(b)
        (self.cpu/"llama-server.exe").write_bytes(b)
        from verify_runtime import entries
        (self.cpu/"runtime-manifest.json").write_text(json.dumps({"schema": 1, "files": entries(self.cpu)}))
        (self.root/"trusted").mkdir()
        (self.root/"trusted/cpu.json").write_bytes((self.cpu/"runtime-manifest.json").read_bytes())
        self.inner = self.root/"candidate.zip"
        self.head = "a"*64
        self.package = assemble_local.build(self.exe, self.cpu, None, self.inner, self.head)
        self.out = self.root/"out"
        self.out.mkdir()

    def outer(self, *, metadata=None, duplicate=False):
        import zipfile
        path = self.root/"outer.zip"
        with zipfile.ZipFile(path, "w") as z:
            z.write(self.inner, op.CPU_ZIP)
            z.writestr("candidate-package.json", json.dumps(metadata or self.package))
            if duplicate:
                z.writestr("CANDIDATE-PACKAGE.JSON", "{}")
            z.writestr("../never-extracted.txt", "unused attacker-controlled name")
        return path, {"head": self.head, "outer_bytes": path.stat().st_size,
                      "outer_sha256": digest(path), "inner_sha256": self.package["sha256"],
                      "inner_bytes": self.package["bytes"]}

    def test_independent_outer_inner_verified_no_extractall(self):
        path, ref = self.outer()
        item = op.extract_cpu_artifact(path, ref, self.out, "verified.zip")
        self.assertEqual(item["revision"], self.head)
        self.assertEqual(item["sha256"], self.package["sha256"])
        self.assertFalse(item["publisher_verified"])
        self.assertFalse((self.root/"never-extracted.txt").exists())

    def test_tampered_outer_blocks_before_extract(self):
        path, ref = self.outer()
        ref["outer_sha256"] = "0"*64
        with self.assertRaises(ValueError):
            op.extract_cpu_artifact(path, ref, self.out, "verified.zip")
        self.assertFalse((self.out/"verified.zip").exists())

    def test_inner_metadata_cannot_override_pinned_identity(self):
        path, ref = self.outer(metadata={**self.package, "sha256": "0"*64})
        with self.assertRaises(ValueError):
            op.extract_cpu_artifact(path, ref, self.out, "verified.zip")

    def test_duplicate_case_insensitive_artifact_member_rejected(self):
        path, ref = self.outer(duplicate=True)
        with self.assertRaises(ValueError):
            op.extract_cpu_artifact(path, ref, self.out, "verified.zip")

    def test_wrong_revision_rejected_even_with_exact_hashes(self):
        path, ref = self.outer()
        ref["head"] = "b"*64
        with self.assertRaises(ValueError):
            op.extract_cpu_artifact(path, ref, self.out, "verified.zip")

    def test_existing_extracted_zip_never_overwritten(self):
        path, ref = self.outer()
        dest = self.out/"verified.zip"
        dest.write_bytes(b"keep")
        with self.assertRaises(FileExistsError):
            op.extract_cpu_artifact(path, ref, self.out, dest.name)
        self.assertEqual(dest.read_bytes(), b"keep")

    def test_exact_successful_main_workflow_only(self):
        good = {"id": 9, "head_sha": self.head, "head_branch": "main", "event": "push",
                "status": "completed", "conclusion": "success"}
        rows = [dict(good, id=99, head_sha="b"*64), dict(good, id=100, conclusion="failure"),
                dict(good, id=101, head_branch="dev"), dict(good, id=102, status="in_progress"), good]
        with patch.object(op, "gh_json", return_value={"workflow_runs": rows}):
            self.assertEqual(op.exact_run("ci.yml", self.head), 9)
        with patch.object(op, "gh_json", return_value={"workflow_runs": rows[:-1]}):
            with self.assertRaises(op.campaign.Blocked):
                op.exact_run("ci.yml", self.head)

    def test_artifact_digest_and_expiry_required(self):
        row = {"name": "mini-chat-cpu-candidate", "id": 1, "expired": False,
               "digest": "sha256:"+"a"*64, "size_in_bytes": 123}
        with patch.object(op, "gh_json", return_value={"artifacts": [row]}):
            self.assertEqual(op.artifact_ref(2, row["name"], self.head)["outer_bytes"], 123)
        for bad in (dict(row, expired=True), dict(row, digest=None), dict(row, size_in_bytes=0)):
            with patch.object(op, "gh_json", return_value={"artifacts": [bad]}):
                with self.assertRaises((op.campaign.Blocked, ValueError, TypeError)):
                    op.artifact_ref(2, row["name"], self.head)
        with patch.object(op, "gh_json", return_value={"artifacts": [row, row]}):
            with self.assertRaises(op.campaign.Blocked):
                op.artifact_ref(2, row["name"], self.head)

    def test_explicit_candidate_hash_required_and_no_other_profile(self):
        with contextlib.redirect_stderr(io.StringIO()):
            for argv in (["--profile", "Mega", "--desktop-zip", str(self.inner)],
                         ["--profile", "Readiness", "--acquire-fixtures"]):
                with self.assertRaises(SystemExit) as err:
                    op.main(["--expected-head", self.head, *argv])
                self.assertEqual(err.exception.code, 2)

    def test_cpu_can_stage_without_physical_runtime(self):
        candidate = {"path": str(self.inner), **op.verify_candidate(self.inner, self.package["sha256"])}
        args = op.argparse.Namespace(desktop_zip=self.inner, desktop_sha256=self.package["sha256"],
                                     acquire_artifacts=False, expected_head=self.head)
        rows = {}
        with patch.object(op, "historical_candidate", side_effect=[candidate, op.campaign.Blocked("missing prior")]), \
                patch.object(op.install_candidate, "install", return_value={"activated": False}) as stage, \
                patch.object(assemble_local, "assemble") as assemble, contextlib.redirect_stdout(io.StringIO()):
            result = op.prepare_candidate(args, rows, None, self.out)
        self.assertFalse(result["current"]["gpu"])
        self.assertFalse(result["current"]["activated"])
        self.assertIsNone(result["previous"])
        stage.assert_called_once()
        assemble.assert_not_called()

    def test_no_build_without_explicit_authorization(self):
        args = op.argparse.Namespace(desktop_zip=None, acquire_artifacts=False, expected_head=self.head)
        with patch.object(op, "historical_candidate", side_effect=op.campaign.Blocked("missing")), \
                patch.object(assemble_local, "assemble") as assemble, contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(op.prepare_candidate(args, {}, None, self.out), {})
        assemble.assert_not_called()

    def test_ineligible_source_never_runs_regressions_or_artifacts(self):
        args = op.argparse.Namespace(expected_head=self.head)
        readiness = {"checks": {"source": {"status":"FAIL"}}, "r3_eligible": False}
        with patch.object(op, "regressions") as regression, patch.object(op, "prepare_candidate") as candidate, \
                contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(op.mega(args, self.out, readiness, None), 70)
        regression.assert_not_called()
        candidate.assert_not_called()
        report = json.loads((self.out/"MEGA_RESULTS.json").read_text())
        self.assertEqual(report["gates_accepted"], 0)
        self.assertEqual(report["exit_code"], 70)

    def test_model_catalog_metadata_only(self):
        library = self.root/"models"
        library.mkdir()
        (library/"a.gguf").write_bytes(b"not actually GGUF")
        (library/"ignore.txt").write_text("not read")
        result = op.model_inventory(library)
        self.assertEqual(result["count"], 1)
        self.assertEqual(result["files"][0]["bytes"], 17)
        self.assertIn("metadata only", result["scope"])



    def test_missing_fixture_not_overwritten_when_existing(self):
        spec = op.read_json(ROOT/"config/lab_model.lock.json")
        library = self.root/"models"
        library.mkdir()
        target = library/spec["file"]
        target.write_bytes(b"preserve existing invalid model")
        with patch.object(op, "run_logged") as download:
            with self.assertRaises(ValueError):
                op.acquire_fixture(library, "a", self.out)
        self.assertEqual(target.read_bytes(), b"preserve existing invalid model")
        download.assert_not_called()

    def test_invalid_fixture_download_never_published(self):
        spec = op.read_json(ROOT/"config/lab_model.lock.json")
        library = self.root/"models"
        library.mkdir()
        with patch.object(op.shutil, "which", return_value="curl.exe"), \
                patch.object(op.shutil, "disk_usage", return_value=op.argparse.Namespace(free=10*1024**3)), \
                patch.object(op, "run_logged", return_value={"exit_code":0}) as download:
            with self.assertRaises(ValueError):
                op.acquire_fixture(library, "a", self.out)
        self.assertFalse((library/spec["file"]).exists())
        self.assertEqual(len(list(library.glob("*.part"))), 1)
        download.assert_called_once()

    def test_mega_preserves_partial_r3_and_stages_independent_candidate(self):
        args = op.argparse.Namespace(expected_head=self.head, models=self.root, acquire_artifacts=False)
        readiness = {"checks": {"source": {"status":"PASS"}}, "r3_eligible": True}
        staged = {"path": str(self.inner), "revision": self.head, "gpu": False}
        def regressions(rows, out):
            for key in ("python_regression", "sdlc_regression", "javascript_regression"):
                rows[key] = op.report_row("PASS")
        def run_r3(values, *, on_evidence):
            on_evidence(self.root/"r3")
            return 3
        def prepare(args, rows, receipt, out):
            rows["candidate_stage"] = op.report_row("PASS", staged)
            return {"current": staged, "previous": None}
        with patch.object(op, "regressions", side_effect=regressions), patch.object(op, "source_identity", return_value={}), \
                patch.object(op, "r3_args", return_value=[]), patch.object(op.runtime_r3, "main", side_effect=run_r3), \
                patch.object(op, "prepare_candidate", side_effect=prepare) as assemble, contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(op.mega(args, self.out, readiness, None), 3)
        assemble.assert_called_once()
        data = json.loads((self.out/"MEGA_RESULTS.json").read_text())
        self.assertEqual(data["r3_exit_code"], 3)
        self.assertEqual(data["checks"]["r3"]["status"], "BLOCKED")
        self.assertEqual(data["gates_accepted"], 0)
        self.assertIn("exact_dual_candidate", data["formal_blockers"])
        inputs = json.loads((self.out/"FORMAL_INPUTS.json").read_text())
        self.assertEqual(inputs["scope"], "PREPARATION_ONLY_NOT_REQUEST")
        self.assertEqual(inputs["candidate"], staged)

    def test_formal_build_alignment_distinguishes_exact_desktop_from_cuda(self):
        local = self.root/"src-tauri/target/release/mini-chat-full.exe"
        local.parent.mkdir(parents=True)
        local.write_bytes(self.exe.read_bytes())
        candidate = {"path": str(self.inner), "sha256": self.package["sha256"], "gpu": False}
        with patch.object(op, "ROOT", self.root):
            data = op.candidate_build_alignment(candidate)
            self.assertTrue(data["local_exe_matches"])
            self.assertFalse(data["canonical_gpu_matches"])
            local.write_bytes(b"changed")
            self.assertFalse(op.candidate_build_alignment(candidate)["local_exe_matches"])

    def test_regression_failure_prevents_r3_but_keeps_preparation(self):
        args = op.argparse.Namespace(expected_head=self.head, models=self.root, acquire_artifacts=False)
        readiness = {"checks": {"source": {"status":"PASS"}}, "r3_eligible": True}
        def regressions(rows, out):
            rows["python_regression"] = op.report_row("FAIL")
            rows["sdlc_regression"] = op.report_row("PASS")
            rows["javascript_regression"] = op.report_row("PASS")
        with patch.object(op, "regressions", side_effect=regressions), patch.object(op, "source_identity", return_value={}), \
                patch.object(op.runtime_r3, "main") as execute, patch.object(op, "prepare_candidate", return_value={}) as prepare, \
                contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(op.mega(args, self.out, readiness, None), 70)
        execute.assert_not_called()
        prepare.assert_called_once()


if __name__ == "__main__":
    unittest.main()
