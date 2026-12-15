"""Operator entry for MCF-CLOSE-003. Readiness and reviewed R3, never gate receipts."""
from __future__ import annotations

import argparse
import ctypes
import hashlib
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import time
import uuid
import zipfile

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(ROOT / "tools")]
import assemble_local
import campaign
import install_candidate
import runtime_r3
from evidence import digest, read_json, utc, write_new
from physical import gpu_sample, memory, network_snapshot, passive_command, smi_path
from verify_candidate import verify_candidate

STATES = {"PASS", "FAIL", "BLOCKED", "NOT_RUN"}
TOOLS = ("git", "python", "pwsh", "cargo", "rustc", "cmake", "ninja", "nvcc",
         "cuobjdump", "cl", "node", "dotnet", "tauri-driver", "msedgedriver",
         "cargo-deny", "cargo-cyclonedx", "gh")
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


def local_eligible(rows, *, require_gpu=False):
    passed = lambda name: rows.get(name, {}).get("status") == "PASS"
    # CPU-only diagnostics retain independent eligibility; a GPU-directed run
    # must not spend time on CPU inference when GPU admission is incomplete.
    prerequisites = all(passed(k) for k in ("source", "upstream", "hardware", "memory", "fixture_a", "receipt"))
    gpu = passed("runtime_gpu") and passed("nvidia")
    return prerequisites and (gpu if require_gpu else (passed("runtime_cpu") or gpu))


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
    if getattr(args, "gpu_only", False):
        values.append("--gpu-only")
    if args.cache_reuse:
        values.append("--cache-reuse")
    return values


def index_diagnostic(out):
    entries = {path.name: digest(path) for path in sorted(out.iterdir())
               if path.is_file() and not path.is_symlink()}
    write_new(out / "SHA256.json", entries)


