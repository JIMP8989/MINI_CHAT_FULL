"""MCF-CLOSE-003: explicit, non-resumable physical runs; no implicit downloads."""
from __future__ import annotations

import argparse
import ctypes
import hashlib
import json
import os
import pathlib
import re
import shutil
import statistics
import subprocess
import sys
import threading
import time
import uuid
import zipfile

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
# The master launches Python with -I: explicitly admit the reviewed sibling modules.
sys.path[:0] = [str(HERE), str(ROOT/"tools"), str(ROOT/"tests/e2e")]
from evidence import (PHASES, REQUIRED, check, digest, read_json, receipt, write_new,
                      validate_receipt, validate_probe, validate_gpu_observation, validate_identity, plain_path, utc)
from check_model import inspect_layout
from install_candidate import install
from verify_candidate import verify_candidate

ORDER = ("preflight", "build_cuda", "calibrate", "benchmark", "recovery", "offline", "rollback", "quality")


class Blocked(RuntimeError):
    pass


def git(*args):
    return subprocess.check_output(["git", "-C", str(ROOT), *args], text=True, timeout=30).strip()


def verified(path, sha):
    p = plain_path(path)
    if not re.fullmatch(r"[0-9a-f]{64}", str(sha)) or not p.is_file() or digest(p) != sha:
        raise ValueError("explicit independent SHA-256 mismatch")
    return p


def inputs(req):
    paths = {}
    for name in ("candidate", "previous", "model", "model_b", "driver", "native_driver", "sbom"):
        paths[name] = verified(req[name], req[name+"_sha256"])
    if paths["candidate"] == paths["previous"] or req["candidate_sha256"] == req["previous_sha256"]:
        raise ValueError("two distinct candidate archives required")
    for name, lockname in (("model", "lab_model.lock.json"), ("model_b", "lab_model_b.lock.json")):
        lock = read_json(ROOT/"config"/lockname)
        path = paths[name]
        if path.name != lock["file"] or path.stat().st_size != lock["bytes"] or req[name+"_sha256"] != lock["sha256"]:
            raise ValueError("only the pinned authentic LAB fixtures are authorized")
        inspect_layout(path)
    if paths["model"].parent != paths["model_b"].parent:
        raise ValueError("LAB models must share a folder")
    if paths["driver"].name.lower() != "tauri-driver.exe" or paths["native_driver"].name.lower() != "msedgedriver.exe":
        raise ValueError("unexpected WebDriver executable")
    return paths


