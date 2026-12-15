"""Review R3 observations with directly sourced upstream tools (offline, no inference).

The native R3 validator remains authoritative. This is a secondary diagnostic,
not a physical certification gate, publisher attestation, or release approval.
"""
from __future__ import annotations

import argparse
import datetime
import json
import math
import os
from pathlib import Path
import re
import statistics
import subprocess
import sys
import uuid

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
from evidence import digest, read_json, validate_gpu_observation, validate_probe, write_new

VENDOR = HERE / "vendor"
SHA = re.compile(r"[0-9a-f]{64}")
PHASE = re.compile(r"cpu_a|gpu_(?:sweep_\d+|tuning_\d+|kv_q8|repeat|b|a_return)")
MAX_PHASES = 24


def plain(path: Path) -> Path:
    """No symlinks/reparse points, even in intermediate directories."""
    for part in (path, *path.parents):
        if part.is_symlink() or getattr(part.lstat(), "st_file_attributes", 0) & 0x400:
            raise ValueError("reparse point not admitted")
    return path


def verify_vendor() -> None:
    manifest = read_json(plain(VENDOR / "manifest.json"))
    expected = {
        "koboldcpp/speed_bench_compare.py", "koboldcpp/speed_bench.py",
        "koboldcpp/gguf_hash.py", "koboldcpp/gguf_dump.py",
        "koboldcpp/LICENSE-GGUF", "koboldcpp/LICENSE-LLAMA",
        "lemonade/check_gpu_offload.py", "lemonade/LICENSE",
        "chimera/test_diff.py", "chimera/LICENSE",
    }
    rows = manifest["files"]
    if manifest["schema"] != 1 or len(rows) != len(expected) or {r["path"] for r in rows} != expected:
        raise ValueError("unexpected vendor manifest")
    for row in rows:
        if digest(plain(VENDOR / row["path"])) != row["sha256"]:
            raise ValueError("upstream script or license changed: " + row["path"])


def positive(value) -> bool:
    return type(value) in (int, float) and math.isfinite(value) and value > 0


def workload(records):
    if not isinstance(records, list) or not 1 <= len(records) <= 3:
        raise ValueError("expected 1..3 cold near-limit records")
    shape = []
    for record in records:
        validate_probe(record)
        if record.get("cache_prompt") is not False:
            raise ValueError("cold measurement required")
        rate = record.get("server_decode_tokens_per_second")
        if rate is not None and not positive(rate):
            raise ValueError("invalid decode rate")
        shape.append((record["context"], record["prompt_tokens"], record["output_limit"],
                      record["usage"]["completion_tokens"]))
    return tuple(sorted(shape))


def phase_rows(report: dict, run: Path, *, indexed: bool):
    if report.get("scope") != "LOCAL_RUNTIME_R3_NOT_CERTIFICATION":
        raise ValueError("R3 observation report required")
    phases = report.get("phases")
    if not isinstance(phases, dict) or len(phases) > MAX_PHASES:
        raise ValueError("invalid R3 phases")
    index = report.get("artifact_sha256", {})
    if indexed and not isinstance(index, dict):
        raise ValueError("invalid artifact index")
    rows, validated = [], {}
    for name, phase in phases.items():
        if not PHASE.fullmatch(name):
            if name.startswith("gpu_"):
                rows.append({"label": name, "model": "fixture", "gpu": "FAIL",
                             "mcf_status": "UNRECOGNIZED_GPU_PHASE"})
            continue
        if not isinstance(phase, dict):
            raise ValueError("invalid R3 phase")
        gpu = name.startswith("gpu_")
        status = phase.get("status")
        if status != "PASS":
            if gpu:
                rows.append({"label": name, "model": "fixture", "gpu":
                             "N/A" if status in ("BLOCKED", "NOT_APPLICABLE") else "FAIL",
                             "mcf_status": status})
            continue
        try:
            row = phase["data"]
            expected_profile = "gpu" if gpu else "cpu"
            if row["profile"] != expected_profile or not SHA.fullmatch(row["model_sha256"]):
                raise ValueError("invalid profile/model identity")
            fixture = phases["fixture_b" if name == "gpu_b" else "fixture_a"]
            if fixture["status"] != "PASS" or fixture["data"]["sha256"] != row["model_sha256"]:
                raise ValueError("fixture identity mismatch")
            runtime = phases["runtime_" + expected_profile]
            if runtime["status"] != "PASS" or runtime["data"] != row["inventory"]:
                raise ValueError("runtime inventory mismatch")
            if gpu:
                validate_gpu_observation(row)
                if row["offload_total_layers"] != fixture["data"]["full_layer_count"]:
                    raise ValueError("GGUF layer geometry mismatch")
            elif row["layers_requested"] != 0 or row["offloaded_layers_observed"] != 0:
                raise ValueError("CPU offload is not zero")
            shape = workload(row["records"])
            summary = plain(run / name / "SUMMARY.json")
            if read_json(summary) != row:
                raise ValueError("phase/summary mismatch")
            log = plain(run / name / "server.log")
            if not log.is_file():
                raise ValueError("missing server log")
            if indexed:
                for path in (summary, log):
                    key = path.relative_to(run).as_posix()
                    if index.get(key) != digest(path):
                        raise ValueError("artifact hash mismatch: " + key)
            validated[name] = (row, shape)
            if gpu:
                rows.append({"label": name, "model": row["model_sha256"], "gpu": "PASS",
                             "layers": row["offloaded_layers_observed"],
                             "total_layers": row["offload_total_layers"]})
        except (OSError, KeyError, TypeError, ValueError, OverflowError) as exc:
            rows.append({"label": name, "model": "fixture", "gpu": "FAIL" if gpu else "N/A",
                         "mcf_status": "INVALID_OBSERVATION", "reason": str(exc)[:300]})
    return rows, validated


