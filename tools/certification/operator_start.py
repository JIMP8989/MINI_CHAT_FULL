"""Operator entry for MCF-CLOSE-003. Readiness and reviewed R3, never gate receipts."""
from __future__ import annotations

import argparse
import ctypes
import json
import os
import pathlib
import re
import shutil
import sys
import time
import uuid
import zipfile

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(ROOT / "tools")]
import assemble_local
import campaign
import runtime_r3
from evidence import digest, read_json, utc, write_new
from physical import gpu_sample, memory, network_snapshot, passive_command, smi_path
from verify_candidate import verify_candidate

STATES = {"PASS", "FAIL", "BLOCKED", "NOT_RUN"}
TOOLS = ("git", "python", "pwsh", "cargo", "rustc", "cmake", "ninja", "nvcc",
         "cuobjdump", "cl", "node", "dotnet", "tauri-driver", "msedgedriver",
         "cargo-deny", "cargo-cyclonedx")
R3_DIRS = {"cpu": "build-ninja-cpu", "gpu": "build-ninja-gpu"}


def report_row(status, detail=None):
    if status not in STATES:
        raise ValueError("invalid readiness state")
    return {"status": status, "detail": detail}


def attempt(rows, name, action):
    start = time.monotonic()
    print("[CHECK]", name, flush=True)
    try:
        result = report_row("PASS", action())
    except (FileNotFoundError, campaign.Blocked, runtime_r3.AdmissionBlocked) as exc:
        result = report_row("BLOCKED", str(exc)[:700])
    except Exception as exc:
        result = report_row("FAIL", f"{type(exc).__name__}: {exc}"[:700])
    result["duration_seconds"] = round(time.monotonic() - start, 3)
    rows[name] = result
    print("[" + result["status"] + "]", name, flush=True)
    if result["status"] != "PASS":
        print(" ", result["detail"], flush=True)
    return result


def new_diagnostic(parent, checkout):
    parent = pathlib.Path(parent).absolute()
    runtime_r3.local_plain(parent)
    if not parent.is_dir() or parent.resolve().is_relative_to(checkout.resolve()):
        raise ValueError("diagnostic parent must be an existing directory outside checkout")
    name = "MCF_DIAGNOSTICO_" + time.strftime("%Y%m%d_%H%M%S", time.gmtime()) + "_" + uuid.uuid4().hex[:8]
    out = parent / name
    out.mkdir()
    return out


def source_identity(expected):
    if not re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", expected or ""):
        raise ValueError("reviewed full HEAD required")
    if runtime_r3.git(ROOT, "rev-parse", "HEAD") != expected or runtime_r3.git(ROOT, "branch", "--show-current") != "main":
        raise campaign.Blocked("source HEAD or branch differs; reconcile first")
    remote = runtime_r3.git(ROOT, "remote", "get-url", "origin")
    if not re.fullmatch(r"(?:https://github\.com/|git@github\.com:)JIMP8989/MINI_CHAT_FULL(?:\.git)?/?", remote, re.I):
        raise campaign.Blocked("origin is not the authorized repository")
    if runtime_r3.git(ROOT, "--no-optional-locks", "status", "--porcelain=v1"):
        raise campaign.Blocked("working tree not clean; preserve local changes")
    return {"head": expected, "branch": "main", "remote": "JIMP8989/MINI_CHAT_FULL"}


def find_receipt(evidence_root, explicit=None):
    evidence_root = runtime_r3.local_plain(evidence_root.absolute())
    if not evidence_root.is_dir():
        raise FileNotFoundError("historical EVIDENCIAS directory missing")
    if explicit is not None:
        candidates = [pathlib.Path(explicit).absolute()]
    else:
        # Bound lookup to historical R3 directories, not personal files or all disks.
        candidates = sorted(evidence_root.glob("MCF_MEGACAMPANA_R3_*"),
                            key=lambda p: p.name, reverse=True)
        if len(candidates) > 1000:
            raise campaign.Blocked("too many historical directories; specify reviewed receipt")
    for folder in candidates:
        try:
            runtime_r3.local_plain(folder)
            if folder.parent.resolve() != evidence_root.resolve() or not folder.is_dir():
                raise ValueError("receipt must be a direct EVIDENCIAS subdirectory")
            for profile in R3_DIRS:
                path = folder / f"inventory-{profile}.json"
                runtime_r3.local_plain(path)
                record = assemble_local.exact_json(path, assemble_local.RECEIPTS[profile])
                assemble_local.reference_rows(record, assemble_local.SERVERS[profile])
            return folder
        except (OSError, ValueError, KeyError, TypeError):
            if explicit is not None:
                raise ValueError("explicit receipt does not match reviewed historical bytes")
    raise campaign.Blocked("reviewed historical CPU/GPU receipts not found; preserve originals")


