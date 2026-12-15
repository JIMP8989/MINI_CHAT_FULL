"""Synthetic contract tests; no real device, model, or inference."""
import ast
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools/certification"))
import review_runtime as rr


class UpstreamReviewTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.run = self.root / "r3"
        self.run.mkdir()

    def fixture(self, *, gpu_status="PASS", samples=3, seconds=1.0, decode=True, rate=20.0, ttft=0.5):
        sha = "a" * 64
        report = {"scope": "LOCAL_RUNTIME_R3_NOT_CERTIFICATION", "phases": {},
                  "artifact_sha256": {}}
        p = report["phases"]
        p["source"] = {"status": "PASS", "data": {"runtime_revision": "b" * 40}}
        device = {"name": "NVIDIA GeForce GTX 1050", "compute_cap": "6.1",
                  "total_mib": 4096, "used_mib": 600, "free_mib": 3496, "util_percent": 15,
                  "temperature_c": 55, "driver": "581.57"}
        p["nvidia"] = {"status": "PASS", "data": {"gpu": device}}
        p["fixture_a"] = {"status": "PASS", "data": {"sha256": sha, "full_layer_count": 25}}
        for profile, name in (("cpu", "cpu_a"), ("gpu", "gpu_repeat")):
            server_sha = ("c" if profile == "cpu" else "d") * 64
            inventory = {"server_sha256": server_sha, "files": {"llama-server.exe": {"bytes": 10, "sha256": server_sha}}}
            p["runtime_" + profile] = {"status": "PASS", "data": inventory}
            if profile == "gpu" and gpu_status != "PASS":
                p[name] = {"status": gpu_status}
                continue
            record = {"contract": "PASS", "context": 8192, "slots": 1, "prompt_tokens": 8100,
                      "output_limit": 16, "usage": {"prompt_tokens": 8100, "completion_tokens": 16},
                      "finish_reason": "length", "ttft_seconds": ttft,
                      "elapsed_seconds": seconds, "end_to_end_tokens_per_second": 16 / seconds,
                      "server_decode_tokens_per_second": rate if decode else None, "cache_prompt": False}
            row = {"profile": profile, "model_sha256": sha, "inventory": inventory,
                   "layers_requested": 25 if profile == "gpu" else 0,
                   "offloaded_layers_observed": 25 if profile == "gpu" else 0,
                   "offload_total_layers": 25 if profile == "gpu" else None,
                   "offload_complete": profile == "gpu", "gpu_activity_observed": profile == "gpu",
                   "cuda0_model_buffers_mib": [500.0] if profile == "gpu" else [],
                   "kv": "f16", "tuning": {"threads": 4}, "records": [record.copy() for _ in range(samples)]}
            series = [dict(elapsed_seconds=i+1, stage=stage, ram_total_mib=16384,
                           ram_available_mib=8192, commit_used_mib=8192, commit_available_mib=8192,
                           gpu={**device, "util_percent": 15 if profile=="gpu" and stage=="generation" else 0})
                      for i, stage in enumerate(("load", "generation"))]
            row.update(resource_series=series, sampled_system_ram_used_peak_mib=8192,
                       sampled_system_commit_peak_mib=8192, sampled_device_vram_peak_mib=600,
                       sampled_gpu_temperature_peak_c=55)
            p[name] = {"status": "PASS", "data": row}
            folder = self.run / name
            folder.mkdir()
            (folder / "SUMMARY.json").write_text(json.dumps(row), encoding="utf-8")
            (folder / "server.log").write_text(
                "load_tensors: offloaded 25/25 layers to GPU\nload_tensors: CUDA0 model buffer size = 500.00 MiB\n"
                if profile == "gpu" else "synthetic CPU log\n", encoding="utf-8")
            (folder / "telemetry.jsonl").write_text("".join(json.dumps(r)+"\n" for r in series),
                                                  encoding="utf-8")
            for path in folder.iterdir():
                report["artifact_sha256"][path.relative_to(self.run).as_posix()] = rr.digest(path)
        (self.run / "RESULTADOS.json").write_text(json.dumps(report), encoding="utf-8")
        return report

    def test_verbatim_blobs_and_manifest(self):
        rr.verify_vendor()
        manifest = rr.read_json(rr.VENDOR / "manifest.json")
        for row in manifest["files"]:
            data = (rr.VENDOR / row["path"]).read_bytes()
            if row["path"].endswith(".py"):
                ast.parse(data)
            if row["transformation"] == "verbatim":
                actual = hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()
                self.assertEqual(actual, row["git_blob"])
            if "identical_mit_source" in row:
                self.assertEqual(row["git_blob"], row["identical_mit_source"]["git_blob"])

    def test_original_lemonade_and_kobold_scripts_execute(self):
        report = self.fixture()
        out = self.root / "review"
        result = rr.review(report, self.run, out)
        self.assertEqual(result["lemonade_gpu_gate"]["status"], "PASS")
        self.assertEqual(result["koboldcpp_speed_compare"]["status"], "PASS")
        self.assertIn("1.00x", (out / "speed_bench_compare.log").read_text(encoding="utf-8"))
        self.assertEqual(result["gates_accepted"], 0)

    def test_no_gpu_pass_is_fail(self):
        report = self.fixture(gpu_status="BLOCKED")
        result = rr.review(report, self.run, self.root / "review")
        self.assertEqual(result["lemonade_gpu_gate"]["status"], "FAIL")
        self.assertEqual(result["koboldcpp_speed_compare"]["status"], "NOT_RUN")

    def test_failed_trial_not_hidden_by_success(self):
        report = self.fixture()
        report["phases"]["gpu_sweep_1"] = {"status": "TIMEOUT"}
        result = rr.review(report, self.run, self.root / "review")
        self.assertEqual(result["lemonade_gpu_gate"]["status"], "FAIL")

    def test_unknown_gpu_phase_fails_closed(self):
        report = self.fixture()
        report["phases"]["gpu_unknown"] = {"status": "PASS"}
        result = rr.review(report, self.run, self.root / "review")
        self.assertEqual(result["lemonade_gpu_gate"]["status"], "FAIL")

    def test_tampered_summary_or_log_is_fail(self):
        report = self.fixture()
        (self.run / "gpu_repeat/server.log").write_text("changed", encoding="utf-8")
        result = rr.review(report, self.run, self.root / "review")
        self.assertEqual(result["lemonade_gpu_gate"]["status"], "FAIL")
        self.assertEqual(result["gpu_records"][0]["mcf_status"], "INVALID_OBSERVATION")

    def test_unknown_decode_never_zero(self):
        report = self.fixture(decode=False)
        result = rr.review(report, self.run, self.root / "review")
        self.assertEqual(result["lemonade_gpu_gate"]["status"], "PASS")
        summary = rr.read_json(self.root / "review/speed-gpu.json")
        self.assertIsNone(summary["summary"][0]["avg_pred_t_s"])
        self.assertEqual(result["koboldcpp_speed_compare"]["status"], "PARTIAL")

    def test_noncomparable_workloads_not_ranked(self):
        report = self.fixture()
        row = report["phases"]["gpu_repeat"]["data"]
        row["records"][0]["usage"] = {"prompt_tokens": 8100, "completion_tokens": 15}
        row["records"][0]["end_to_end_tokens_per_second"] = 15
        path = self.run / "gpu_repeat/SUMMARY.json"
        path.write_text(json.dumps(row), encoding="utf-8")
        report["artifact_sha256"]["gpu_repeat/SUMMARY.json"] = rr.digest(path)
        result = rr.review(report, self.run, self.root / "review")
        self.assertEqual(result["koboldcpp_speed_compare"]["status"], "NOT_RUN")

    def rehash(self, report, name):
        report["artifact_sha256"][name] = rr.digest(self.run / name)

    def test_rehashed_contradictory_native_log_rejected(self):
        report = self.fixture()
        log = self.run / "gpu_repeat/server.log"
        with log.open("a", encoding="utf-8") as f:
            f.write("load_tensors: offloaded 0/25 layers to GPU\n")
        self.rehash(report, "gpu_repeat/server.log")
        result = rr.review(report, self.run, self.root / "review")
        self.assertEqual(result["lemonade_gpu_gate"]["status"], "FAIL")

    def test_rehashed_missing_native_buffer_rejected(self):
        report = self.fixture()
        log = self.run / "gpu_repeat/server.log"
        log.write_text("load_tensors: offloaded 25/25 layers to GPU\nCUDA0 model buffer size = 0.00 MiB\n")
        self.rehash(report, "gpu_repeat/server.log")
        self.assertEqual(rr.review(report, self.run, self.root / "review")["lemonade_gpu_gate"]["status"], "FAIL")

    def test_rehashed_telemetry_divergence_rejected(self):
        report = self.fixture()
        path = self.run / "gpu_repeat/telemetry.jsonl"
        path.write_text(path.read_text().replace('"util_percent": 15', '"util_percent": 0'))
        self.rehash(report, "gpu_repeat/telemetry.jsonl")
        self.assertEqual(rr.review(report, self.run, self.root / "review")["lemonade_gpu_gate"]["status"], "FAIL")

    def test_forged_summary_and_raw_no_gpu_activity_rejected(self):
        report = self.fixture()
        row = report["phases"]["gpu_repeat"]["data"]
        row["resource_series"][-1]["gpu"]["util_percent"] = 0
        summary = self.run / "gpu_repeat/SUMMARY.json"
        summary.write_text(json.dumps(row))
        trace = self.run / "gpu_repeat/telemetry.jsonl"
        trace.write_text("".join(json.dumps(v)+"\n" for v in row["resource_series"]))
        for name in ("gpu_repeat/SUMMARY.json", "gpu_repeat/telemetry.jsonl"):
            self.rehash(report, name)
        self.assertEqual(rr.review(report, self.run, self.root / "review")["lemonade_gpu_gate"]["status"], "FAIL")

    def test_rate_inconsistent_with_tokens_rejected(self):
        report = self.fixture()
        row = report["phases"]["gpu_repeat"]["data"]
        row["records"][0]["end_to_end_tokens_per_second"] = 1000
        (self.run / "gpu_repeat/SUMMARY.json").write_text(json.dumps(row))
        self.rehash(report, "gpu_repeat/SUMMARY.json")
        self.assertEqual(rr.review(report, self.run, self.root / "review")["lemonade_gpu_gate"]["status"], "FAIL")

    def test_original_lemonade_regression_warn_and_critical(self):
        self.fixture()
        baseline = self.run
        self.run = self.root / "r3-new"
        self.run.mkdir()
        report = self.fixture(rate=15, ttft=0.6)
        result = rr.review(report, self.run, self.root / "review", baseline=baseline)
        regression = result["lemonade_regression"]
        self.assertEqual(regression["status"], "CRITICAL")
        self.assertEqual(regression["compared_profiles"], 2)
        self.assertEqual({a["severity"] for a in regression["alerts"]}, {"WARN", "CRITICAL"})
        self.assertTrue((self.root/"review/lemonade-regression.json").is_file())

    def test_changed_binary_not_comparable_for_regression(self):
        self.fixture()
        baseline = self.run
        self.run = self.root / "r3-new"
        self.run.mkdir()
        report = self.fixture(seconds=2)
        for name in ("cpu_a", "gpu_repeat"):
            row = report["phases"][name]["data"]
            row["inventory"]["server_sha256"] = "f"*64
            row["inventory"]["files"]["llama-server.exe"]["sha256"] = "f"*64
            (self.run / name / "SUMMARY.json").write_text(json.dumps(row))
            self.rehash(report, name+"/SUMMARY.json")
        result = rr.review(report, self.run, self.root / "review", baseline=baseline)
        self.assertEqual(result["chimera_timing_diff"]["status"], "NOT_RUN")
        self.assertEqual(result["lemonade_regression"]["status"], "NOT_RUN")

    def test_original_chimera_detects_regression(self):
        report = self.fixture(seconds=1)
        baseline = self.run
        self.run = self.root / "r3-new"
        self.run.mkdir()
        report = self.fixture(seconds=2)
        result = rr.review(report, self.run, self.root / "review", baseline=baseline)
        self.assertEqual(result["chimera_timing_diff"]["status"], "REGRESSION")

    def test_quick_sample_not_regression_baseline(self):
        report = self.fixture(samples=1)
        baseline = self.run
        self.run = self.root / "r3-new"
        self.run.mkdir()
        report = self.fixture(samples=1, seconds=2)
        result = rr.review(report, self.run, self.root / "review", baseline=baseline)
        self.assertEqual(result["chimera_timing_diff"]["status"], "NOT_RUN")


if __name__ == "__main__":
    unittest.main()
