"""Fail-closed certification tests: synthetic fixtures do not certify hardware."""
import contextlib
import json
import pathlib
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"tools/certification"))
import campaign
import runtime_r3
from evidence import (REQUIRED, check, digest, overall, read_json, receipt,
                      validate_identity, validate_probe, validate_gpu_observation, validate_receipt, plain_path, write_new)
from desktop import snapshot_db, preserves, reject_missing_runtime
from physical import parse_offload_summary, cuda_model_buffers, Tuning, latest_prompt_progress
from offload_evidence import StartupObservabilityError, startup_gpu_evidence

IDENTITY = {"run_id": "a"*32, "git_head": "b"*64, "branch": "main",
            "profile": "PhysicalFull", "request_sha256": "c"*64,
            "candidate_sha256": "d"*64, "model_sha256": "e"*64,
            "runtime_revision": "f"*40, "lab_account_sha256": "1"*64}


class StartupGpuTests(unittest.TestCase):
    def test_positive(self):
        for n in (13,25):
            with self.subTest(n=n):
                raw = f"load_tensors: offloaded {n}/25 layers to GPU\nCUDA0 model buffer size = 438.25 MiB\n"
                self.assertEqual(startup_gpu_evidence(raw, n, 25)["observed"], n)

    def test_negative(self):
        summary = "load_tensors: offloaded 25/25 layers to GPU\n"
        buffer = "CUDA0 model buffer size = 438.25 MiB\n"
        for raw in ("health OK\n", summary, buffer, summary + "CUDA_Host model buffer size = 10 MiB\n",
                    summary + "CUDA0 KV buffer size = 10 MiB\n", summary + "CUDA0 model buffer size = 0.0 MiB\n",
                    summary + "offloaded 13/25 layers to GPU\n" + buffer,
                    "offloaded 24/25 layers to GPU\n" + buffer,
                    "offloaded 25/26 layers to GPU\n" + buffer):
            with self.subTest(raw=raw), self.assertRaises(StartupObservabilityError):
                startup_gpu_evidence(raw, 25, 25)

    def test_cpu_rejected(self):
        with self.assertRaises(StartupObservabilityError):
            startup_gpu_evidence("CPU ready",0)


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

    def make_symlink(self, link, target, directory=False):
        try:
            link.symlink_to(target, target_is_directory=directory)
        except (OSError, NotImplementedError) as exc:
            self.skipTest("symlink creation unavailable: " + str(exc))

    def test_input_rejects_redirect_even_with_matching_hash(self):
        link = self.root/"input-link.json"
        self.make_symlink(link, self.artifact)
        with self.assertRaises(ValueError):
            campaign.verified(link, digest(self.artifact))

    def test_new_run_rejects_dangling_output_link_before_writing(self):
        dest, link = self.root/"not-created", self.root/"redirect"
        self.make_symlink(link, dest, directory=True)
        with patch.object(campaign, "lab_identity", return_value="1"*64), \
             patch.object(campaign, "git", side_effect=lambda *a: "main" if a[0]=="branch" else ""):
            with self.assertRaises(ValueError):
                campaign.new_run("PhysicalFull", self.root/"absent-request.json", link)
        self.assertFalse(dest.exists())

    def test_artifact_rejects_redirected_parent_inside_run(self):
        folder = self.root/"real";folder.mkdir()
        other = folder/"extra.json";write_new(other, {"fixture": True})
        link = self.root/"redirect";self.make_symlink(link, folder, directory=True)
        value = self.valid()
        value["artifacts"]["redirect/extra.json"] = digest(other)
        with self.assertRaises(ValueError):
            validate_receipt(value, IDENTITY, "preflight", self.root)

    def test_declared_run_path_rejects_redirected_parent(self):
        real = self.root/"real";real.mkdir()
        link = self.root/"redirect";self.make_symlink(link, real, directory=True)
        with patch.object(campaign, "lab_identity", return_value="1"*64), \
             patch.object(campaign, "git", side_effect=lambda *a: "main" if a[0]=="branch" else ""):
            with self.assertRaises(ValueError):
                campaign.new_run("PhysicalFull", self.root/"absent-request.json", link/"new")
        self.assertFalse((real/"new").exists())

    def test_windows_reparse_attribute_rejected_even_without_symlink(self):
        from types import SimpleNamespace
        real_lstat = pathlib.Path.lstat
        def reparse(path, *args, **kwargs):
            info = real_lstat(path, *args, **kwargs)
            if path == self.root:
                return SimpleNamespace(st_mode=info.st_mode, st_file_attributes=0x400)
            return info
        with patch.object(pathlib.Path, "lstat", reparse):
            with self.assertRaises(ValueError):
                plain_path(self.artifact)
            with self.assertRaises(ValueError):
                plain_path(self.root/"new", missing_leaf=True)

    def test_plain_path_accepts_new_leaf_but_not_missing_parent(self):
        self.assertEqual(plain_path(self.root/"new", missing_leaf=True), self.root/"new")
        with self.assertRaises(FileNotFoundError):
            plain_path(self.root/"missing"/"new", missing_leaf=True)
        with self.assertRaises(ValueError):
            plain_path(self.root/".."/self.root.name/"new", missing_leaf=True)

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


