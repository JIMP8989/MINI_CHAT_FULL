"""R3 local runtime-only observations. Never creates certification receipts.

Plan by default. Execute only with explicit exact source and local server hashes.
Uses the canonical probe and physical monitor; no downloads/builds/installations.
"""
from __future__ import annotations

import argparse
import datetime
import json
import os
import pathlib
import re
import secrets
import statistics
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(ROOT / "tools")]
from check_model import inspect_layout
from evidence import digest, read_json, write_new, validate_gpu_observation, plain_path as local_plain
from physical import Tuning, observe_runtime, smi_path, memory, gpu_sample
from windows_observation import (AdmissionBlocked, checked_capture, native_cuda_inventory,
                                 wait_memory)

PHASES = ("source", "fixture_a", "fixture_b", "runtime_cpu", "runtime_gpu",
          "nvidia", "resources", "cpu_a", "gpu_sweep", "gpu_tuning", "gpu_repeat", "gpu_b", "gpu_a_return")


def exact_hash(value):
    if not isinstance(value, str) or re.fullmatch(r"[0-9a-fA-F]{64}", value) is None:
        raise ValueError("explicit 64-digit SHA-256 required")
    return value.lower()


def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args],
                                   text=True, timeout=30).strip()


def check_source(expected):
    if not re.fullmatch(r"(?:[0-9a-f]{40}|[0-9a-f]{64})", expected or ""):
        raise ValueError("exact reviewed main HEAD required")
    head = git(ROOT, "rev-parse", "HEAD")
    if git(ROOT, "branch", "--show-current") != "main" or head != expected:
        raise ValueError("source differs from reviewed main; no engine started")
    # Evidence/build folders can remain untracked, but executable probe inputs must not change.
    if git(ROOT, "status", "--porcelain=v1", "--untracked-files=all", "--",
           "tools", "config", "scripts/inspect_pascal.ps1"):
        raise ValueError("probe source or configuration modified; no engine started")
    upstream = ROOT / "core/upstream"
    revision = read_json(ROOT / "config/runtime.lock.json")["target_commit"]
    if git(upstream, "rev-parse", "HEAD") != revision or git(upstream, "status", "--porcelain"):
        raise ValueError("upstream source not the locked clean revision")
    return {"head": head, "runtime_revision": revision}


def fixture(models, which):
    lock = ROOT / "config" / ("lab_model.lock.json" if which == "a" else "lab_model_b.lock.json")
    spec = read_json(lock)
    path = models / spec["file"]
    if not path.is_file():
        raise FileNotFoundError(spec["file"])
    local_plain(path)
    if path.stat().st_size != spec["bytes"] or digest(path) != exact_hash(spec["sha256"]):
        raise ValueError("LAB fixture identity mismatch")
    layout = inspect_layout(path)
    blocks = layout["stored_block_tensor_bytes"]
    n = len(blocks)
    if not 1 <= n <= 128 or set(blocks) != {str(i) for i in range(n)}:
        raise ValueError("unsupported block geometry")
    return path, {"name": path.name, "bytes": spec["bytes"], "sha256": spec["sha256"],
                  "blocks": n, "full_layer_count": n+1}


def inventory(directory):
    local_plain(directory)
    paths = sorted(p for p in directory.iterdir() if p.suffix.lower() in {".dll", ".exe"})
    if not 1 <= len(paths) <= 80:
        raise ValueError("unexpected binary inventory")
    rows = {}
    for path in paths:
        local_plain(path)
        if not path.is_file():
            raise ValueError("unexpected binary entry")
        rows[path.name] = {"bytes": path.stat().st_size, "sha256": digest(path)}
    return rows


def reviewed_inventory(profile, receipt, rows):
    """Bind all executable files to the already reviewed original operator receipt."""
    from assemble_local import RECEIPTS, SERVERS, exact_json, reference_rows
    receipt = local_plain(pathlib.Path(receipt).absolute())
    evidence = local_plain(ROOT / "EVIDENCIAS")
    if receipt.parent.resolve() != evidence.resolve() or not receipt.is_dir():
        raise ValueError("reviewed receipt must be a direct EVIDENCIAS subdirectory")
    path = local_plain(receipt / f"inventory-{profile}.json")
    record = exact_json(path, RECEIPTS[profile])
    expected = reference_rows(record, SERVERS[profile])
    if rows != {r["name"]: {"bytes": r["bytes"], "sha256": r["sha256"]} for r in expected}:
        raise ValueError("runtime binary inventory differs from reviewed receipt")
    return record