def selected_gpu(report, validated):
    if "gpu_repeat" in validated:
        return validated["gpu_repeat"]
    selected = report.get("selected_trial")
    if not isinstance(selected, dict):
        return None
    for name, pair in validated.items():
        row, _ = pair
        if name.startswith("gpu_sweep_") and (row["layers_requested"], row["kv"], row["tuning"]) == (
                selected.get("layers"), selected.get("kv"), selected.get("tuning")):
            return pair
    return None


def speed_row(pair):
    row, _ = pair
    records = row["records"]
    rates = [r.get("server_decode_tokens_per_second") for r in records]
    return {"category": "near-limit-8192",
            "avg_pred_t_s": statistics.mean(rates) if all(positive(v) for v in rates) else None,
            "avg_latency": statistics.mean(r["elapsed_seconds"] for r in records),
            "accept_rate": None}


def run_script(relative, args, out):
    script = plain(VENDOR / relative)
    # Isolate environment/site packages; admit only the known vendor script directory.
    entry = ("import runpy,sys,pathlib; p=sys.argv[1]; sys.argv=sys.argv[1:]; "
             "sys.path.insert(0,str(pathlib.Path(p).parent)); runpy.run_path(p,run_name='__main__')")
    result = subprocess.run([sys.executable, "-I", "-S", "-B", "-X", "utf8", "-c", entry,
                             str(script), *map(str, args)],
                            cwd=out, capture_output=True, encoding="utf-8", errors="replace",
                            timeout=30, check=False)
    (out / (script.stem + ".log")).write_text(result.stdout + result.stderr, encoding="utf-8")
    return result.returncode


def comparable(first, second):
    return (first[0]["model_sha256"], first[1]) == (second[0]["model_sha256"], second[1])


def timing_rows(old, new):
    """Compare identical profiles and cold workloads, only 3-sample medians."""
    left, right = [], []
    for name in sorted(set(old) & set(new)):
        a, b = old[name], new[name]
        if (not comparable(a, b) or len(a[1]) != 3
                or any(a[0].get(k) != b[0].get(k) for k in ("profile", "layers_requested", "kv", "tuning"))):
            continue
        for field in ("elapsed_seconds", "ttft_seconds"):
            for dest, pair in ((left, a), (right, b)):
                dest.append({"name": name + "/" + field, "status": "PASS",
                             "duration_s": statistics.median(r[field] for r in pair[0]["records"])})
    return left, right