class RuntimeR3Tests(unittest.TestCase):
    def test_plan_never_calls_hardware(self):
        with contextlib.redirect_stdout(__import__("io").StringIO()) as output:
            self.assertEqual(runtime_r3.main(["--tune"]), 0)
        self.assertEqual(json.loads(output.getvalue())["mode"], "PLAN")
        self.assertEqual(json.loads(output.getvalue())["physical_certification"], "NOT_RUN")

    def test_quick_plan_explicit_single_sample_and_no_tuning(self):
        with contextlib.redirect_stdout(__import__("io").StringIO()) as output:
            self.assertEqual(runtime_r3.main(["--quick"]), 0)
        plan = json.loads(output.getvalue())
        self.assertTrue(plan["quick"])
        self.assertFalse(plan["tuning"])
        self.assertEqual(plan["sample_policy"], "QUICK_GPU_FIRST_SINGLE_SAMPLE")
        self.assertEqual(plan["physical_certification"], "NOT_RUN")
        with contextlib.redirect_stderr(__import__("io").StringIO()), self.assertRaises(SystemExit) as err:
            runtime_r3.main(["--quick", "--tune"])
        self.assertEqual(err.exception.code, 2)

    def test_gpu_only_plan_is_explicit_and_noncertifying(self):
        with contextlib.redirect_stdout(__import__("io").StringIO()) as output:
            self.assertEqual(runtime_r3.main(["--quick", "--gpu-only"]), 0)
        plan = json.loads(output.getvalue())
        self.assertTrue(plan["gpu_only"])
        self.assertTrue(plan["quick"])
        self.assertEqual(plan["physical_certification"], "NOT_RUN")

    def test_gpu_only_blocks_before_any_inference_on_failed_admission(self):
        from types import SimpleNamespace
        with tempfile.TemporaryDirectory() as folder:
            root = pathlib.Path(folder)
            args = SimpleNamespace(models=str(root), expected_head="a"*64,
                                   gpu_only=True, quick=True, tune=False, cache_reuse=False,
                                   near_timeout_seconds=600, memory_wait_seconds=0,
                                   gpu_sha256="b"*64, reviewed_receipt=None)
            # The test uses synthetic responses, never changes global os.name
            # and never loads llama.cpp or any GGUF.
            with patch.object(runtime_r3, "os", SimpleNamespace(name="nt")), \
                 patch.object(runtime_r3, "ROOT", root), \
                 patch.object(runtime_r3, "check_source", return_value={"head": args.expected_head}), \
                 patch.object(runtime_r3, "fixture", return_value=(root, {"blocks": 24})), \
                 patch.object(runtime_r3, "runtime", return_value=(root, None, {"files": {}})) as runtime, \
                 patch.object(runtime_r3, "smi_path", side_effect=RuntimeError("catalog denied")), \
                 patch.object(runtime_r3, "observe_runtime") as observe, \
                 patch.object(runtime_r3, "wait_memory") as resources, \
                 patch("review_runtime.review", return_value={"lemonade_gpu_gate": {"status": "FAIL"}}), \
                 contextlib.redirect_stdout(__import__("io").StringIO()):
                self.assertEqual(runtime_r3.run(args), 2)
            runtime.assert_called_once()
            self.assertEqual(runtime.call_args.args[0], "gpu")
            observe.assert_not_called()
            resources.assert_not_called()
            report = read_json(next((root/"EVIDENCIAS").glob("*/RESULTADOS.json")))
            self.assertEqual(report["phases"]["runtime_cpu"]["status"], "NOT_RUN")
            self.assertEqual(report["phases"]["cpu_a"]["status"], "NOT_RUN")
            self.assertEqual(report["phases"]["nvidia"]["status"], "FAIL")
            self.assertEqual(report["phases"]["gpu_b"]["status"], "BLOCKED")
            self.assertEqual(report["gates_accepted"], 0)

    def test_gpu_only_success_preserves_partial_combined_scope(self):
        from dataclasses import asdict
        from types import SimpleNamespace
        with tempfile.TemporaryDirectory() as folder:
            root = pathlib.Path(folder)
            model_a, model_b, smi = (root/name for name in ("a.gguf", "b.gguf", "nvidia-smi.exe"))
            for item in (model_a, model_b, smi):
                item.write_bytes(item.name.encode())
            args = SimpleNamespace(models=str(root), expected_head="a"*64,
                                   gpu_only=True, quick=True, tune=False, cache_reuse=False,
                                   near_timeout_seconds=600, memory_wait_seconds=0,
                                   gpu_sha256="b"*64, reviewed_receipt=None)
            def fixture(models, which):
                model = model_a if which == "a" else model_b
                return model, {"blocks": 24, "full_layer_count": 25, "sha256": digest(model)}
            def admit(log):
                write_new(log.with_name("nvidia-identity.json"), {"sha256": digest(smi)})
                return smi
            calls = []
            def measure(directory, model, layers, kv, near, log, smi_path, **kwargs):
                calls.append((kwargs["profile"], model.name))
                return {"offload_total_layers": 25, "layers_requested": layers,
                        "kv": kv, "tuning": asdict(kwargs["tuning"])}
            with patch.object(runtime_r3, "os", SimpleNamespace(name="nt")), \
                 patch.object(runtime_r3, "ROOT", root), \
                 patch.object(runtime_r3, "check_source", return_value={"head": args.expected_head}), \
                 patch.object(runtime_r3, "fixture", side_effect=fixture), \
                 patch.object(runtime_r3, "runtime", return_value=(root, None, {"files": {}})) as runtime, \
                 patch.object(runtime_r3, "inventory", return_value={}), \
                 patch.object(runtime_r3, "smi_path", side_effect=admit), \
                 patch.object(runtime_r3, "gpu_sample", return_value={"driver": "581.57"}), \
                 patch.object(runtime_r3, "wait_memory", return_value={"ram_available_mib": 4096, "commit_available_mib": 4096}), \
                 patch.object(runtime_r3, "observe_runtime", side_effect=measure), \
                 patch.object(runtime_r3, "validate_gpu_observation"), \
                 patch.object(runtime_r3, "rank", side_effect=lambda rows: rows[0]), \
                 patch("review_runtime.review", return_value={"lemonade_gpu_gate": {"status": "PASS"}}), \
                 contextlib.redirect_stdout(__import__("io").StringIO()):
                self.assertEqual(runtime_r3.run(args), 3)
            runtime.assert_called_once()
            self.assertEqual(runtime.call_args.args[0], "gpu")
            self.assertEqual(calls, [("gpu", "a.gguf"), ("gpu", "b.gguf"), ("gpu", "a.gguf")])
            report = read_json(next((root/"EVIDENCIAS").glob("*/RESULTADOS.json")))
            self.assertEqual(report["phases"]["cpu_a"]["status"], "NOT_RUN")
            self.assertEqual(report["phases"]["gpu_repeat"]["status"], "NOT_APPLICABLE")
            self.assertEqual(report["scope_result"], "GPU_ONLY_A_B_A_OBSERVED")
            self.assertEqual(report["result"], "LOCAL_GPU_ONLY_OBSERVATIONS_COMPLETE")
            self.assertEqual(report["physical_certification"], "NOT_RUN")
            self.assertEqual(report["gates_accepted"], 0)

    def test_gpu_only_startup_observability_failure_stops_sweep(self):
        from dataclasses import asdict
        from types import SimpleNamespace
        with tempfile.TemporaryDirectory() as folder:
            root = pathlib.Path(folder)
            model_a, model_b, smi = (root/name for name in ("a.gguf", "b.gguf", "nvidia-smi.exe"))
            for item in (model_a, model_b, smi):
                item.write_bytes(item.name.encode())
            args = SimpleNamespace(models=str(root), expected_head="a"*64,
                                   gpu_only=True, quick=True, tune=False, cache_reuse=False,
                                   near_timeout_seconds=600, memory_wait_seconds=0,
                                   gpu_sha256="b"*64, reviewed_receipt=None)
            def fixture(models, which):
                model = model_a if which == "a" else model_b
                return model, {"blocks": 24, "full_layer_count": 25, "sha256": digest(model)}
            def admit(log):
                write_new(log.with_name("nvidia-identity.json"), {"sha256": digest(smi)})
                return smi
            calls = []
            def measure(directory, model, layers, kv, near, log, smi_path, **kwargs):
                calls.append((kwargs["profile"], model.name))
                raise StartupObservabilityError("GPU offload summary missing or contradictory")
            with patch.object(runtime_r3, "os", SimpleNamespace(name="nt")), \
                 patch.object(runtime_r3, "ROOT", root), \
                 patch.object(runtime_r3, "check_source", return_value={"head": args.expected_head}), \
                 patch.object(runtime_r3, "fixture", side_effect=fixture), \
                 patch.object(runtime_r3, "runtime", return_value=(root, None, {"files": {}})) as runtime, \
                 patch.object(runtime_r3, "inventory", return_value={}), \
                 patch.object(runtime_r3, "smi_path", side_effect=admit), \
                 patch.object(runtime_r3, "gpu_sample", return_value={"driver": "581.57"}), \
                 patch.object(runtime_r3, "wait_memory", return_value={"ram_available_mib": 4096, "commit_available_mib": 4096}), \
                 patch.object(runtime_r3, "observe_runtime", side_effect=measure), \
                 patch.object(runtime_r3, "validate_gpu_observation"), \
                 patch.object(runtime_r3, "rank", side_effect=lambda rows: rows[0]), \
                 patch("review_runtime.review", return_value={"lemonade_gpu_gate": {"status": "PASS"}}), \
                 contextlib.redirect_stdout(__import__("io").StringIO()):
                self.assertEqual(runtime_r3.run(args), 2)
            runtime.assert_called_once()
            self.assertEqual(runtime.call_args.args[0], "gpu")
            self.assertEqual(calls, [("gpu", "a.gguf")])
            report = read_json(next((root/"EVIDENCIAS").glob("*/RESULTADOS.json")))
            self.assertEqual(report["phases"]["cpu_a"]["status"], "NOT_RUN")
            self.assertEqual(report["phases"]["gpu_sweep_1"]["status"], "FAIL")
            self.assertEqual(report["phases"]["gpu_sweep_2"]["status"], "BLOCKED")
            self.assertEqual(report["phases"]["gpu_b"]["status"], "BLOCKED")
            self.assertIn("observability", report["halt_reason"])
            self.assertEqual(report["result"], "INCOMPLETE")
            self.assertEqual(report["physical_certification"], "NOT_RUN")
            self.assertEqual(report["gates_accepted"], 0)

    def test_local_near_timeout_plan_and_bounds(self):
        with contextlib.redirect_stdout(__import__("io").StringIO()) as output:
            self.assertEqual(runtime_r3.main(["--quick","--near-timeout-seconds","600"]),0)
        self.assertEqual(json.loads(output.getvalue())["near_timeout_seconds"],600)
        for value in ("179","901"):
            with contextlib.redirect_stderr(__import__("io").StringIO()), self.assertRaises(SystemExit):
                runtime_r3.main(["--near-timeout-seconds",value])

    def test_prompt_progress_scoped_to_current_request(self):
        with tempfile.TemporaryDirectory() as folder:
            path=pathlib.Path(folder)/"server.log"
            old=b"prompt processing, n_tokens =  8100, progress = 1.00, t = 150.00 s / 54.00 tokens per second\n"
            new=b"slot prompt processing, n_tokens =  2048, progress = 0.25, t = 60.00 s / 34.13 tokens per second\n"
            path.write_bytes(old)
            self.assertIsNone(latest_prompt_progress(path,len(old)))
            path.write_bytes(old+new+b"prompt processing, n_tokens = 9999")
            self.assertEqual(latest_prompt_progress(path,len(old)),{"processed_tokens":2048,"fraction":.25,
                           "reported_seconds":60.0,"prompt_tokens_per_second":34.13})
            path.write_bytes(old+new.replace(b"0.25",b"9.99"))
            self.assertIsNone(latest_prompt_progress(path,len(old)))

    def test_cache_reuse_opt_in_plan(self):
        with contextlib.redirect_stdout(__import__("io").StringIO()) as output:
            self.assertEqual(runtime_r3.main(["--quick","--cache-reuse"]),0)
        plan=json.loads(output.getvalue())
        self.assertTrue(plan["cache_reuse"])
        self.assertEqual(plan["physical_certification"],"NOT_RUN")

    def test_explicit_sha_required(self):
        self.assertEqual(runtime_r3.exact_hash("A"*64), "a"*64)
        for value in ("x"*64, "", None, "abc"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                runtime_r3.exact_hash(value)

    def test_gpu_trials_include_output_and_partial(self):
        self.assertEqual(runtime_r3.gpu_trials(24), [(25, "f16"), (13, "f16")])
        self.assertEqual(runtime_r3.gpu_trials(128)[0], (128, "f16"))
        self.assertEqual(runtime_r3.gpu_trials(1), [(2, "f16")])
        for invalid in (0, 129, True):
            with self.assertRaises(ValueError):
                runtime_r3.gpu_trials(invalid)

    def test_tuning_bounds_and_explicit_batch_threads(self):
        self.assertEqual(Tuning().flags(), ["-t","4","-tb","4","-b","256","-ub","128"])
        self.assertIn("8", Tuning(4,8,256,128).flags())
        for profile in (Tuning(16,4,256,128), Tuning(4,32,256,128),
                        Tuning(4,4,128,256), Tuning(True,4,256,128)):
            with self.subTest(profile=profile), self.assertRaises(ValueError):
                profile.flags()

    def test_colored_summary_and_buffer_evidence(self):
        self.assertEqual(parse_offload_summary("load_tensors: \x1b[32moffloaded 25 / 25 layers to GPU\x1b[0m\r\n",25)["complete"],True)
        text = "load_tensors: CUDA0 model buffer size =  438.25 MiB\nCUDA_Host model buffer size = 10 MiB\nCUDA0 KV buffer size = 10 MiB"
        self.assertEqual(cuda_model_buffers(text), [438.25])
        self.assertEqual(cuda_model_buffers("CUDA0 model buffer size = 0.00 MiB"), [])
        with self.assertRaises(RuntimeError):
            parse_offload_summary("offloaded 24/25 layers to GPU",25)

    def test_metric_comparison_rejects_other_workloads(self):
        def row(rate, prompt=8144, output=16, completion=16, sha="a"*64):
            return {"model_sha256":sha, "records":[{"context":8192,"prompt_tokens":prompt,
                    "output_limit":output,"usage":{"completion_tokens":completion},
                    "end_to_end_tokens_per_second":rate}]}
        base=row(2)
        self.assertEqual(runtime_r3.compare(base,row(4)),2)
        for other in (row(4,prompt=8143),row(4,completion=15),row(4,sha="b"*64)):
            self.assertIsNone(runtime_r3.compare(base,other))
        self.assertEqual(runtime_r3.rank([base,row(5),row(100,completion=1)]),row(5))

    def test_short_probe_is_not_near_limit(self):
        valid = {"contract":"PASS","context":8192,"slots":1,"prompt_tokens":32,
                 "output_limit":64,"usage":{"prompt_tokens":32,"completion_tokens":1},
                 "finish_reason":"stop","ttft_seconds":0.1,"elapsed_seconds":0.2,
                 "end_to_end_tokens_per_second":5}
        validate_probe(valid,near_limit=False)
        with self.assertRaises(ValueError):
            validate_probe(valid)

    def test_gpu_receipt_requires_three_corroborating_observations(self):
        valid = {"layers_requested":13, "offloaded_layers_observed":13,
                 "offload_total_layers":25, "offload_complete":False,
                 "gpu_activity_observed":True, "cuda0_model_buffers_mib":[160.5]}
        validate_gpu_observation(valid)
        for field,value in (("offload_complete",True),("offloaded_layers_observed",12),
                            ("gpu_activity_observed",False),("cuda0_model_buffers_mib",[]),
                            ("cuda0_model_buffers_mib",[float("inf")]),("layers_requested",True)):
            with self.subTest(field=field,value=value), self.assertRaises(ValueError):
                validate_gpu_observation({**valid,field:value})

    def test_local_inventory_preserves_identity_and_rejects_link(self):
        with tempfile.TemporaryDirectory() as folder:
            path = pathlib.Path(folder)
            (path/"llama-server.exe").write_bytes(b"fixture")
            rows = runtime_r3.inventory(path)
            self.assertEqual(rows["llama-server.exe"]["sha256"],digest(path/"llama-server.exe"))
            self.assertEqual(len(rows),1)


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