def runtime(profile, sha, out, reviewed_receipt=None):
    directory = ROOT / "core" / ("build-ninja-cpu" if profile == "cpu" else "build-ninja-gpu") / "bin"
    binary = local_plain(directory / "llama-server.exe")
    expected = exact_hash(sha)
    if digest(binary) != expected:
        raise ValueError("local server differs from independently supplied build SHA-256")
    rows = inventory(directory)
    if rows["llama-server.exe"]["sha256"] != expected:
        raise ValueError("server changed during inventory")
    details = {"server_sha256": expected, "files": rows,
               "scope": "local build hashes; DLLs observed, not independently attested"}
    if reviewed_receipt is not None:
        reviewed_inventory(profile, reviewed_receipt, rows)
        details["reviewed_receipt_match"] = True
    write_new(out/f"inventory-{profile}-observed.json", details)
    cuda_bin = None
    env = {k: os.environ[k] for k in ("SystemRoot", "WINDIR", "SystemDrive", "TEMP", "TMP",
                                     "USERPROFILE", "LOCALAPPDATA") if k in os.environ}
    system = pathlib.Path(env["SystemRoot"])
    paths = [directory, system/"System32", system]
    if profile == "gpu":
        cuda_bin = pathlib.Path(os.environ["ProgramFiles"]) / "NVIDIA GPU Computing Toolkit/CUDA/v12.9/bin"
        local_plain(cuda_bin)
        paths.insert(1, cuda_bin)
        env["PATH"] = os.pathsep.join(map(str, paths))
        details["static_sm61"] = native_cuda_inventory(
            cuda_bin, directory, env, out, expected, rows["ggml-cuda.dll"]["sha256"])
    env["PATH"] = os.pathsep.join(map(str, paths))
    rev = read_json(ROOT / "config/runtime.lock.json")["target_commit"][:7]
    # Explicit local-build execution is diagnostic only, never publisher attestation.
    stdout, stderr = checked_capture([binary, "--version"], cwd=directory, env=env,
                                     timeout=30, log=out/f"version-{profile}.log")
    text = stdout + stderr
    if rev not in text:
        raise ValueError("server revision not confirmed")
    if profile == "gpu":
        stdout, stderr = checked_capture([binary, "--list-devices"], cwd=directory, env=env,
                                         timeout=30, log=out/"cuda-devices.log")
        text = stdout + stderr
        if re.search(r"CUDA0[^\r\n]*GTX\s*1050", text, re.I) is None:
            raise ValueError("CUDA0 GTX 1050 device enumeration not confirmed")
    write_new(out/f"inventory-{profile}.json", details)
    return directory, cuda_bin, details