def request_digest(req):
    return hashlib.sha256(json.dumps(req, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()).hexdigest()


def lab_identity():
    if os.name != "nt":
        raise Blocked("physical certification requires native Windows")
    from physical import passive_command
    account = json.loads(passive_command(
        "$i=[Security.Principal.WindowsIdentity]::GetCurrent();"
        "[ordered]@{name=$i.Name;sid=$i.User.Value}|ConvertTo-Json -Compress"))
    if not re.fullmatch(r"MCF-LAB-[A-Za-z0-9_-]{1,24}", account["name"].split("\\")[-1], re.I):
        raise Blocked("dedicated disposable Windows account named MCF-LAB-... required")
    return hashlib.sha256(account["sid"].encode()).hexdigest()


def new_run(profile, request_path, out):
    if profile not in ("PhysicalCPU", "PhysicalFull"):
        raise ValueError("physical profile required")
    account = lab_identity()
    if git("branch", "--show-current") != "main" or git("status", "--porcelain"):
        raise Blocked("clean main checkout required")
    out = plain_path(out, missing_leaf=True)
    if out.is_relative_to(ROOT) or not out.parent.is_dir():
        raise ValueError("new evidence directory outside repo required")
    if (out.exists() or out.is_symlink()):
        raise FileExistsError(out)
    req = read_json(plain_path(request_path))
    paths = inputs(req)
    head = git("rev-parse", "HEAD")
    identity = {"run_id": uuid.uuid4().hex, "git_head": head, "branch": "main",
                "profile": profile, "request_sha256": request_digest(req), "lab_account_sha256": account,
                "candidate_sha256": req["candidate_sha256"], "model_sha256": req["model_sha256"],
                "runtime_revision": read_json(ROOT/"config/runtime.lock.json")["target_commit"]}
    validate_identity(identity)
    # An empty data profile is essential: WebView2 profile alone does not isolate SQLite.
    data_root = pathlib.Path(os.environ["LOCALAPPDATA"])/"io.nexusagent.minichat"
    if data_root.exists() or data_root.is_symlink():
        raise Blocked("LAB application-data folder already exists; use a new disposable account, never delete history")
    out.mkdir()
    write_new(out/"run.json", {"identity": identity, "request": req, "created": utc()})
    return identity, paths


def load_run(out):
    out = plain_path(out)
    data = read_json(plain_path(out/"run.json"))
    ident, req = data["identity"], data["request"]
    validate_identity(ident)
    if lab_identity() != ident.get("lab_account_sha256"):
        raise Blocked("LAB account changed")
    if git("rev-parse", "HEAD") != ident["git_head"] or git("branch", "--show-current") != "main" or git("status", "--porcelain"):
        raise Blocked("source changed during run")
    if request_digest(req) != ident["request_sha256"] or req["candidate_sha256"] != ident["candidate_sha256"] or req["model_sha256"] != ident["model_sha256"]:
        raise ValueError("run request differs from identity")
    return ident, req, inputs(req)


def record(out, name, value):
    path = out/(name+".json")
    write_new(path, value)
    return {path.name: digest(path)}


def prior(out, identity, phase):
    value = read_json(plain_path(out/(phase+".json")))
    validate_receipt(value, identity, phase, out)
    return value


def verify_installed(root, archive, expected_sha):
    root = plain_path(root)
    verify_candidate(archive, expected_sha)
    with zipfile.ZipFile(archive) as z:
        for member in z.infolist():
            path = plain_path(root / member.filename)
            if not path.is_file() or not path.is_relative_to(root):
                raise ValueError("staged candidate member missing or redirected")
            with z.open(member) as stream:
                expected = hashlib.file_digest(stream, "sha256").hexdigest()
            if digest(path) != expected:
                raise ValueError("staged candidate member changed: "+member.filename)
    # Reject unexpected runtime or executable payloads, including DLL search additions.
    names = set()
    for path in root.rglob("*"):
        plain_path(path)
        if path.is_file():
            names.add(path.relative_to(root).as_posix())
    with zipfile.ZipFile(archive) as z:
        if names != set(z.namelist()):
            raise ValueError("staged candidate inventory changed")


def webview_versions():
    from physical import passive_command
    webview = passive_command(
        "$roots=@((Join-Path ${env:ProgramFiles(x86)} 'Microsoft/EdgeWebView/Application'),"
        "(Join-Path $env:LOCALAPPDATA 'Microsoft/EdgeWebView/Application'));"
        "$v=@(foreach($r in $roots){if(Test-Path -LiteralPath $r){"
        "Get-ChildItem -LiteralPath $r -Directory | Where-Object {"
        r"$_.Name -match '^[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+$' -and "
        "(Test-Path -LiteralPath (Join-Path $_.FullName 'msedgewebview2.exe'))} | "
        "ForEach-Object {$_.Name}}});"
        "if($v.Count -eq 0){throw 'WebView2 runtime missing'}; $v | Sort-Object -Unique")
    versions = webview.splitlines()
    if not versions:
        raise Blocked("WebView2 prerequisite absent")
    return versions


def preflight(out, identity, req, paths):
    from physical import powershell, memory, smi_path, gpu_sample
    if (pathlib.Path(os.environ["LOCALAPPDATA"])/"io.nexusagent.minichat").exists():
        raise Blocked("LAB application data must be absent at preflight")
    hardware = json.loads(powershell(str(ROOT/"scripts/inspect_hardware.ps1")))
    observed = memory()
    cpu = hardware["cpu"]
    avx2 = bool(ctypes.windll.kernel32.IsProcessorFeaturePresent(40))
    if (len(cpu) != 1 or "i7-7700HQ" not in cpu[0]["name"] or cpu[0]["cores"] != 4 or cpu[0]["logical"] != 8
            or "Windows 11" not in hardware["os"] or not avx2 or ctypes.sizeof(ctypes.c_void_p) != 8
            or observed["ram_total_mib"] < 14500):
        raise Blocked("target Windows 11 x64 CPU/AVX2/RAM not observed")
    if min(observed["ram_available_mib"], observed["commit_available_mib"]) < 4096:
        raise Blocked("free RAM/commit too low")
    if shutil.disk_usage(out).free < 15*1024**3:
        raise Blocked("evidence/staging volume needs 15 GiB free")
    toolchain = {}
    for name in ("git", "cargo", "rustc", "python"):
        path = sys.executable if name == "python" else shutil.which(name)
        if not path:
            raise Blocked("required executable unavailable: "+name)
        toolchain[name] = subprocess.check_output([path, "--version"], text=True, timeout=15).strip()
    if sys.version_info < (3, 11):
        raise Blocked("Python 3.11+ required")
    if identity["profile"] == "PhysicalFull":
        for name in ("nvcc", "cmake"):
            path = shutil.which(name)
            if not path:
                raise Blocked("required CUDA build executable unavailable: "+name)
            toolchain[name] = subprocess.check_output([path, "--version"], text=True, timeout=15).strip()
        if not re.search(r"release 12\.[0-9]+", toolchain["nvcc"]):
            raise Blocked("CUDA Toolkit 12.x required")
        native = subprocess.check_output([shutil.which("nvcc"), "--list-gpu-code"], text=True, timeout=15)
        if not re.search(r"(?m)^\s*sm_61\s*$", native):
            raise Blocked("NVCC does not advertise native SM61")
        toolchain["native_sm61"] = True
    hardware["toolchain"] = toolchain
    hardware["webview2_installed_versions"] = webview_versions()
    model = paths["model"]
    if identity["profile"] == "PhysicalFull":
        hardware["target_gpu"] = gpu_sample(smi_path())
        if hardware["target_gpu"]["free_mib"] < 1536:
            raise Blocked("dedicated VRAM insufficient")
    current = verify_candidate(paths["candidate"], req["candidate_sha256"])
    previous = verify_candidate(paths["previous"], req["previous_sha256"])
    if current["revision"] != identity["git_head"] or previous["revision"] == current["revision"]:
        raise Blocked("candidate must be exact main; previous must have distinct source revision")
    with zipfile.ZipFile(paths["candidate"]) as archive:
        gpu = json.loads(archive.read("VERSION.json"))["gpu"]
    if identity["profile"] == "PhysicalFull" and not gpu:
        raise Blocked("candidate lacks GPU runtime")
    install(paths["candidate"], out/"candidate-b", req["candidate_sha256"])
    install(paths["previous"], out/"candidate-a", req["previous_sha256"])
    return record(out, "preflight-observed", {"hardware": hardware, "memory": observed, "avx2": avx2,
                                               "current": current, "previous": previous,
                                               "model_layout": inspect_layout(model)})


def build_cuda(out, identity, req, paths):
    from physical import powershell, verified_runtime
    directory = out/"candidate-b/runtime/gpu"
    inventory = verified_runtime(directory)
    static = json.loads(powershell(str(ROOT/"scripts/inspect_pascal.ps1"), "-Directory", str(directory)))
    if static.get("status") != "SM61_OBJECT_PRESENT" or static.get("server_sha256") != inventory["server_sha256"]:
        raise RuntimeError("native SM61 inspection mismatch")
    if static.get("backend_sha256") != digest(directory/"ggml-cuda.dll"):
        raise RuntimeError("static backend identity mismatch")
    # The canonical build is separate from reviewed staging. Require the exact
    # compiled binary identities, clean pinned upstream and retained CMake cache.
    upstream = ROOT/"core/upstream"
    revision = subprocess.check_output(["git", "-C", str(upstream), "rev-parse", "HEAD"], text=True, timeout=10).strip()
    dirty = subprocess.check_output(["git", "-C", str(upstream), "status", "--porcelain"], text=True, timeout=15).strip()
    if revision != identity["runtime_revision"] or dirty:
        raise Blocked("pinned clean upstream checkout required")
    build = ROOT/"core"/("build-gpu-"+revision[:12])
    cache = build/"CMakeCache.txt"
    if not cache.is_file() or not re.search(r"(?m)^CMAKE_CUDA_ARCHITECTURES:[^=\n]+=61-real\s*$", cache.read_text(encoding="utf-8")):
        raise Blocked("canonical CUDA build cache not found")
    for filename in ("llama-server.exe", "ggml-cuda.dll"):
        candidates = [p for p in (build/"bin/Release"/filename, build/"bin"/filename) if p.is_file()]
        if len(candidates) != 1 or digest(candidates[0]) != digest(directory/filename):
            raise Blocked("staged runtime does not match exact local build: "+filename)
    return record(out, "build-observed", {"static": static, "inventory": inventory,
                                           "upstream_revision": revision, "cmake_cache_sha256": digest(cache)})


def calibration_profiles(blocks):
    """Bounded sweep: output-only, partial and full (including output layer)."""
    n = len(blocks)
    if not 1 <= n <= 128 or set(blocks) != {str(i) for i in range(n)}:
        raise Blocked("unsupported or incomplete block geometry")
    full = min(n + 1, 128)
    partial = min(max(2, n // 2 + 1), full)
    return [(v, "f16") for v in sorted({1, partial, full})] + [(partial, "q8_0")]


def calibrate(out, identity, req, paths):
    from physical import run_profile, smi_path
    layout = inspect_layout(paths["model"])
    blocks = layout["stored_block_tensor_bytes"]
    n = len(blocks)
    profiles = calibration_profiles(blocks)
    rows, failures = [], []
    smi = smi_path()
    for i, (layers, kv) in enumerate(profiles):
        try:
            row = run_profile(out/"candidate-b/runtime/gpu", paths["model"], layers, kv, 1,
                              out/f"calibrate-{i}.log", smi)
            if row["offload_total_layers"] != n + 1:
                raise RuntimeError("offload denominator disagrees with GGUF block inventory")
            rows.append(row)
        except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as exc:
            failures.append({"layers": layers, "kv": kv, "reason": str(exc)[:350]})
    if not rows:
        record(out, "calibrate-observed", {"stable": [], "failed": failures})
        raise RuntimeError("no GPU profile demonstrated near-limit inference and observed offload")
    # No claim of optimality: select measured highest E2E token rate for repeat testing.
    selected = max(rows, key=lambda r: r["records"][0]["end_to_end_tokens_per_second"])
    artifacts = record(out, "calibrate-observed", {"stable": rows, "failed": failures,
                "selected": {"layers": selected["layers_requested"], "kv": selected["kv"]}})
    artifacts.update({p.name: digest(p) for p in out.glob("calibrate-*.log")})
    return artifacts


def benchmark(out, identity, req, paths):
    from physical import run_profile, smi_path
    runs = {}
    smi = smi_path() if identity["profile"] == "PhysicalFull" else None
    runs["cpu"] = run_profile(out/"candidate-b/runtime/cpu", paths["model"], 0, "f16", 3,
                              out/"benchmark-cpu.log", smi)
    if identity["profile"] == "PhysicalFull":
        selected = read_json(out/"calibrate-observed.json")["selected"]
        runs["gpu"] = run_profile(out/"candidate-b/runtime/gpu", paths["model"], selected["layers"],
                                  selected["kv"], 3, out/"benchmark-gpu.log", smi)
        if runs["gpu"]["offload_total_layers"] != len(inspect_layout(paths["model"])["stored_block_tensor_bytes"]) + 1:
            raise RuntimeError("benchmark offload denominator disagrees with GGUF block inventory")
    for run in runs.values():
        if len(run["records"]) != 3:
            raise RuntimeError("all three repetitions required")
        for row in run["records"]:
            validate_probe(row)
        rates = [r["end_to_end_tokens_per_second"] for r in run["records"]]
        run["e2e_rate_median"] = statistics.median(rates)
        run["e2e_rate_stdev"] = statistics.stdev(rates)
    if "gpu" in runs:
        signatures = {(r["prompt_tokens"], r["output_limit"]) for run in runs.values() for r in run["records"]}
        if len(signatures) != 1:
            raise RuntimeError("non-comparable token budgets")
        runs["gpu"]["measured_speedup"] = runs["gpu"]["e2e_rate_median"]/runs["cpu"]["e2e_rate_median"]
    artifacts = record(out, "benchmark-observed", runs)
    artifacts.update({p.name: digest(p) for p in out.glob("benchmark-*.log")})
    return artifacts


def recovery(out, identity, req, paths):
    from desktop_smoke import run
    from desktop import lifecycle
    exe = out/"candidate-b/mini-chat-full.exe"
    model, other = paths["model"], paths["model_b"]
    driver, native = paths["driver"], paths["native_driver"]
    # Reuse full existing E2E as the first invocation on the empty account.
    full = run(exe, driver, native, model=model, model_b=other, evidence=out/"desktop-e2e.json")
    if full.get("status") != "PASS":
        raise RuntimeError("native E2E failed")
    required = {"effective_8192", "nonempty_final_response", "cancel_discards_partial_assistant",
                "switch_catalog_distinct_ready", "native_backup_original_preserved",
                "native_backup_copy_contents_preserved"}
    if not required <= set(full["checks"]):
        raise RuntimeError("missing required lifecycle checks")
    write_new(out/"desktop-e2e.json", full)
    restarted = run(exe, driver, native, restart_from=out/"desktop-e2e.json")
    if "restart_four_chat_digests_preserved" not in restarted.get("checks", []):
        raise RuntimeError("native restart did not preserve four fixture histories")
    engine_crash = lifecycle(exe, driver, native, model, req["model_sha256"], crash=False, engine_crash=True)
    clean = lifecycle(exe, driver, native, model, req["model_sha256"], crash=False)
    crash = lifecycle(exe, driver, native, model, req["model_sha256"], crash=True)
    after = run(exe, driver, native, restart_from=out/"desktop-e2e.json")
    if "restart_four_chat_digests_preserved" not in after.get("checks", []):
        raise RuntimeError("post-crash restart not confirmed")
    artifacts = record(out, "recovery-observed", {"restart": restarted, "clean": clean, "crash": crash,
                       "engine_crash": engine_crash, "post_crash": after})
    artifacts.update({p.name: digest(p) for p in out.glob("desktop-e2e*") if p.is_file()})
    return artifacts


def offline(out, identity, req, paths):
    from physical import network_snapshot
    from desktop import generation, session
    first = network_snapshot()
    # Extract the independently verified same ZIP anew while disconnected.
    install(paths["candidate"], out/"offline-b", req["candidate_sha256"])
    observed, errors = [first], []
    stop = threading.Event()
    def monitor():
        while not stop.wait(2):
            try:
                observed.append(network_snapshot())
            except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as exc:
                errors.append(str(exc)[:200])
    thread = threading.Thread(target=monitor, daemon=True)
    thread.start()
    try:
        with session(out/"offline-b/mini-chat-full.exe", paths["driver"], paths["native_driver"]) as call:
            result = generation(call, paths["model"], req["model_sha256"])
        gpu_result = None
        if identity["profile"] == "PhysicalFull":
            prior(out, identity, "benchmark")
            selected = read_json(out/"calibrate-observed.json")["selected"]
            with session(out/"offline-b/mini-chat-full.exe", paths["driver"], paths["native_driver"]) as call:
                gpu_result = generation(call, paths["model"], req["model_sha256"],
                                        "gpu", selected["layers"], selected["kv"])
    finally:
        stop.set()
        thread.join(25)
    observed.append(network_snapshot())
    if errors or len(observed) < 3:
        raise RuntimeError("offline isolation not confirmed throughout sampled test")
    return record(out, "offline-observed", {"network_samples": observed, "generation": result, "gpu_generation": gpu_result,
                   "candidate_sha256": req["candidate_sha256"],
                   "scope": "portable candidate on existing WebView2; no claim of zero attempted traffic or clean OS provisioning"})


def rollback(out, identity, req, paths):
    from desktop import generation, session, snapshot_db, preserves, reject_missing_runtime
    db = pathlib.Path(os.environ["LOCALAPPDATA"])/"io.nexusagent.minichat/history.sqlite3"
    before = snapshot_db(db)
    if before["schema"] != 1 or {req["model_sha256"], req["model_b_sha256"]} != {v["model_sha256"] for v in before["catalog"].values()}:
        raise RuntimeError("expected schema and two synthetic model identities not preserved before rollback")
    # Negative test only on our own new throwaway archive. No executable corruption or data mutation.
    altered = out/"rejected-candidate.zip"
    shutil.copyfile(paths["candidate"], altered)
    with altered.open("ab") as stream:
        stream.write(b"MCF LAB negative integrity fixture")
    rejected = False
    try:
        verify_candidate(altered, req["candidate_sha256"])
    except ValueError as exc:
        if str(exc) != "archive digest mismatch":
            raise
        rejected = True
    if not rejected:
        raise RuntimeError("modified candidate unexpectedly accepted")
    # Also prove the actual application refuses an invalid installed runtime.
    # Only a freshly extracted unique LAB copy is changed, never candidate A/B.
    broken = out/"rollback-broken-b"
    install(paths["candidate"], broken, req["candidate_sha256"])
    invalid_engine = broken/"runtime/cpu/llama-server.exe"
    if invalid_engine.is_symlink() or not invalid_engine.is_file():
        raise RuntimeError("negative runtime fixture unavailable")
    invalid_engine.rename(invalid_engine.with_name("llama-server.exe.lab-missing"))
    with session(broken/"mini-chat-full.exe", paths["driver"], paths["native_driver"]) as call:
        native_rejection = reject_missing_runtime(call, paths["model"])
    with session(out/"candidate-a/mini-chat-full.exe", paths["driver"], paths["native_driver"]) as call:
        result = generation(call, paths["model"], req["model_sha256"])
    after = snapshot_db(db)
    if not preserves(before, after):
        raise RuntimeError("pre-existing synthetic history changed during rollback")
    return record(out, "rollback-observed", {"previous_sha256": req["previous_sha256"],
                    "candidate_sha256": req["candidate_sha256"], "tampered_rejected": rejected,
                    "native_runtime_rejection": native_rejection,
                    "previous_generation": result, "before": before, "after": after,
                    "scope": "explicit side-by-side rollback, no production activation pointer"})


def quality(out, identity, req, paths):
    # Source-built executable and local dependency policy must match this candidate.
    # Offline cache only: no automatic installation or advisory fetch.
    versions = {"deny": "0.22.3", "cyclonedx": "0.5.10"}
    cwd = ROOT/"src-tauri"
    for name, version in versions.items():
        output = subprocess.check_output(["cargo", name, "--version"], cwd=cwd, text=True, timeout=15)
        if version not in output:
            raise Blocked("pinned quality tool missing: "+name)
    cargo_env = {**os.environ, "CARGO_NET_OFFLINE": "true", "CARGO_BUILD_JOBS": "2"}
    with (out/"locked-build.log").open("xb") as log:
        subprocess.run(["cargo", "build", "--release", "--locked", "--offline", "-j", "2"],
                       cwd=cwd, env=cargo_env, stdout=log, stderr=subprocess.STDOUT, check=True, timeout=7200)
    if digest(cwd/"target/release/mini-chat-full.exe") != digest(out/"candidate-b/mini-chat-full.exe"):
        raise Blocked("exact local locked build does not match candidate executable")
    with (out/"cargo-deny.log").open("xb") as log:
        subprocess.run(["cargo", "deny", "--locked", "--offline", "check"], cwd=cwd, env=cargo_env,
                       stdout=log, stderr=subprocess.STDOUT, check=True, timeout=240)
    sbom = read_json(paths["sbom"], limit=32*1024*1024)
    if sbom.get("bomFormat") != "CycloneDX" or not isinstance(sbom.get("components"), list) or not sbom["components"]:
        raise Blocked("nonempty CycloneDX Rust SBOM required")
    # Compare to exact lock packages; do not claim full native component SBOM.
    import tomllib
    lock = tomllib.loads((cwd/"Cargo.lock").read_text(encoding="utf-8"))
    expected = {(p["name"], p["version"]) for p in lock["package"]}
    actual = {(p.get("name"), p.get("version")) for p in sbom["components"] if isinstance(p,dict)}
    if not actual or not actual <= expected:
        raise Blocked("SBOM components differ from lock")
    prefix = "mcf-cert-"+identity["run_id"]
    generated = cwd/(prefix+".cdx.json")
    if generated.exists():
        raise FileExistsError(generated)
    try:
        subprocess.run(["cargo", "cyclonedx", "--format", "json", "--override-filename", prefix],
                       cwd=cwd, env=cargo_env, check=True, timeout=300)
        fresh = read_json(generated, limit=32*1024*1024)
        fresh_components = {(p.get("name"), p.get("version")) for p in fresh["components"]}
        if fresh.get("bomFormat") != "CycloneDX" or fresh_components != actual:
            raise Blocked("provided SBOM does not match a newly generated locked SBOM")
    finally:
        if generated.is_file() and not generated.is_symlink():
            generated.unlink()
    shutil.copyfile(paths["sbom"], out/"sbom.cdx.json")
    return {**record(out, "quality-observed", {"lock_sha256": digest(cwd/"Cargo.lock"),
                    "sbom_sha256": digest(out/"sbom.cdx.json"), "rust_components": len(actual),
                    "candidate_exe_sha256": digest(out/"candidate-b/mini-chat-full.exe"),
                    "scope": "Rust lock audit; native DLL inventory in candidate manifest, not complete publisher attestation"}),
            **{n: digest(out/n) for n in ("locked-build.log", "cargo-deny.log", "sbom.cdx.json")}}


FUNCTIONS = dict(zip(ORDER, (preflight, build_cuda, calibrate, benchmark, recovery, offline, rollback, quality)))


def execute_phase(out, phase, identity, req, paths):
    if (out/(phase+".json")).exists():
        raise FileExistsError("phase already recorded; start a new run")
    checks, artifacts = [], {}
    skip = identity["profile"] == "PhysicalCPU" and phase in {"build_cuda", "calibrate"}
    try:
        if skip:
            checks = [check(k, "NOT_APPLICABLE", "CPU scope; cannot close G3") for k in sorted(REQUIRED[phase])]
        else:
            if phase != "preflight":
                prior(out, identity, "preflight")
                verify_installed(out/"candidate-b", paths["candidate"], req["candidate_sha256"])
                verify_installed(out/"candidate-a", paths["previous"], req["previous_sha256"])
            if identity["profile"] == "PhysicalFull" and phase in {"calibrate","benchmark"}:
                prior(out, identity, "build_cuda")
                if phase == "benchmark":
                    prior(out, identity, "calibrate")
            if phase in {"offline", "rollback"}:
                prior(out, identity, "recovery")
            artifacts = FUNCTIONS[phase](out, identity, req, paths)
            checks = [check(k, "PASS") for k in sorted(REQUIRED[phase])]
            if phase == "benchmark" and identity["profile"] == "PhysicalCPU":
                checks = [check(c["id"], "NOT_APPLICABLE" if c["id"] != "cpu_repetitions" else "PASS") for c in checks]
    except (Blocked, FileNotFoundError) as exc:
        checks = [check(k, "BLOCKED", str(exc)[:400]) for k in sorted(REQUIRED[phase])]
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError, KeyError, AssertionError, TypeError) as exc:
        checks = [check(k, "FAIL", str(exc)[:400]) for k in sorted(REQUIRED[phase])]
    # Preserve diagnostic files even if a phase fails before producing a PASS receipt.
    for name in {
        "preflight": ("preflight-observed.json",), "build_cuda": ("build-observed.json",),
        "calibrate": ("calibrate-observed.json",), "benchmark": ("benchmark-observed.json",),
        "recovery": ("desktop-e2e.json", "recovery-observed.json"), "offline": ("offline-observed.json",),
        "rollback": ("rollback-observed.json",), "quality": ("locked-build.log", "cargo-deny.log", "quality-observed.json")
    }[phase]:
        if (out/name).is_file():
            artifacts[name] = digest(out/name)
    value = receipt(identity, phase, checks, artifacts)
    if skip:
        value["overall"] = "BLOCKED"
    write_new(out/(phase+".json"), value)
    print(phase, value["overall"], flush=True)
    return value["overall"]


def certify(out):
    out = plain_path(out)
    data = read_json(plain_path(out/"run.json"))
    identity = data["identity"]
    validate_identity(identity)
    reasons, phases = [], {}
    if identity["profile"] != "PhysicalFull":
        reasons.append("not full physical scope")
    for phase in PHASES:
        path = out/(phase+".json")
        try:
            value = read_json(plain_path(path))
            validate_receipt(value, identity, phase, out)
            phases[phase] = {"status": "PASS", "sha256": digest(path)}
        except (OSError, ValueError, KeyError, TypeError) as exc:
            phases[phase] = {"status": "BLOCKED", "reason": str(exc)[:300]}
            reasons.append(phase+": "+str(exc)[:300])
    # Evidence coherence: never accept only a list of self-reported PASS values.
    if not reasons:
        try:
            if request_digest(data["request"]) != identity["request_sha256"]:
                raise ValueError("request identity changed")
            paths = inputs(data["request"])
            verify_installed(out/"candidate-b", paths["candidate"], identity["candidate_sha256"])
            verify_semantics(out, identity)
        except (OSError, ValueError, KeyError, TypeError) as exc:
            reasons.append("semantic evidence: "+str(exc)[:300])
    result = {"schema_version": 1, "campaign_id": "MCF-CLOSE-003", "identity": identity,
              "timestamp": utc(), "phases": phases, "rejection_reasons": reasons,
              "technical_verdict": "NO_GO" if reasons else "READY_FOR_INDEPENDENT_REVIEW",
              "owner_acceptance": "PENDING", "release_authorized": False,
              "scope": "local evidence coherence, not independent attestation or accepted gates"}
    write_new(out/"certification.json", result)
    print(json.dumps(result, indent=2))
    return 70 if reasons else 80


def verify_semantics(out, identity):
    def require(value, msg):
        if not value:
            raise ValueError(msg)
    def load(name):
        return read_json(out/(name+".json"))
    hardware = load("preflight-observed")["hardware"]
    require(hardware["target_gpu"]["compute_cap"] == "6.1" and "GTX 1050" in hardware["target_gpu"]["name"], "GPU target")
    build = load("build-observed")
    require(build["static"]["status"] == "SM61_OBJECT_PRESENT" and build["upstream_revision"] == identity["runtime_revision"], "build identity")
    calibrate = load("calibrate-observed")
    require(calibrate["stable"], "no calibrated profiles")
    for r in calibrate["stable"]:
        require(r["model_sha256"] == identity["model_sha256"], "calibration identity")
        validate_gpu_observation(r)
        for row in r["records"]:
            validate_probe(row)
    bench = load("benchmark-observed")
    for profile in ("cpu", "gpu"):
        r = bench[profile]
        require(r["model_sha256"] == identity["model_sha256"] and len(r["records"]) == 3, "benchmark identity/repetitions")
        for row in r["records"]:
            validate_probe(row)
        require(r["resource_series"] and len(r["resource_series"]) >= 2, "resource observations")
    require(bench["gpu"]["layers_requested"] == calibrate["selected"]["layers"] and bench["gpu"]["kv"] == calibrate["selected"]["kv"], "benchmark profile changed")
    validate_gpu_observation(bench["gpu"])
    require(bench["gpu"]["inventory"]["server_sha256"] == build["static"]["server_sha256"], "GPU binary changed")
    recovery = load("recovery-observed")
    require(all(recovery[x]["owned_app_exited"] is True and recovery[x]["owned_engine_exited"] is True for x in ("clean", "crash")), "owned process exits")
    require(recovery["engine_crash"]["owned_engine_exited"] is True and recovery["engine_crash"]["native_reload_confirmed"] is True, "engine crash recovery")
    require("restart_four_chat_digests_preserved" in recovery["post_crash"]["checks"], "crash recovery history")
    offline = load("offline-observed")
    require(offline["candidate_sha256"] == identity["candidate_sha256"] and offline["generation"]["completed"] is True and offline["gpu_generation"]["completed"] is True and len(offline["network_samples"]) >= 3 and all(s == {"up_adapters": 0,"default_routes": 0} for s in offline["network_samples"]), "offline evidence")
    rollback = load("rollback-observed")
    require(rollback["candidate_sha256"] == identity["candidate_sha256"] and rollback["previous_sha256"] != identity["candidate_sha256"] and rollback["tampered_rejected"] is True and rollback["native_runtime_rejection"] == {"runtime_rejected": True, "engine_unloaded": True} and rollback["previous_generation"]["completed"] is True, "rollback identity/runtime rejection")
    from desktop import preserves
    require(preserves(rollback["before"], rollback["after"]) and rollback["before"]["schema"] == 1 and len(rollback["before"]["catalog"]) == 2 and all(rollback[x]["integrity"] and rollback[x]["foreign_keys"] for x in ("before","after")), "history/catalog integrity")
    quality = load("quality-observed")
    require(quality["sbom_sha256"] == digest(out/"sbom.cdx.json") and quality["rust_components"] > 0, "SBOM identity")
    require(quality["candidate_exe_sha256"] == digest(out/"candidate-b/mini-chat-full.exe"), "candidate executable identity")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", choices=("Plan", "CI", "PhysicalCPU", "PhysicalFull"), default="Plan")
    parser.add_argument("--request", type=pathlib.Path)
    parser.add_argument("--out", type=pathlib.Path)
    parser.add_argument("--phase", choices=(*ORDER, "certify"))
    parser.add_argument("--initialize", action="store_true")
    args = parser.parse_args(argv)
    if args.phase == "certify":
        if args.out is None:
            parser.error("--out required")
        return certify(args.out)
    if args.profile in ("Plan", "CI") and args.phase is None:
        print(json.dumps({"campaign_id":"MCF-CLOSE-003", "scope":args.profile, "physical_verdict":"NOT_RUN",
                          "phases":list(ORDER), "owner_acceptance":"PENDING"}, indent=2))
        return 0
    if args.out is None:
        parser.error("--out required")
    out = plain_path(args.out, missing_leaf=True)
    if args.initialize:
        if args.phase != "preflight" or args.request is None:
            parser.error("--initialize requires --phase preflight, --profile and --request")
        ident, paths = new_run(args.profile, args.request, out)
        req = read_json(out/"run.json")["request"]
        return 0 if execute_phase(out, "preflight", ident, req, paths) == "PASS" else 70
    if args.phase:
        ident, req, paths = load_run(out)
        return 0 if execute_phase(out, args.phase, ident, req, paths) == "PASS" else 70
    if args.request is None:
        parser.error("--request required")
    ident, paths = new_run(args.profile, args.request, out)
    req = read_json(out/"run.json")["request"]
    for phase in ORDER:
        ident, req, paths = load_run(out)
        state = execute_phase(out, phase, ident, req, paths)
        if phase == "preflight" and state != "PASS":
            break
    return certify(out)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (Blocked, OSError, ValueError, RuntimeError, KeyError, subprocess.SubprocessError) as exc:
        print("BLOCKED:", str(exc)[:700], file=sys.stderr)
        sys.exit(70)
