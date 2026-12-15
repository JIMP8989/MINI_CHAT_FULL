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

    def fixture(self, *, gpu_status="PASS", samples=3, seconds=1.0, decode=True):
        sha = "a" * 64
        report = {"scope": "LOCAL_RUNTIME_R3_NOT_CERTIFICATION", "phases": {},
                  "artifact_sha256": {}}
        p = report["phases"]
        p["source"] = {"status": "PASS", "data": {"runtime_revision": "b" * 40}}
        p["nvidia"] = {"status": "PASS", "data": {"gpu": {"driver": "581.57"}}}
        p["fixture_a"] = {"status": "PASS", "data": {"sha256": sha, "full_layer_count": 25}}
        for profile, name in (("cpu", "cpu_a"), ("gpu", "gpu_repeat")):
            inventory = {"server_sha256": ("c" if profile == "cpu" else "d") * 64}
            p["runtime_" + profile] = {"status": "PASS", "data": inventory}
            if profile == "gpu" and gpu_status != "PASS":
                p[name] = {"status": gpu_status}
                continue
            record = {"contract": "PASS", "context": 8192, "slots": 1, "prompt_tokens": 8100,
                      "output_limit": 16, "usage": {"prompt_tokens": 8100, "completion_tokens": 16},
                      "finish_reason": "length", "ttft_seconds": 0.5,
                      "elapsed_seconds": seconds, "end_to_end_tokens_per_second": 16 / seconds,
                      "server_decode_tokens_per_second": 20.0 if decode else None, "cache_prompt": False}
            row = {"profile": profile, "model_sha256": sha, "inventory": inventory,
                   "layers_requested": 25 if profile == "gpu" else 0,
                   "offloaded_layers_observed": 25 if profile == "gpu" else 0,
                   "offload_total_layers": 25 if profile == "gpu" else None,
                   "offload_complete": profile == "gpu", "gpu_activity_observed": profile == "gpu",
                   "cuda0_model_buffers_mib": [500.0] if profile == "gpu" else [],
                   "kv": "f16", "tuning": {"threads": 4}, "records": [record.copy() for _ in range(samples)]}
            p[name] = {"status": "PASS", "data": row}
            folder = self.run / name
            folder.mkdir()
            (folder / "SUMMARY.json").write_text(json.dumps(row), encoding="utf-8")
            (folder / "server.log").write_text("synthetic log only", encoding="utf-8")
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

    def test_noncomparable_workloads_not_ranked(self):
        report = self.fixture()
        row = report["phases"]["gpu_repeat"]["data"]
        row["records"][0]["usage"] = {"prompt_tokens": 8100, "completion_tokens": 15}
        path = self.run / "gpu_repeat/SUMMARY.json"
        path.write_text(json.dumps(row), encoding="utf-8")
        report["artifact_sha256"]["gpu_repeat/SUMMARY.json"] = rr.digest(path)
        result = rr.review(report, self.run, self.root / "review")
        self.assertEqual(result["koboldcpp_speed_compare"]["status"], "NOT_RUN")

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