def gpu_trials(blocks):
    if type(blocks) is not int or not 1 <= blocks <= 128:
        raise ValueError("unsupported block count")
    full = min(blocks+1, 128)
    # Higher offload first; smaller profile only as independent evidence, not concealed fallback.
    return [(v, "f16") for v in sorted({full, min(full, max(2, blocks//2+1))}, reverse=True)]


def signature(row):
    return (row["model_sha256"], tuple(sorted(
        (r["context"], r["prompt_tokens"], r["output_limit"], r["usage"]["completion_tokens"])
        for r in row["records"])))


def compare(reference, candidate):
    if signature(reference) != signature(candidate) or len(set(signature(reference)[1])) != 1:
        return None
    return (statistics.median(r["end_to_end_tokens_per_second"] for r in candidate["records"]) /
            statistics.median(r["end_to_end_tokens_per_second"] for r in reference["records"]))


def rank(rows):
    """Choose among comparable near-limit runs; don't imply the measured optimum."""
    if not rows:
        raise ValueError("no successful GPU profile")
    reference = rows[0]
    valid = [r for r in rows if compare(reference, r) is not None]
    if not valid:
        raise ValueError("non-comparable measured workloads")
    return max(valid, key=lambda r: statistics.median(
        v["end_to_end_tokens_per_second"] for v in r["records"]))


def run(args, *, on_evidence=None):
    if os.name != "nt":
        raise RuntimeError("Windows required for execute; use default plan elsewhere")
    models = local_plain(pathlib.Path(args.models).absolute())
    ev = ROOT / "EVIDENCIAS"
    ev.mkdir(exist_ok=True)
    local_plain(ev)
    out = ev / ("MCF_MEGACAMPANA_R3_" + datetime.datetime.now().strftime("%Y%m%d_%H%M%S") +
                "_" + secrets.token_hex(4))
    out.mkdir()
    if on_evidence is not None:
        on_evidence(out)
    report = {"scope": "LOCAL_RUNTIME_R3_NOT_CERTIFICATION", "physical_certification": "NOT_RUN",
              "commercial": "NO_GO", "gates_accepted": 0, "phases": {}, "result": "INCOMPLETE",
              "sample_policy": "QUICK_GPU_FIRST_SINGLE_SAMPLE" if args.quick else "STANDARD_REPEATED",
              "near_timeout_seconds": args.near_timeout_seconds, "cache_reuse": args.cache_reuse,
              "gpu_only": args.gpu_only}
    def save():
        tmp = out/"RESULTADOS.tmp"
        tmp.write_text(json.dumps(report, indent=2, ensure_ascii=False, allow_nan=False), encoding="utf-8")
        tmp.replace(out/"RESULTADOS.json")
    def phase(name, action):
        print("[RUN]", name, flush=True)
        report["phases"][name] = {"status": "RUNNING"}
        save()
        try:
            value = action()
            report["phases"][name] = {"status": "PASS", "data": value}
        except KeyboardInterrupt:
            report["phases"][name] = {"status": "INTERRUPTED", "reason": "operator interruption"}
            save()
            raise
        except TimeoutError as exc:
            report["phases"][name] = {"status": "TIMEOUT", "reason": str(exc)[:600]}
            value = None
        except (FileNotFoundError, AdmissionBlocked) as exc:
            report["phases"][name] = {"status": "BLOCKED", "reason": str(exc)}
            value = None
        except Exception as exc:
            report["phases"][name] = {"status": "FAIL", "reason": f"{type(exc).__name__}: {exc}"[:600]}
            value = None
        save()
        print("["+report["phases"][name]["status"]+"]", name, flush=True)
        if value is None:
            print("  ", report["phases"][name].get("reason", ""), flush=True)
        return value
    def skip(name, reason):
        report["phases"][name] = {"status": "BLOCKED", "reason": reason}
        save()

    print("EVIDENCIAS:", out, flush=True)
    save()
    try:
        if not phase("source", lambda: check_source(args.expected_head)):
            return 2
        fixtures, runtimes = {}, {}
        for which in ("a", "b"):
            def load_fixture(which=which):
                fixtures[which] = fixture(models, which)
                return fixtures[which][1]
            phase("fixture_"+which, load_fixture)
        # GPU-only is a new diagnostic scope, not reuse of a formal CPU receipt.
        profiles = ("gpu",) if args.gpu_only else ("cpu", "gpu")
        if args.gpu_only:
            for name in ("runtime_cpu", "cpu_a"):
                report["phases"][name] = {"status": "NOT_RUN", "reason": "explicit GPU-only diagnostic; historical CPU evidence unchanged"}
            save()
        for profile in profiles:
            def load_runtime(profile=profile):
                runtimes[profile] = runtime(profile, getattr(args, profile+"_sha256"), out, args.reviewed_receipt)
                return runtimes[profile][2]
            phase("runtime_"+profile, load_runtime)
        def load_nvidia():
            path = smi_path(log=out/"nvidia-signature.log")
            identity = read_json(out/"nvidia-identity.json")
            if digest(path) != identity["sha256"]:
                raise ValueError("NVIDIA utility changed after admission")
            row = gpu_sample(path, log=out/"nvidia-query.log")
            write_new(out/"nvidia-baseline.json", row)
            return {"path": str(path), "identity": identity, "gpu": row}
        nvidia = phase("nvidia", load_nvidia)
        smi = nvidia["path"] if nvidia is not None else None
        # Do not enter the workload stages if a requested GPU-only/quick run
        # cannot admit the exact GPU or its runtime.
        if (args.gpu_only or args.quick) and (smi is None or "gpu" not in runtimes or "a" not in fixtures):
            report["halt_reason"] = "GPU preflight incomplete; no inference started"
            for name in ("resources", "gpu_sweep_1", "gpu_sweep_2", "gpu_repeat", "gpu_b", "gpu_a_return"):
                skip(name, report["halt_reason"])
            if not args.gpu_only:
                skip("cpu_a", report["halt_reason"])
            return 2
        def admit_memory():
            def record(row):
                with (out/"memory-admission.jsonl").open("a", encoding="utf-8") as trace:
                    trace.write(json.dumps(row, allow_nan=False) + "\n")
                print(f"[MEMORY] available={row['ram_available_mib']} MiB; commit={row['commit_available_mib']} MiB; required=4096 each", flush=True)
            return wait_memory(memory, seconds=args.memory_wait_seconds, emit=record)
        resources = phase("resources", admit_memory)
        if resources is None:
            report["halt_reason"] = "memory admission not met; no inference started"
            for name in ("cpu_a", "gpu_sweep_1", "gpu_sweep_2", "gpu_repeat", "gpu_b", "gpu_a_return"):
                if name != "cpu_a" or not args.gpu_only:
                    skip(name, report["halt_reason"])
            return 2
        halt_reason = None
        def observe(name, profile, which, layers=0, kv="f16", tuning=Tuning(), short=0, near=1):
            nonlocal halt_reason
            if halt_reason:
                skip(name, halt_reason)
                return None
            if profile not in runtimes or which not in fixtures or (profile == "gpu" and smi is None):
                skip(name, "fixture/runtime/GPU unavailable")
                return None
            def action():
                directory, cuda, inv = runtimes[profile]
                model, meta = fixtures[which]
                # Recheck exact inputs before each profile, preserve every phase.
                if inventory(directory) != inv["files"] or digest(model) != meta["sha256"]:
                    raise ValueError("runtime/model changed since preflight")
                if smi and digest(pathlib.Path(smi)) != nvidia["identity"]["sha256"]:
                    raise ValueError("NVIDIA utility changed since preflight")
                folder = out/name
                folder.mkdir()
                row = observe_runtime(directory, model, layers, kv, near, folder/"server.log",
                                      pathlib.Path(smi) if smi else None, profile=profile,
                                      inventory=inv, tuning=tuning, short_samples=short, cuda_bin=cuda,
                                      diagnostic_dir=folder, thermal_guard=True,
                                      near_timeout_seconds=args.near_timeout_seconds,
                                      expected_total=meta["full_layer_count"] if profile == "gpu" else None,
                                      warm_cache=args.cache_reuse and name.startswith("gpu_sweep_"),
                                      progress=lambda s: print(f"[MEASURE] {name}: {s}", flush=True))
                if profile == "gpu":
                    validate_gpu_observation(row)
                    if row["offload_total_layers"] != meta["full_layer_count"]:
                        raise ValueError("offload total does not match audited GGUF")
                if inventory(directory) != inv["files"] or digest(model) != meta["sha256"]:
                    raise ValueError("runtime/model changed during observation")
                write_new(folder/"SUMMARY.json", row)
                return row
            result = phase(name, action)
            if result is None:
                reason = report["phases"][name].get("reason", "")
                monitor = out/name/"monitor.json"
                issues = read_json(monitor).get("issues", []) if monitor.is_file() else []
                # A pressure or monitor failure stops the remaining workload instead of retrying hot.
                if reason.startswith("StartupObservabilityError:"):
                    # A shared logging contract failure is not a layer-tuning failure.
                    halt_reason = "R3 stopped: GPU startup observability incomplete; no retry"
                    report["halt_reason"] = halt_reason
                    save()
                elif issues or any(word in reason.lower() for word in
                                 ("thermal", "temperature", "resource reserve", "headroom", "minimum=")):
                    halt_reason = "R3 stopped for resource/monitor admission; cool and inspect evidence"
                    report["halt_reason"] = halt_reason
                    save()
            return result
        count = 1 if args.quick else 3
        cpu = None if args.quick or args.gpu_only else observe("cpu_a", "cpu", "a", short=count, near=count)
        stable = []
        if "a" in fixtures:
            for i, (layers, kv) in enumerate(gpu_trials(fixtures["a"][1]["blocks"])):
                row = observe(f"gpu_sweep_{i+1}", "gpu", "a", layers, kv, short=1)
                if row is not None:
                    stable.append(row)
                    if not args.tune:  # diagnostic fast path: first stable profile
                        break
        if stable and args.tune and not halt_reason:
            base = rank(stable)
            for i, profile in enumerate((Tuning(4,8,256,128), Tuning(4,4,128,64),
                                         Tuning(4,4,512,128))):
                row = observe(f"gpu_tuning_{i+1}", "gpu", "a", base["layers_requested"],
                              base["kv"], profile)
                if row is not None:
                    stable.append(row)
            row = observe("gpu_kv_q8", "gpu", "a", base["layers_requested"], "q8_0")
            if row is not None:
                stable.append(row)
        if not stable or halt_reason:
            if args.quick and not args.gpu_only:
                skip("cpu_a", halt_reason or "quick mode: GPU prerequisite not confirmed; no CPU repetition")
            skip("gpu_repeat", halt_reason or "no positively observed GPU profile")
            skip("gpu_b", "no positively observed GPU profile")
            skip("gpu_a_return", "no positively observed GPU profile")
            return 2
        winner = rank(stable)
        chosen = Tuning(**winner["tuning"])
        layers, kv = winner["layers_requested"], winner["kv"]
        report["selected_trial"] = {"layers": layers, "kv": kv, "tuning": winner["tuning"],
                                    "scope": "candidate from comparable local observations, not product default"}
        save()
        if args.quick:
            # The successful sweep already measured one cold short and one near-limit
            # request. Do not repeat identical work or label an omitted test as PASS.
            gpu = winner
            report["phases"]["gpu_repeat"] = {"status": "NOT_APPLICABLE",
                 "reason": "quick mode uses the successful measured sweep; no repeated benchmark"}
            report["gpu_primary_evidence"] = "gpu_sweep"
            save()
        else:
            gpu = observe("gpu_repeat", "gpu", "a", layers, kv, chosen, short=count, near=count)
        b = None
        if gpu and "b" in fixtures:
            b = observe("gpu_b", "gpu", "b", min(layers, fixtures["b"][1]["full_layer_count"]), kv, chosen)
        else:
            skip("gpu_b", "fixture B or repeat unavailable")
        returned = observe("gpu_a_return", "gpu", "a", layers, kv, chosen) if b else None
        if not b:
            skip("gpu_a_return", "A/B/A incomplete; A observation retained")
        if args.quick and not args.gpu_only:
            cpu = observe("cpu_a", "cpu", "a", short=count, near=count) if gpu else None
            if not gpu:
                skip("cpu_a", "quick mode: selected GPU profile did not pass")
        if cpu and gpu:
            report["cpu_gpu_near_speed_ratio"] = compare(cpu, gpu)
            report["scope_result"] = "CPU_GPU_A_OBSERVED"
            if b and returned:
                report["scope_result"] = "CPU_GPU_A_B_A_OBSERVED"
                report["result"] = "LOCAL_RUNTIME_OBSERVATIONS_COMPLETE"
                return 0
            report["result"] = "LOCAL_RUNTIME_A_OBSERVED_B_OR_RETURN_INCOMPLETE"
            return 3  # valuable A evidence, incomplete full local campaign
        if gpu and args.gpu_only:
            report["scope_result"] = "GPU_ONLY_A_B_A_OBSERVED" if b and returned else "GPU_ONLY_A_OBSERVED_SWITCH_INCOMPLETE"
            report["result"] = "LOCAL_GPU_ONLY_OBSERVATIONS_COMPLETE" if b and returned else "LOCAL_GPU_OBSERVED_PARTIAL"
            return 3  # combined CPU/GPU scope and formal certification remain incomplete
        if gpu:
            report["scope_result"] = "GPU_A_B_A_OBSERVED_CPU_INCOMPLETE" if b and returned else "GPU_A_OBSERVED_CPU_OR_SWITCH_INCOMPLETE"
            report["result"] = "LOCAL_GPU_OBSERVED_PARTIAL"
            return 3
        return 2
    except KeyboardInterrupt:
        report["result"] = "INTERRUPTED"
        return 130
    finally:
        # Secondary upstream diagnostics never replace canonical observations or exit status.
        try:
            from review_runtime import review
            report["upstream_review"] = review(report, out, out/"UPSTREAM_REVIEW", indexed=False)
            print("[UPSTREAM REVIEW]", report["upstream_review"]["lemonade_gpu_gate"]["status"], flush=True)
        except Exception as exc:
            report["upstream_review"] = {"status": "INCOMPLETE", "reason": str(exc)[:300]}
            print("[UPSTREAM REVIEW INCOMPLETE]", str(exc)[:300], flush=True)
        try:
            artifacts = {}
            for path in sorted(out.rglob("*")):
                if path.is_file() and not path.is_symlink() and path.name not in {"RESULTADOS.json", "RESULTADOS.tmp"}:
                    artifacts[path.relative_to(out).as_posix()] = digest(path)
            report["artifact_sha256"] = artifacts
        except OSError as exc:
            report["artifact_index_error"] = str(exc)[:160]
            report["result"] = "INCOMPLETE_ARTIFACT_INDEX"
        save()
        print("RESULT:", report["result"], "\nEVIDENCIAS:", out, flush=True)
        if "artifact_index_error" in report:
            raise RuntimeError("artifact SHA index incomplete")


def main(argv=None, *, on_evidence=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--execute", action="store_true", help="explicitly run local verified binaries")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--tune", action="store_true", help="extra bounded GPU thread/batch/KV trials")
    mode.add_argument("--quick", action="store_true", help="GPU first; one short and one near-limit sample per primary profile; no tuning")
    parser.add_argument("--memory-wait-seconds", type=int, default=0, help="bounded wait for original 4096 MiB RAM and commit reserves (0..300)")
    parser.add_argument("--near-timeout-seconds", type=int, default=180,
                        help="local observation only: near-limit SSE/HTTP deadline 180..900 seconds")
    parser.add_argument("--gpu-only", action="store_true", help="diagnostic GPU observations only; do not execute CPU runtime or inference")
    parser.add_argument("--cache-reuse", action="store_true", help="optional warm repeat of identical GPU near-limit prompt; not part of cold score")
    parser.add_argument("--expected-head")
    parser.add_argument("--reviewed-receipt", type=pathlib.Path, help="verify every binary against original reviewed R3 receipts before execution")
    parser.add_argument("--cpu-sha256")
    parser.add_argument("--gpu-sha256")
    parser.add_argument("--models", default=str(pathlib.Path.home()/"Desktop/MODELOS IA LOCAL"))
    args = parser.parse_args(argv)
    if not 180 <= args.near_timeout_seconds <= 900:
        parser.error("--near-timeout-seconds must be 180..900")
    if not 0 <= args.memory_wait_seconds <= 300:
        parser.error("--memory-wait-seconds must be 0..300")
    if not args.execute:
        print(json.dumps({"campaign": "MCF-R3", "mode": "PLAN", "phases": PHASES,
                          "tuning": args.tune, "quick": args.quick, "gpu_only": args.gpu_only,
                          "sample_policy": "QUICK_GPU_FIRST_SINGLE_SAMPLE" if args.quick else "STANDARD_REPEATED",
                          "memory_wait_seconds": args.memory_wait_seconds,
                          "near_timeout_seconds": args.near_timeout_seconds, "cache_reuse": args.cache_reuse,
                          "physical_certification": "NOT_RUN",
                          "commercial": "NO_GO"}, indent=2))
        return 0
    if not args.expected_head or not args.cpu_sha256 or not args.gpu_sha256:
        parser.error("--execute requires --expected-head, --cpu-sha256 and --gpu-sha256")
    exact_hash(args.cpu_sha256)
    exact_hash(args.gpu_sha256)
    if args.reviewed_receipt is not None:
        from assemble_local import SERVERS
        if any(exact_hash(getattr(args, p+"_sha256")) != SERVERS[p] for p in ("cpu", "gpu")):
            parser.error("reviewed receipt requires the corresponding reviewed server hashes")
    return run(args, on_evidence=on_evidence)


if __name__ == "__main__":
    raise SystemExit(main())