def compare_runtime(profile, folder, directory):
    # This is the existing independently reviewed receipt, not a self-generated trust record.
    actual = runtime_r3.inventory(directory)
    record = runtime_r3.reviewed_inventory(profile, folder, actual)
    return {"server_sha256": record["server_sha256"], "binary_count": len(actual),
            "files": actual, "scope": "MATCH_REVIEWED_LOCAL_OBSERVATION_NOT_PUBLISHER_ATTESTATION"}


def target_hardware():
    raw = passive_command(
        "$o=Get-CimInstance Win32_OperatingSystem;"
        "$c=@(Get-CimInstance Win32_Processor);"
        "$m=Get-CimInstance Win32_ComputerSystem;"
        "[ordered]@{os=$o.Caption;build=$o.BuildNumber;architecture=$o.OSArchitecture;"
        "manufacturer=$m.Manufacturer;model=$m.Model;"
        "cpu=@($c|ForEach-Object {[ordered]@{name=$_.Name;cores=$_.NumberOfCores;"
        "logical=$_.NumberOfLogicalProcessors}})}|ConvertTo-Json -Depth 5 -Compress")
    data = json.loads(raw)
    cpu = data["cpu"]
    data["avx2"] = bool(ctypes.windll.kernel32.IsProcessorFeaturePresent(40))
    data["process_bits"] = ctypes.sizeof(ctypes.c_void_p) * 8
    if (len(cpu) != 1 or "i7-7700HQ" not in cpu[0]["name"] or cpu[0]["cores"] != 4
            or cpu[0]["logical"] != 8 or "Windows 11" not in data["os"]
            or not data["avx2"] or data["process_bits"] != 64):
        raise campaign.Blocked("target Windows 11/i7-7700HQ/AVX2 x64 not observed")
    return data


def memory_observation():
    row = memory()
    if row["ram_total_mib"] < 14500:
        raise campaign.Blocked("target RAM not observed")
    return {**row, "admission_4096_mib": min(row["ram_available_mib"], row["commit_available_mib"]) >= 4096}


def observe_nvidia(out):
    smi = smi_path(log=out / "nvidia-signature.log")
    identity = read_json(out / "nvidia-identity.json")
    if digest(smi) != identity["sha256"]:
        raise ValueError("NVIDIA utility changed after admission")
    return gpu_sample(smi, log=out / "nvidia-query.log")


def tool_inventory():
    return {"python_executable": sys.executable, "python_version": sys.version.split()[0],
            "paths": {name: shutil.which(name) for name in TOOLS},
            "scope": "discovery only; absence from PATH is not proof of absence from Windows"}


def formal_tools():
    required = ("git", "cargo", "rustc", "nvcc", "cmake", "cargo-deny", "cargo-cyclonedx")
    found = {name: shutil.which(name) for name in required}
    missing = [name for name, path in found.items() if not path]
    if missing:
        raise campaign.Blocked("formal tools not found in PATH: " + ", ".join(missing))
    return found


def canonical_build():
    lock = read_json(ROOT / "config/runtime.lock.json")
    rev = lock["target_commit"]
    build = ROOT / "core" / ("build-gpu-" + rev[:12])
    cache = build / "CMakeCache.txt"
    runtime_r3.local_plain(cache)
    if not cache.is_file() or not re.search(r"(?m)^CMAKE_CUDA_ARCHITECTURES:[^=\n]+=61-real\s*$",
                                              cache.read_text(encoding="utf-8")):
        raise campaign.Blocked("formal canonical 61-real CMake cache not found; R3 build is not sufficient")
    return {"path": str(build), "cache_sha256": digest(cache)}