def review(report, run, out, *, indexed=True, baseline=None):
    verify_vendor()
    rows, validated = phase_rows(report, run, indexed=indexed)
    out.mkdir(exist_ok=False)
    result = {"scope": "SECONDARY_UPSTREAM_DIAGNOSTIC_NOT_CERTIFICATION",
              "gates_accepted": 0, "physical_certification": "NOT_RUN",
              "source_report_sha256": digest(run / "RESULTADOS.json") if indexed else None,
              "gpu_records": rows, "validated_phases": sorted(validated)}
    # Original Lemonade checker expects an array, not the MCF R3 schema.
    with (out / "gpu-validation.json").open("x", encoding="utf-8") as stream:
        json.dump(rows, stream, indent=2, allow_nan=False)
    code = run_script("lemonade/check_gpu_offload.py", ["gpu-validation.json"], out)
    result["lemonade_gpu_gate"] = {"status": "PASS" if code == 0 else "FAIL", "exit_code": code}
    cpu, gpu = validated.get("cpu_a"), selected_gpu(report, validated)
    result["koboldcpp_speed_compare"] = {"status": "NOT_RUN", "reason": "no comparable CPU/GPU pair"}
    if cpu and gpu and comparable(cpu, gpu):
        for filename, pair in (("speed-cpu.json", cpu), ("speed-gpu.json", gpu)):
            write_new(out / filename, {"summary": [speed_row(pair)]})
        code = run_script("koboldcpp/speed_bench_compare.py",
                          ["--baseline", out/"speed-cpu.json", "--speculative", out/"speed-gpu.json"], out)
        result["koboldcpp_speed_compare"] = {"status": "PASS" if code == 0 else "FAIL",
            "exit_code": code, "samples_per_profile": len(cpu[1]),
            "scope": "CPU vs GPU, arithmetic means; not speculative decoding or SPEED-Bench dataset"}
    result["chimera_timing_diff"] = {"status": "NOT_RUN", "reason": "no comparable prior R3 report"}
    if baseline is not None:
        prior = read_json(plain(baseline / "RESULTADOS.json"))
        _, old = phase_rows(prior, baseline, indexed=True)
        def identity(r):
            p = r["phases"]
            return (p.get("source", {}).get("data", {}).get("runtime_revision"),
                    p.get("nvidia", {}).get("data", {}).get("gpu", {}).get("driver"))
        before, after = timing_rows(old, validated)
        if before and identity(prior) == identity(report) and all(identity(report)):
            write_new(out/"timings-baseline.json", {"tests": before})
            write_new(out/"timings-current.json", {"tests": after})
            code = run_script("chimera/test_diff.py", [out/"timings-baseline.json",
                              out/"timings-current.json", "--no-color"], out)
            result["chimera_timing_diff"] = {
                "status": "PASS" if code == 0 else "REGRESSION" if code == 1 else "FAIL",
                "exit_code": code, "compared_metrics": len(before),
                "scope": "diagnostic regression threshold from upstream (0.5 s and 20%); not a product gate"}
    write_new(out/"REVIEW.json", result)
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", type=Path, required=True, help="completed R3 directory under EVIDENCIAS")
    parser.add_argument("--baseline", type=Path, help="optional previous R3 directory")
    args = parser.parse_args(argv)
    parent = plain(ROOT / "EVIDENCIAS").resolve()
    def admit(path):
        path = plain(path.absolute()).resolve()
        if path.parent != parent or not path.is_dir() or not path.name.startswith("MCF_MEGACAMPANA_R3_"):
            raise ValueError("only R3 directories directly under EVIDENCIAS are admitted")
        return path
    try:
        run = admit(args.run)
        baseline = admit(args.baseline) if args.baseline else None
        out = parent / ("MCF_UPSTREAM_REVIEW_" + datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
                        + "_" + uuid.uuid4().hex[:8])
        result = review(read_json(plain(run/"RESULTADOS.json")), run, out, baseline=baseline)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        print("EVIDENCIAS:", out, flush=True)
        if result["lemonade_gpu_gate"]["status"] != "PASS":
            return 2
        if result["chimera_timing_diff"]["status"] in {"FAIL", "REGRESSION"}:
            return 2
        if baseline is not None and result["chimera_timing_diff"]["status"] == "NOT_RUN":
            return 3
        return 0 if result["koboldcpp_speed_compare"]["status"] == "PASS" else 3
    except (ValueError, OSError, KeyError, TypeError, subprocess.SubprocessError) as exc:
        print("[REVIEW FAIL]", str(exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