def export_gpu_evidence(out, r3_directory=None):
    """Package indexed diagnostic files only; never collect models or binaries.

    Keep source folders untouched. Verify original index and bytes inside the
    resulting ZIP. A missing/incomplete R3 report remains a blocked export,
    never a successful observation or a fabricated receipt.
    """
    out = runtime_r3.local_plain(pathlib.Path(out).absolute())
    members = {}
    limit = 128 * 1024**2
    total = 0

    def add(root, relative, prefix, expected):
        nonlocal total
        if (not isinstance(relative, str) or not relative or "\\" in relative
                or ":" in relative or any(part in ("", ".", "..") for part in relative.split("/"))
                or not re.fullmatch(r"[0-9a-f]{64}", str(expected))):
            raise ValueError("invalid evidence index entry")
        file = runtime_r3.local_plain(root.joinpath(*relative.split("/")))
        if not file.is_file() or file.suffix.casefold() not in {".json", ".jsonl", ".log", ".txt", ".csv"}:
            raise ValueError("unexpected diagnostic file type")
        total += file.stat().st_size
        if total > limit or len(members) >= 1500:
            raise ValueError("diagnostic export limit exceeded")
        if digest(file) != expected:
            raise ValueError("diagnostic hash mismatch: " + relative)
        name = prefix + "/" + relative
        if name.casefold() in members:
            raise ValueError("ambiguous diagnostic archive member")
        members[name.casefold()] = (name, file, expected)

    diag_index = runtime_r3.local_plain(out / "SHA256.json")
    rows = read_json(diag_index)
    if not isinstance(rows, dict) or "READINESS.json" not in rows:
        raise ValueError("readiness index missing")
    for name, sha in sorted(rows.items()):
        add(out, name, "diagnostic", sha)
    add(out, "SHA256.json", "diagnostic", digest(diag_index))
    if r3_directory is not None:
        root = runtime_r3.local_plain(pathlib.Path(r3_directory).absolute())
        evidence_root = runtime_r3.local_plain(ROOT / "EVIDENCIAS")
        if root.parent != evidence_root or not root.name.startswith("MCF_MEGACAMPANA_R3_"):
            raise ValueError("R3 evidence must be a direct canonical run directory")
        report_path = runtime_r3.local_plain(root / "RESULTADOS.json")
        report_sha = digest(report_path)
        report = read_json(report_path)
        index = report.get("artifact_sha256")
        if (report.get("scope") != "LOCAL_RUNTIME_R3_NOT_CERTIFICATION"
                or not isinstance(index, dict) or not index):
            raise ValueError("R3 report/index incomplete")
        for name, sha in sorted(index.items()):
            add(root, name, "r3", sha)
        add(root, "RESULTADOS.json", "r3", report_sha)

    target = out.parent / ("MCF_GPU_ENVIAR_" + out.name.removeprefix("MCF_DIAGNOSTICO_") + ".zip")
    # A failed verification leaves a .partial, never a final-looking ZIP.
    # Exclusive creation and same-directory publication preserve prior exports.
    staging = target.with_suffix(".partial")
    if target.exists() or target.is_symlink():
        raise FileExistsError(target)
    with zipfile.ZipFile(staging, "x", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
        for name, path, expected in members.values():
            if digest(runtime_r3.local_plain(path)) != expected:
                raise ValueError("diagnostic file changed before export")
            archive.write(path, name)
    with zipfile.ZipFile(staging) as archive:
        if archive.testzip() is not None or set(archive.namelist()) != {row[0] for row in members.values()}:
            raise ValueError("diagnostic ZIP integrity mismatch")
        for name, path, expected in members.values():
            with archive.open(name) as stream:
                if hashlib.file_digest(stream, "sha256").hexdigest() != expected:
                    raise ValueError("diagnostic ZIP member changed: " + name)
            if digest(runtime_r3.local_plain(path)) != expected:
                raise ValueError("diagnostic source changed during export: " + name)
    if os.name == "nt":
        # Windows rename refuses an existing destination.
        staging.rename(target)
    else:
        # POSIX rename may overwrite; link publishes exclusively.
        os.link(staging, target)
        staging.unlink()
    return target


def finalize_gpu_evidence(out, r3_directory=None):
    """Export failures remain visible, without masking the actual run exit."""
    try:
        target = export_gpu_evidence(out, r3_directory)
    except (OSError, ValueError, RuntimeError, TypeError, KeyError, zipfile.BadZipFile) as exc:
        print("EVIDENCE EXPORT BLOCKED:", str(exc)[:500], flush=True)
        print("ORIGINAL EVIDENCE:", out, r3_directory or "", flush=True)
        return False
    print("ENVIAR:", target, "SHA256:", digest(target), flush=True)
    return True


def native_windows():
    return os.name == "nt"


# Exact historical candidates validated against their successful Windows jobs.
# Actions transport digest and inner candidate digest are intentionally distinct.
REVIEWED_DESKTOP = {
    "head": "e1bce9b865488a8592f4a8b4e3a211ee6c1b1e6e1fd65d53593ed0feccd30285",
    "run_id": 49608052869, "artifact_id": 16912887254,
    "outer_sha256": "642aae67b8a4eac561f753518ff943be9cd53365f266648f5029304dcffc8315",
    "outer_bytes": 31338870,
    "inner_sha256": "3a46ea8372d75e8dec28dfb4f4dd5aa41c549c8ce66e97ccdba0a13466431a37",
    "inner_bytes": 31423157,
}
REVIEWED_UX002 = {
    "head": "3b1e9f1eb85c842c4356ae523addcb004aa9775c503012263a6c180743d3f6b4",
    "run_id": 49598249402, "artifact_id": 16908776533,
    "outer_sha256": "740ced7c2ec73195eafe8a5256e7e210fdb2c829f9327482ab72b50a3aa6f752",
    "outer_bytes": 31338957,
    "inner_sha256": "d50d9d83c8a3ad5c9be18b9505afa91d743c736dadc5a2a80f880e075f2903cc",
    "inner_bytes": 31423155,
}
GH_REPO = "repos/JIMP8989/MINI_CHAT_FULL"
CPU_ZIP = "MINI_CHAT_FULL_CPU_CANDIDATE.zip"
MAX_ARTIFACT = 128 * 1024**2


def run_logged(command, out, name, timeout):
    """Only the reviewed fixed commands; capture their actual exit and both streams."""
    start = time.monotonic()
    log = out / (name + ".log")
    with log.open("xb") as stream, assemble_local.progress(name):
        try:
            result = subprocess.run(command, cwd=ROOT, stdout=stream, stderr=subprocess.STDOUT,
                                    timeout=timeout, check=False)
        except subprocess.TimeoutExpired as exc:
            raise RuntimeError(f"{name} timed out; see {log.name}") from exc
    if result.returncode:
        raise RuntimeError(f"{name} exit={result.returncode}; see {log.name}")
    return {"exit_code": result.returncode, "duration_seconds": round(time.monotonic()-start, 3),
            "log": log.name, "sha256": digest(log)}


def regressions(rows, out):
    attempt(rows, "python_regression", lambda: run_logged(
        [sys.executable, "-I", "-B", "-m", "unittest", "discover", "-s", "tests", "-v"],
        out, "python-regression", 300))
    attempt(rows, "sdlc_regression", lambda: run_logged(
        [sys.executable, "-I", "-B", "tools/check_sdlc.py"], out, "sdlc-regression", 60))
    def javascript():
        node = shutil.which("node")
        if not node:
            raise campaign.Blocked("Node.js not available; no installation attempted")
        names = ("app", "stream", "renderer", "conversation")
        syntax = [run_logged([node, "--check", f"frontend/{name}.js"], out,
                             f"js-syntax-{name}", 30) for name in names]
        suite = run_logged([node, "--test", "tests/test_stream.cjs", "tests/test_renderer.cjs",
                            "tests/test_conversation.cjs", "tests/test_ux_simulation.cjs"],
                           out, "js-regression", 180)
        return {"syntax": syntax, "suite": suite}
    attempt(rows, "javascript_regression", javascript)


def model_inventory(folder):
    """Bounded metadata only; no weights read except the two pinned fixtures."""
    folder = runtime_r3.local_plain(pathlib.Path(folder).absolute())
    if not folder.is_dir():
        raise ValueError("model catalog must be a directory")
    found = []
    visited = 0
    def walk_error(exc):
        raise exc
    for root, dirs, files in os.walk(folder, followlinks=False, onerror=walk_error):
        visited += len(dirs) + len(files)
        if visited > 10000:
            raise campaign.Blocked("model catalog traversal limit reached")
        root = pathlib.Path(root)
        dirs[:] = [name for name in dirs if not (
            (root/name).is_symlink() or getattr((root/name).lstat(), "st_file_attributes", 0) & 0x400)]
        for name in files:
            if pathlib.Path(name).suffix.lower() == ".gguf":
                path = runtime_r3.local_plain(root/name)
                if path.is_file():
                    found.append({"path": str(path.relative_to(folder)), "bytes": path.stat().st_size})
    return {"count": len(found), "files": sorted(found, key=lambda n: n["path"].casefold()),
            "scope": "metadata only; not compatibility or fixture identity"}


def acquire_fixture(models, which, out):
    """Only missing pinned fixtures; never replace a file or download a new model choice."""
    folder = runtime_r3.local_plain(pathlib.Path(models).absolute())
    if not folder.is_dir():
        raise ValueError("fixture library must be an existing directory")
    spec = read_json(ROOT/"config"/("lab_model.lock.json" if which == "a" else "lab_model_b.lock.json"))
    if (spec.get("repository") != "Qwen/Qwen2.5-0.5B-Instruct-GGUF"
            or spec.get("license") != "Apache-2.0"
            or not re.fullmatch(r"[0-9a-f]{40}", spec["revision"])
            or not re.fullmatch(r"[a-z0-9._-]+\.gguf", spec["file"])
            or not re.fullmatch(r"[0-9a-f]{64}", spec["sha256"])
            or type(spec["bytes"]) is not int or not 0 < spec["bytes"] <= 550000000):
        raise ValueError("unreviewed LAB fixture lock")
    target = folder/spec["file"]
    if target.exists() or target.is_symlink():
        # Existing bad input is a blocker, not a replacement authorization.
        return runtime_r3.fixture(folder, which)[1]
    curl = shutil.which("curl.exe")
    if not curl:
        raise campaign.Blocked("native curl.exe unavailable; no installation attempted")
    if shutil.disk_usage(folder).free < spec["bytes"] + 1024**3:
        raise campaign.Blocked("insufficient free space for missing fixture")
    part = folder/(spec["file"] + "." + uuid.uuid4().hex + ".part")
    with part.open("xb"):
        pass
    url = f"https://huggingface.co/{spec['repository']}/resolve/{spec['revision']}/{spec['file']}"
    run_logged([curl, "--fail", "--silent", "--show-error", "--location",
                "--proto", "=https", "--proto-redir", "=https", "--retry", "1",
                "--max-time", "600", "--max-filesize", str(spec["bytes"]), "--output", str(part), url],
               out, "fixture-download-"+which, 630)
    if part.stat().st_size != spec["bytes"] or digest(part) != spec["sha256"]:
        raise ValueError("downloaded fixture identity mismatch; partial file preserved")
    # The locked byte identity is checked before publication. The full GGUF
    # parser below verifies the final .gguf path, not a misleading .part name.
    if target.exists() or target.is_symlink():
        raise FileExistsError("fixture destination appeared; preserve both")
    if os.name != "nt":
        raise OSError("fixture publication requires native Windows")
    part.rename(target)  # Windows rejects existing destination, never overwrite.
    return runtime_r3.fixture(folder, which)[1]


def gh_command():
    exe = shutil.which("gh")
    if not exe:
        raise campaign.Blocked("GitHub CLI absent; no installation attempted. Supply verified candidate ZIP.")
    return [exe, "api", "--hostname", "github.com", "--method", "GET"]


def gh_json(endpoint):
    # No token retrieval, interactive login, credential dump or GitHub write.
    env = {**os.environ, "GH_PROMPT_DISABLED": "1", "GH_NO_UPDATE_NOTIFIER": "1"}
    result = subprocess.run([*gh_command(), endpoint], cwd=ROOT, env=env,
                            capture_output=True, timeout=45, check=False)
    if result.returncode:
        raise campaign.Blocked("GitHub metadata unavailable with existing CLI session")
    if len(result.stdout) > 4*1024**2:
        raise ValueError("GitHub metadata limit exceeded")
    return json.loads(result.stdout)


def exact_run(workflow, head):
    endpoint = f"{GH_REPO}/actions/workflows/{workflow}/runs?head_sha={head}&branch=main&event=push&per_page=30"
    rows = gh_json(endpoint)["workflow_runs"]
    exact = [r for r in rows if r.get("head_sha") == head and r.get("head_branch") == "main"
             and r.get("event") == "push" and r.get("status") == "completed"
             and r.get("conclusion") == "success" and type(r.get("id")) is int and r["id"] > 0]
    if not exact:
        raise campaign.Blocked(f"no successful exact main {workflow} run")
    return max(r["id"] for r in exact)


def artifact_ref(run_id, artifact_name, head):
    records = gh_json(f"{GH_REPO}/actions/runs/{run_id}/artifacts?per_page=100")["artifacts"]
    matches = [r for r in records if r.get("name") == artifact_name and r.get("expired") is False]
    if len(matches) != 1:
        raise campaign.Blocked("exact unique nonexpired artifact unavailable: " + artifact_name)
    row = matches[0]
    sha = row.get("digest") or ""
    size = row.get("size_in_bytes")
    if (not re.fullmatch(r"sha256:[0-9a-f]{64}", sha) or type(size) is not int
            or not 0 < size <= MAX_ARTIFACT or type(row.get("id")) is not int or row["id"] <= 0):
        raise ValueError("invalid artifact identity or size")
    return {"head": head, "run_id": run_id, "artifact_id": row["id"],
            "outer_bytes": size, "outer_sha256": sha[7:]}


def download_artifact(ref, out, label):
    # Authenticated GitHub API metadata identifies archive bytes independently
    # from the local manifest; never treat a computed download hash as expected.
    env = {**os.environ, "GH_PROMPT_DISABLED": "1", "GH_NO_UPDATE_NOTIFIER": "1"}
    target = out / (label + "-actions.zip")
    if shutil.disk_usage(out).free < 4 * 1024**3:
        raise campaign.Blocked("4 GiB free disk required for artifact preparation")
    with target.open("xb") as dest, assemble_local.progress(label + "-artifact-download"):
        result = subprocess.run([*gh_command(), f"{GH_REPO}/actions/artifacts/{ref['artifact_id']}/zip"],
                                cwd=ROOT, env=env, stdout=dest, stderr=subprocess.PIPE,
                                timeout=240, check=False)
    if result.returncode:
        raise campaign.Blocked("artifact download failed; original bytes preserved")
    if target.stat().st_size != ref["outer_bytes"] or digest(target) != ref["outer_sha256"]:
        raise ValueError("Actions outer transport identity mismatch")
    return target


def extract_cpu_artifact(archive, ref, out, name):
    archive = runtime_r3.local_plain(pathlib.Path(archive).absolute())
    if (not archive.is_file() or not 0 < ref["outer_bytes"] <= MAX_ARTIFACT
            or archive.stat().st_size != ref["outer_bytes"] or digest(archive) != ref["outer_sha256"]):
        raise ValueError("Actions outer identity mismatch")
    with zipfile.ZipFile(archive) as z:
        members = z.infolist()
        if (len(members) > 1000 or len({m.filename.casefold() for m in members}) != len(members)):
            raise ValueError("ambiguous artifact members")
        # Only fixed members, never extractall or accept archive-supplied output paths.
        spec = z.getinfo("candidate-package.json")
        inner = z.getinfo(CPU_ZIP)
        for item in (spec, inner):
            if item.is_dir() or (item.external_attr >> 16) & 0o170000 not in (0, 0o100000):
                raise ValueError("unexpected artifact member type")
        if spec.file_size > 65536 or not 0 < inner.file_size <= MAX_ARTIFACT:
            raise ValueError("artifact member size limit")
        meta = json.loads(z.read(spec).decode("utf-8-sig"))
        sha = meta["sha256"]
        if (not re.fullmatch(r"[0-9a-f]{64}", sha) or meta["bytes"] != inner.file_size
                or ("inner_sha256" in ref and ref["inner_sha256"] != sha)
                or ("inner_bytes" in ref and ref["inner_bytes"] != inner.file_size)):
            raise ValueError("inner candidate identity differs from reviewed metadata")
        target = out / name
        with z.open(inner) as source, target.open("xb") as dest:
            shutil.copyfileobj(source, dest, 1024*1024)
    row = verify_candidate(target, sha)
    if row["revision"] != ref["head"]:
        raise ValueError("candidate revision does not match reviewed run")
    return {"path": str(target), **row, "provenance": dict(ref)}


def product_equivalent(revision, expected):
    if revision != expected:
        assemble_local.git("merge-base", "--is-ancestor", revision, expected)
        assemble_local.git("diff", "--quiet", revision, expected, "--",
                           "src-tauri", "frontend", "rust-toolchain.toml")
    return revision == expected


def historical_candidate(args, out):
    if args.desktop_zip:
        path = runtime_r3.local_plain(args.desktop_zip.absolute())
        row = verify_candidate(path, args.desktop_sha256)
        return {"path": str(path), **row, "provenance": {"scope": "operator supplied independent archive digest"}}
    # Only explicitly reviewed inner/outer filenames in known Downloads.
    downloads = pathlib.Path(os.environ.get("USERPROFILE", str(ROOT.parent))) / "Downloads"
    for ref in (REVIEWED_DESKTOP, REVIEWED_UX002):
        for basename in (CPU_ZIP, f"MINI_CHAT_FULL_CPU_CANDIDATE_{ref['head'][:7]}.zip",
                         "mini-chat-cpu-candidate.zip"):
            path = downloads / basename
            if not path.is_file():
                continue
            runtime_r3.local_plain(path)
            if path.stat().st_size == ref["inner_bytes"] and digest(path) == ref["inner_sha256"]:
                row = verify_candidate(path, ref["inner_sha256"])
                if row["revision"] != ref["head"]:
                    raise ValueError("pinned candidate revision mismatch")
                return {"path": str(path), **row, "provenance": dict(ref)}
            if path.stat().st_size == ref["outer_bytes"] and digest(path) == ref["outer_sha256"]:
                return extract_cpu_artifact(path, ref, out, "reviewed-cpu.zip")
    if args.acquire_artifacts:
        ref = REVIEWED_DESKTOP
        outer = download_artifact(ref, out, "reviewed")
        return extract_cpu_artifact(outer, ref, out, "reviewed-cpu.zip")
    raise campaign.Blocked("reviewed historical candidate absent; supply verified ZIP or authorize artifact download")


def current_candidate(args, out):
    run_id = exact_run("ci.yml", args.expected_head)
    ref = artifact_ref(run_id, "mini-chat-cpu-candidate", args.expected_head)
    outer = download_artifact(ref, out, "current")
    return extract_cpu_artifact(outer, ref, out, "current-cpu.zip")


def audit_sbom(args, out):
    import tomllib
    run_id = exact_run("quality.yml", args.expected_head)
    ref = artifact_ref(run_id, "dependency-audit", args.expected_head)
    archive = download_artifact(ref, out, "audit")
    with zipfile.ZipFile(archive) as z:
        members = z.infolist()
        if len(members) > 1000 or len({m.filename.casefold() for m in members}) != len(members):
            raise ValueError("ambiguous audit artifact members")
        expected = {(p["name"], p["version"]) for p in tomllib.loads(
            (ROOT/"src-tauri/Cargo.lock").read_text(encoding="utf-8"))["package"]}
        matches = []
        for item in members:
            if not re.fullmatch(r"(?:src-tauri/)?[A-Za-z0-9_.-]*sbom[A-Za-z0-9_.-]*\.json", item.filename):
                if not item.filename.lower().endswith(".cdx.json"):
                    continue
            if item.is_dir() or not 0 < item.file_size <= 32*1024**2:
                continue
            raw = z.read(item)
            data = json.loads(raw.decode("utf-8-sig"))
            if data.get("bomFormat") != "CycloneDX":
                continue
            rows = {(p.get("name"), p.get("version")) for p in data.get("components", [])}
            if rows and rows <= expected:
                matches.append((item.filename, raw))
        if len(matches) != 1:
            raise campaign.Blocked("unique exact Rust CycloneDX SBOM not found")
        member, raw = matches[0]
    target = out / "sbom.cdx.json"
    with target.open("xb") as stream:
        stream.write(raw)
    return {"path": str(target), "sha256": digest(target), "member": member, "provenance": ref,
            "scope": "exact CI Rust SBOM; formal local locked comparison still required"}


def prepare_candidate(args, rows, receipt, out):
    if args.desktop_zip:
        attempt(rows, "desktop_historical", lambda: historical_candidate(args, out))
    elif args.acquire_artifacts:
        attempt(rows, "desktop_current", lambda: current_candidate(args, out))
    else:
        rows["desktop_current"] = report_row("NOT_RUN", "artifact network not authorized")
    current = rows.get("desktop_current", {}).get("detail") if rows.get("desktop_current", {}).get("status") == "PASS" else None
    if not args.desktop_zip:
        attempt(rows, "desktop_historical", lambda: historical_candidate(args, out))
    prior = rows.get("desktop_historical", {}).get("detail") if rows.get("desktop_historical", {}).get("status") == "PASS" else None
    chosen = current or prior
    if args.desktop_zip and chosen and chosen["revision"] == args.expected_head:
        historical_args = argparse.Namespace(desktop_zip=None, acquire_artifacts=args.acquire_artifacts)
        old = attempt(rows, "desktop_rollback", lambda: historical_candidate(historical_args, out))
        prior = old["detail"] if old["status"] == "PASS" else None
    if getattr(args, "build_desktop_if_needed", False) and (not chosen or chosen["revision"] != args.expected_head):
        def local_exact():
            if not receipt or any(rows.get(k, {}).get("status") != "PASS" for k in
                                  ("runtime_cpu", "hardware", "upstream", "python_regression", "sdlc_regression", "javascript_regression")):
                raise campaign.Blocked("exact desktop build requires reviewed CPU, hardware, upstream and regressions")
            if not memory_observation()["admission_4096_mib"]:
                raise campaign.Blocked("insufficient free RAM/commit for offline desktop build")
            folder = None
            def remember(p):
                nonlocal folder
                folder = p
            code = assemble_local.assemble(argparse.Namespace(expected_head=args.expected_head,
                receipt=receipt, desktop_zip=None, desktop_sha256=None,
                build_desktop=True, allow_cargo_network=False), on_evidence=remember)
            if folder is None or code not in (0, 3):
                raise RuntimeError(f"locked local desktop assembly exit={code}; evidence={folder}")
            report = read_json(folder/"RESULTADOS.json")
            archive = folder/"MINI_CHAT_FULL_CANDIDATE.zip"
            verified = verify_candidate(archive, report["package"]["sha256"])
            if verified["revision"] != args.expected_head:
                raise ValueError("locally built candidate revision mismatch")
            return {"path": str(archive), **verified, "gpu": code == 0, "assembled_evidence": str(folder),
                    "activated": False, "provenance": {"scope": "local locked offline build; not publisher attestation"}}
        local = attempt(rows, "local_exact_assembly", local_exact)
        if local["status"] == "PASS":
            c = local["detail"]
            rows["candidate_stage"] = report_row("PASS", c)
            return {"current": c, "previous": prior if prior and prior["revision"] != c["revision"] else None}
    if chosen is None:
        rows["candidate_stage"] = report_row("BLOCKED", "no independently verified desktop archive")
        return {}
    def equivalent():
        exact = product_equivalent(chosen["revision"], args.expected_head)
        return {"exact_head": exact, "revision": chosen["revision"], "product_sources_unchanged": True}
    if attempt(rows, "desktop_source", equivalent)["status"] != "PASS":
        rows["candidate_stage"] = report_row("BLOCKED", "desktop source incompatible")
        return {}
    def assemble():
        folder = None
        def remember(p):
            nonlocal folder
            folder = p
        code = assemble_local.assemble(argparse.Namespace(expected_head=args.expected_head,
            receipt=receipt, desktop_zip=pathlib.Path(chosen["path"]), desktop_sha256=chosen["sha256"],
            build_desktop=False, allow_cargo_network=False), on_evidence=remember)
        if folder is None or code not in (0, 3):
            raise RuntimeError(f"assembly exit={code}; evidence={folder}")
        record = read_json(folder/"RESULTADOS.json")
        archive = folder/"MINI_CHAT_FULL_CANDIDATE.zip"
        verification = verify_candidate(archive, record["package"]["sha256"])
        return {"path": str(archive), **verification, "gpu": code == 0,
                "assembled_evidence": str(folder), "activated": False}
    if receipt and all(rows.get(k, {}).get("status") == "PASS" for k in ("runtime_cpu", "hardware", "upstream")):
        # Never rebuild or install globally. Assembly may preserve a CPU-only outcome.
        attempt(rows, "dual_assembly", assemble)
    else:
        rows["dual_assembly"] = report_row("BLOCKED", "reviewed local CPU inventory/receipt absent")
    if rows["dual_assembly"]["status"] == "PASS":
        candidate = rows["dual_assembly"]["detail"]
        rows["candidate_stage"] = report_row("PASS", candidate)
    else:
        def stage_cpu():
            status = install_candidate.install(pathlib.Path(chosen["path"]), out/"CPU_LAB_STAGE", chosen["sha256"])
            return {**chosen, "gpu": False, "staged": status, "activated": False}
        attempt(rows, "candidate_stage", stage_cpu)
        candidate = rows["candidate_stage"]["detail"] if rows["candidate_stage"]["status"] == "PASS" else None
    return {"current": candidate, "previous": prior if prior and candidate and prior["revision"] != candidate["revision"] else None}


def candidate_build_alignment(candidate):
    # Cheap precheck of the *formal* quality and build_cuda identity requirements.
    archive = runtime_r3.local_plain(pathlib.Path(candidate["path"]).absolute())
    if digest(archive) != candidate["sha256"]:
        raise ValueError("prepared archive changed")
    with zipfile.ZipFile(archive) as z:
        with z.open("mini-chat-full.exe") as stream:
            expected = hashlib.file_digest(stream, "sha256").hexdigest()
        local = ROOT/"src-tauri/target/release/mini-chat-full.exe"
        result = {"candidate_exe_sha256": expected, "local_exe_sha256": None,
                  "local_exe_matches": False, "canonical_gpu_matches": False, "gpu": {}}
        if local.is_file():
            runtime_r3.local_plain(local)
            result["local_exe_sha256"] = digest(local)
            result["local_exe_matches"] = result["local_exe_sha256"] == expected
        if candidate["gpu"]:
            lock = read_json(ROOT/"config/runtime.lock.json")
            build = ROOT/"core"/("build-gpu-"+lock["target_commit"][:12])
            for name in ("llama-server.exe", "ggml-cuda.dll"):
                with z.open("runtime/gpu/"+name) as stream:
                    sha = hashlib.file_digest(stream, "sha256").hexdigest()
                options = [p for p in (build/"bin/Release"/name, build/"bin"/name) if p.is_file()]
                observed = digest(runtime_r3.local_plain(options[0])) if len(options) == 1 else None
                result["gpu"][name] = {"candidate_sha256": sha, "local_sha256": observed,
                                       "matches": observed == sha}
            result["canonical_gpu_matches"] = all(v["matches"] for v in result["gpu"].values())
    return result


def mega(args, out, readiness, receipt):
    """Independent work continues; no product launch without formal LAB inputs."""
    rows = {}
    result = {"scope": "MEGA_PREPARATION_NOT_CERTIFICATION", "head": args.expected_head,
              "physical_certification": "NOT_RUN", "gates_accepted": 0, "commercial": "NO_GO",
              "checks": rows, "formal_blockers": [], "r3_evidence_directory": None}
    overall = 70
    try:
        if readiness["checks"]["source"]["status"] != "PASS":
            rows["source"] = report_row("BLOCKED", "source not eligible; no execution")
            return 70
        regressions(rows, out)
        attempt(rows, "model_catalog", lambda: model_inventory(args.models))
        # Source regressions never authorize launch of an unverified engine.
        source_now = attempt(rows, "source_before_r3", lambda: source_identity(args.expected_head))
        if readiness["r3_eligible"] and source_now["status"] == "PASS" and all(rows[k]["status"] == "PASS" for k in ("python_regression", "sdlc_regression")):
            def run_r3():
                def remember(p):
                    result["r3_evidence_directory"] = str(p)
                code = runtime_r3.main(r3_args(args, receipt), on_evidence=remember)
                result["r3_exit_code"] = code
                if code == 130:
                    raise KeyboardInterrupt
                if code == 3:
                    raise campaign.Blocked("R3 partially completed; inspect original evidence (exit=3)")
                if code != 0:
                    raise RuntimeError(f"R3 exit={code}; inspect original evidence")
                return {"exit_code": code, "directory": result["r3_evidence_directory"]}
            attempt(rows, "r3", run_r3)
        else:
            rows["r3"] = report_row("BLOCKED", "source, regression or runtime admission incomplete")
        # Recheck source before the next independent work (tests may create files).
        if attempt(rows, "source_after_tests", lambda: source_identity(args.expected_head))["status"] != "PASS":
            return 70
        # Preserve the original readiness report; copy only new results into this report.
        prep_rows = {**readiness["checks"], **rows}
        prepared = prepare_candidate(args, prep_rows, receipt, out)
        rows.update({k: v for k, v in prep_rows.items() if k not in readiness["checks"]})
        if args.acquire_artifacts:
            attempt(rows, "exact_ci_sbom", lambda: audit_sbom(args, out))
        else:
            rows["exact_ci_sbom"] = report_row("NOT_RUN", "artifact network not authorized")
        c = prepared.get("current")
        previous = prepared.get("previous")
        sbom = rows["exact_ci_sbom"]["detail"] if rows["exact_ci_sbom"]["status"] == "PASS" else None
        blockers = result["formal_blockers"]
        if c:
            alignment = attempt(rows, "formal_build_alignment", lambda: candidate_build_alignment(c))
            if alignment["status"] != "PASS" or not alignment["detail"]["local_exe_matches"]:
                blockers.append("exact_local_locked_desktop_build_identity")
            if alignment["status"] != "PASS" or not alignment["detail"]["canonical_gpu_matches"]:
                blockers.append("canonical_cuda_binary_identity")
        for key in ("fixture_a", "fixture_b", "formal_build_cache", "formal_tools",
                    "formal_webview2", "formal_lab_account", "formal_offline", "formal_request"):
            if readiness["checks"].get(key, {}).get("status") != "PASS":
                blockers.append(key)
        if not c or c["revision"] != args.expected_head or not c["gpu"]:
            blockers.append("exact_dual_candidate")
        if not previous:
            blockers.append("distinct_verified_previous_candidate")
        if not sbom:
            blockers.append("exact_CI_Rust_SBOM")
        # This is an input inventory, NOT a formal request nor proof of local build identity.
        write_new(out/"FORMAL_INPUTS.json", {"scope": "PREPARATION_ONLY_NOT_REQUEST",
            "candidate": c, "previous": previous, "sbom": sbom,
            "fixtures": {k: readiness["checks"].get(k) for k in ("fixture_a", "fixture_b")},
            "tools": readiness["checks"].get("toolchain"), "blockers": blockers,
            "owner_authorization_required": ["disposable LAB account", "offline isolation", "human UX and acceptance"]})
        overall = 0 if c and c["gpu"] and c["revision"] == args.expected_head and previous and sbom and rows["r3"]["status"] == "PASS" and all(
            rows[k]["status"] == "PASS" for k in ("python_regression", "javascript_regression", "sdlc_regression")) else (
                3 if c or rows["r3"]["status"] == "PASS" or result.get("r3_evidence_directory") else 70)
        return overall
    except KeyboardInterrupt:
        overall = 130
        return overall
    finally:
        result["exit_code"] = overall
        write_new(out/"MEGA_RESULTS.json", result)
        index_diagnostic(out)
        print("MEGA RESULTS:", out/"MEGA_RESULTS.json", flush=True)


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
                if args.profile == "Mega" and getattr(args, "acquire_fixtures", False):
                    attempt(rows, "fixture_" + which, lambda which=which: acquire_fixture(args.models, which, out))
                else:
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
        def offline_ready():
            try:
                return network_snapshot()
            except RuntimeError as exc:
                if "physical offline isolation not observed" in str(exc):
                    raise campaign.Blocked(str(exc)) from exc
                raise
        attempt(rows, "formal_offline", offline_ready)
        if args.request and rows["source"]["status"] == "PASS":
            attempt(rows, "formal_request", lambda: inspect_request(args.request, args.expected_head))
        else:
            rows["formal_request"] = report_row("NOT_RUN", "explicit reviewed request required")
        result["gpu_required"] = bool(getattr(args, "gpu_only", False) or getattr(args, "quick", False) or args.profile == "Mega")
        result["r3_eligible"] = local_eligible(rows, require_gpu=result["gpu_required"])
        result["formal_certification"] = "NOT_RUN"
    except KeyboardInterrupt:
        result["interrupted"] = True
        return 130
    finally:
        write_new(out / "READINESS.json", result)
        if result.get("interrupted"):
            index_diagnostic(out)
    print("READINESS:", out / "READINESS.json", flush=True)
    if args.profile == "Mega":
        return mega(args, out, result, receipt)
    if args.profile == "Readiness":
        index_diagnostic(out)
        if getattr(args, "gpu_only", False):
            finalize_gpu_evidence(out)
        return 0 if result["r3_eligible"] else 70
    if not result["r3_eligible"]:
        index_diagnostic(out)
        if getattr(args, "gpu_only", False):
            finalize_gpu_evidence(out)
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
        if getattr(args, "gpu_only", False):
            finalize_gpu_evidence(out, r3_directory)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", choices=("Readiness", "LocalR3", "Mega"), default="Readiness")
    parser.add_argument("--expected-head", required=True)
    parser.add_argument("--models", type=pathlib.Path, default=ROOT.parent / "MODELOS IA LOCAL")
    parser.add_argument("--diagnostic-parent", type=pathlib.Path, default=ROOT.parent)
    parser.add_argument("--receipt", type=pathlib.Path)
    parser.add_argument("--request", type=pathlib.Path)
    parser.add_argument("--desktop-zip", type=pathlib.Path)
    parser.add_argument("--desktop-sha256")
    parser.add_argument("--acquire-artifacts", action="store_true")
    parser.add_argument("--acquire-fixtures", action="store_true")
    parser.add_argument("--build-desktop-if-needed", action="store_true")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--quick", action="store_true")
    mode.add_argument("--tune", action="store_true")
    parser.add_argument("--gpu-only", action="store_true")
    parser.add_argument("--cache-reuse", action="store_true")
    parser.add_argument("--near-timeout-seconds", type=int, default=600)
    parser.add_argument("--memory-wait-seconds", type=int, default=180)
    args = parser.parse_args(argv)
    if not re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", args.expected_head):
        parser.error("full reviewed HEAD required")
    if bool(args.desktop_zip) != bool(args.desktop_sha256) or (args.desktop_sha256 and not re.fullmatch(r"[0-9a-fA-F]{64}", args.desktop_sha256)):
        parser.error("explicit candidate ZIP requires independent SHA-256")
    if args.profile != "Mega" and (args.desktop_zip or args.acquire_artifacts or args.acquire_fixtures or args.build_desktop_if_needed):
        parser.error("artifact options require Mega")
    if not 180 <= args.near_timeout_seconds <= 900 or not 0 <= args.memory_wait_seconds <= 300:
        parser.error("invalid bounded R3 limits")
    try:
        return run(args)
    except (OSError, ValueError, RuntimeError, KeyError) as exc:
        print("BLOCKED:", str(exc)[:700], file=sys.stderr)
        return 70


if __name__ == "__main__":
    sys.exit(main())