def lab_ready():
    campaign.lab_identity()
    data = pathlib.Path(os.environ["LOCALAPPDATA"]) / "io.nexusagent.minichat"
    if data.exists() or data.is_symlink():
        raise campaign.Blocked("LAB application-data folder already exists")
    return {"disposable_account": True, "application_data_absent": True}


def inspect_request(request, expected):
    request = runtime_r3.local_plain(pathlib.Path(request).absolute())
    req = read_json(request)
    paths = campaign.inputs(req)
    current = verify_candidate(paths["candidate"], req["candidate_sha256"])
    previous = verify_candidate(paths["previous"], req["previous_sha256"])
    if current["revision"] != expected or previous["revision"] == expected:
        raise campaign.Blocked("candidate not exact HEAD or prior revision not distinct")
    with zipfile.ZipFile(paths["candidate"]) as archive:
        if json.loads(archive.read("VERSION.json")).get("gpu") is not True:
            raise campaign.Blocked("formal full candidate lacks CUDA runtime")
    return {"request_sha256": campaign.request_digest(req), "candidate": current, "previous": previous,
            "scope": "input verification only; independent provenance, authentic E2E and quality still required"}


def local_eligible(rows):
    passed = lambda name: rows.get(name, {}).get("status") == "PASS"
    # R3 independently admits GPU or CPU, permits absent fixture B, and waits for RAM if low.
    return (all(passed(k) for k in ("source", "upstream", "hardware", "memory", "fixture_a", "receipt"))
            and (passed("runtime_cpu") or (passed("runtime_gpu") and passed("nvidia"))))


def r3_args(args, receipt):
    values = ["--execute", "--expected-head", args.expected_head,
              "--models", str(args.models), "--reviewed-receipt", str(receipt),
              "--cpu-sha256", assemble_local.SERVERS["cpu"],
              "--gpu-sha256", assemble_local.SERVERS["gpu"],
              "--near-timeout-seconds", str(args.near_timeout_seconds),
              "--memory-wait-seconds", str(args.memory_wait_seconds)]
    if args.quick:
        values.append("--quick")
    elif args.tune:
        values.append("--tune")
    if args.cache_reuse:
        values.append("--cache-reuse")
    return values


def index_diagnostic(out):
    entries = {path.name: digest(path) for path in sorted(out.iterdir())
               if path.is_file() and not path.is_symlink()}
    write_new(out / "SHA256.json", entries)


def native_windows():
    return os.name == "nt"


def run(args):
    if not native_windows():
        print("BLOCKED: native Windows required", file=sys.stderr)
        return 70
    out = new_diagnostic(args.diagnostic_parent, ROOT)
    print("DIAGNOSTICO:", out, flush=True)
    rows = {}
    result = {"scope": "OPERATOR_READINESS_NOT_CERTIFICATION", "created_utc": utc(),
              "expected_head": args.expected_head, "profile": args.profile, "checks": rows,
              "physical_certification": "NOT_RUN", "gates_accepted": 0, "commercial": "NO_GO"}
    receipt = None
    try:
        attempt(rows, "source", lambda: source_identity(args.expected_head))
        attempt(rows, "hardware", target_hardware)
        attempt(rows, "memory", memory_observation)
        attempt(rows, "nvidia", lambda: observe_nvidia(out))
        attempt(rows, "toolchain", tool_inventory)
        attempt(rows, "disk", lambda: {"diagnostic_free_bytes": shutil.disk_usage(out).free,
                                        "checkout_free_bytes": shutil.disk_usage(ROOT).free})
        if rows["source"]["status"] == "PASS":
            attempt(rows, "upstream", lambda: runtime_r3.check_source(args.expected_head))
            for which in ("a", "b"):
                attempt(rows, "fixture_" + which, lambda which=which: runtime_r3.fixture(args.models, which)[1])
            def historical():
                nonlocal receipt
                receipt = find_receipt(ROOT / "EVIDENCIAS", args.receipt)
                return {"directory": str(receipt), "receipt_sha256": assemble_local.RECEIPTS}
            attempt(rows, "receipt", historical)
            for profile, name in R3_DIRS.items():
                if receipt:
                    attempt(rows, "runtime_" + profile, lambda p=profile, n=name:
                            compare_runtime(p, receipt, ROOT / "core" / n / "bin"))
                else:
                    rows["runtime_" + profile] = report_row("BLOCKED", "reviewed receipt missing")
            attempt(rows, "formal_build_cache", canonical_build)
        else:
            for k in ("upstream", "fixture_a", "fixture_b", "receipt", "runtime_cpu", "runtime_gpu", "formal_build_cache"):
                rows[k] = report_row("BLOCKED", "source not eligible")
        attempt(rows, "formal_webview2", campaign.webview_versions)
        attempt(rows, "formal_tools", formal_tools)
        attempt(rows, "formal_lab_account", lab_ready)
        attempt(rows, "formal_offline", network_snapshot)
        if args.request and rows["source"]["status"] == "PASS":
            attempt(rows, "formal_request", lambda: inspect_request(args.request, args.expected_head))
        else:
            rows["formal_request"] = report_row("NOT_RUN", "explicit reviewed request required")
        result["r3_eligible"] = local_eligible(rows)
        result["formal_certification"] = "NOT_RUN"
    except KeyboardInterrupt:
        result["interrupted"] = True
        return 130
    finally:
        write_new(out / "READINESS.json", result)
        if result.get("interrupted"):
            index_diagnostic(out)
    print("READINESS:", out / "READINESS.json", flush=True)
    if args.profile == "Readiness":
        index_diagnostic(out)
        return 0 if result["r3_eligible"] else 70
    if not result["r3_eligible"]:
        index_diagnostic(out)
        print("BLOCKED: see READINESS.json; no engine started", flush=True)
        return 70
    # Existing R3 checks again before executing binaries and before each profile.
    print("[RUN] canonical R3; synthetic inference only, no product history", flush=True)
    code = 2
    r3_directory = None
    def remember(folder):
        nonlocal r3_directory
        r3_directory = str(folder)
    try:
        code = runtime_r3.main(r3_args(args, receipt), on_evidence=remember)
        return code
    except KeyboardInterrupt:
        code = 130
        return code
    finally:
        write_new(out / "LOCAL_R3_EXECUTION.json",
                  {"exit_code": code, "physical_certification": "NOT_RUN",
                   "gates_accepted": 0, "commercial": "NO_GO",
                   "r3_evidence_directory": r3_directory,
                   "evidence_scope": "local runtime observations, not formal receipts"})
        index_diagnostic(out)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", choices=("Readiness", "LocalR3"), default="Readiness")
    parser.add_argument("--expected-head", required=True)
    parser.add_argument("--models", type=pathlib.Path, default=ROOT.parent / "MODELOS IA LOCAL")
    parser.add_argument("--diagnostic-parent", type=pathlib.Path, default=ROOT.parent)
    parser.add_argument("--receipt", type=pathlib.Path)
    parser.add_argument("--request", type=pathlib.Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--quick", action="store_true")
    mode.add_argument("--tune", action="store_true")
    parser.add_argument("--cache-reuse", action="store_true")
    parser.add_argument("--near-timeout-seconds", type=int, default=600)
    parser.add_argument("--memory-wait-seconds", type=int, default=180)
    args = parser.parse_args(argv)
    if not re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", args.expected_head):
        parser.error("full reviewed HEAD required")
    if not 180 <= args.near_timeout_seconds <= 900 or not 0 <= args.memory_wait_seconds <= 300:
        parser.error("invalid bounded R3 limits")
    try:
        return run(args)
    except (OSError, ValueError, RuntimeError, KeyError) as exc:
        print("BLOCKED:", str(exc)[:700], file=sys.stderr)
        return 70


if __name__ == "__main__":
    sys.exit(main())
