"""Assemble a local CPU/CUDA desktop candidate; no model download or engine rebuild.
Existing physical build receipts are observations, not publisher attestations.
No automatic launch, global configuration change, or real history access.
"""
from __future__ import annotations

import argparse
from contextlib import contextmanager
import hashlib
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import uuid
import zipfile
from datetime import datetime

TOOLS = pathlib.Path(__file__).resolve().parent
ROOT = TOOLS.parent
sys.path.insert(0, str(TOOLS))
from package_release import build, pe
from install_candidate import install
from verify_candidate import verify_candidate
from verify_runtime import entries, verify
from certification.windows_observation import windows_ps_command

# Reviewed from the operator's R3 physical receipt; not a vendor signature.
RECEIPTS = {
    "cpu": "065d164b461d0e04cbab7ef74370875f224704d39f01a13789a4efacc8f76dea",
    "gpu": "395ed8f3a61c3b341812415f46e20c019bc5a2aec79d3f1f1af632732a1404cc",
}
SERVERS = {
    "cpu": "7440d5c491447852546595561321a9d8b905012a236f17d898a4950be8d42faa",
    "gpu": "0e46140f9d0494054998fe52d41941d11415776da8c8fdd2b897421df88117b5",
}
CUDA_DLLS = ("cudart64_12.dll", "cublas64_12.dll", "cublasLt64_12.dll")
REVISION = "88405c1afe4557e6e90e078650d94d61a3a568aa"
LOCK_HASH = "b8bd805aaf355a4ac17e3296b0fe13d8252890b2f1ba25fde1ff58ab39e27bad"


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def plain(path, directory=False):
    path = pathlib.Path(path)
    m = path.lstat()
    if path.is_symlink() or getattr(m, "st_file_attributes", 0) & 0x400:
        raise ValueError("redirected path: " + str(path))
    if not (path.is_dir() if directory else path.is_file()):
        raise ValueError("unexpected file type: " + str(path))
    return path


def exact_json(path, expected):
    path = plain(path)
    if path.stat().st_size > 256 * 1024:
        raise ValueError("receipt too large")
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError("receipt SHA256 mismatch: " + path.name)
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError("duplicate receipt key")
            result[key] = value
        return result
    return json.loads(raw.decode("utf-8-sig"), object_pairs_hook=unique)


def reference_rows(record, expected_server):
    files = record["files"]
    if not isinstance(files, dict) or not 1 <= len(files) <= 80:
        raise ValueError("invalid receipt inventory")
    rows = []
    for name, row in files.items():
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,179}\.(?:exe|dll)", name, re.I):
            raise ValueError("invalid binary name")
        if type(row["bytes"]) is not int or not 0 < row["bytes"] <= 8 * 1024**3:
            raise ValueError("invalid binary size")
        if not re.fullmatch(r"[0-9a-f]{64}", row["sha256"]):
            raise ValueError("invalid binary digest")
        rows.append({"name": name, "bytes": row["bytes"], "sha256": row["sha256"]})
    if len({r["name"].casefold() for r in rows}) != len(rows):
        raise ValueError("ambiguous binary names")
    if record["server_sha256"] != expected_server or files["llama-server.exe"]["sha256"] != expected_server:
        raise ValueError("server SHA256 differs from build receipt")
    return sorted(rows, key=lambda row: row["name"].casefold())


def copy_observed(source, destination, record, expected_server):
    plain(source, True)
    rows = reference_rows(record, expected_server)
    actual = {p.name for p in source.iterdir() if p.suffix.lower() in {".exe", ".dll"}}
    if actual != {r["name"] for r in rows}:
        raise ValueError("build binary inventory differs from reviewed receipt")
    destination.mkdir()
    for row in rows:
        path = plain(source / row["name"])
        if path.stat().st_size != row["bytes"] or digest(path) != row["sha256"]:
            raise ValueError("observed binary changed: " + path.name)
        target = destination / path.name
        shutil.copyfile(path, target)
        if target.stat().st_size != row["bytes"] or digest(target) != row["sha256"]:
            raise ValueError("binary copy mismatch: " + path.name)
        pe(target)
    return rows


@contextmanager
def progress(label):
    """Heartbeat for bounded owned commands; not a fabricated completion percentage."""
    stopped = threading.Event()
    start = time.monotonic()
    def beat():
        while not stopped.wait(20):
            print(f"[WAIT] {label}: {int(time.monotonic()-start)} s elapsed", flush=True)
    worker = threading.Thread(target=beat, daemon=True)
    worker.start()
    try:
        yield
    finally:
        stopped.set()
        worker.join()


def run(args, *, cwd, log, env=None, timeout=120):
    print("[RUN]", log.name, flush=True)
    with log.open("xb") as stream, progress(log.name):
        result = subprocess.run([str(x) for x in args], cwd=cwd, env=env,
                                stdout=stream, stderr=subprocess.STDOUT, timeout=timeout)
    if result.returncode:
        raise RuntimeError(f"{log.name}: exit={result.returncode}; see full log")
    return log.read_bytes()[-65536:].decode("utf-8", errors="replace")


def git(*args, cwd=ROOT):
    return subprocess.check_output(["git", *args], cwd=cwd, stderr=subprocess.STDOUT, timeout=30)


def check_source(expected):
    if git("branch", "--show-current").decode().strip() != "main":
        raise ValueError("main required")
    if git("rev-parse", "HEAD").decode().strip() != expected:
        raise ValueError("unexpected source revision")
    if git("status", "--porcelain", "--untracked-files=no").strip():
        raise ValueError("tracked source changes; preserve them")
    if digest(ROOT / "src-tauri/Cargo.lock") != LOCK_HASH:
        raise ValueError("Cargo.lock differs from reviewed hash")


def cuda_library(path, out):
    """Local installed toolkit only; keep signature evidence and never copy drivers."""
    path = plain(path)
    pe(path)
    before = digest(path)
    quoted = str(path).replace("'", "''")
    code = ("Import-Module Microsoft.PowerShell.Security -ErrorAction Stop;"
            f"$s=Get-AuthenticodeSignature -LiteralPath '{quoted}';"
            f"$v=(Get-Item -LiteralPath '{quoted}' -ErrorAction Stop).VersionInfo;"
            "[ordered]@{status=[string]$s.Status;subject=[string]$s.SignerCertificate.Subject;"
            "company=[string]$v.CompanyName;version=[string]$v.FileVersion}|ConvertTo-Json -Compress")
    # Reuse the physical observation path. Windows PowerShell can emit CLIXML
    # diagnostics on stderr; merging streams destroys the JSON protocol.
    log = out / (path.name + ".signature.log")
    raw = windows_ps_command(code, timeout=90, log=log)
    try:
        result = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ValueError(f"{path.name}: invalid signature JSON on stdout; see {log.name}") from exc
    if (not isinstance(result, dict) or
            set(result) != {"status", "subject", "company", "version"} or
            any(not isinstance(value, str) for value in result.values())):
        raise ValueError(f"{path.name}: invalid signature record; see {log.name}")
    fields = [part.strip().casefold() for part in result["subject"].split(",")]
    cn = [v[3:] for v in fields if v.startswith("cn=")]
    org = [v[2:] for v in fields if v.startswith("o=")]
    approved = ((cn, org) == (["nvidia corporation"], ["nvidia corporation"]) or
                (cn, org) == (["microsoft windows hardware compatibility publisher"], ["microsoft corporation"]))
    if result["status"] != "Valid" or not approved or result["company"].strip().casefold() not in {"nvidia", "nvidia corporation"}:
        raise ValueError("CUDA library identity not confirmed: " + path.name)
    if digest(path) != before:
        raise ValueError("CUDA library changed during signature check")
    return {"name": path.name, "bytes": path.stat().st_size, "sha256": before, "signature": result}


def stage_profile(profile, receipt_dir, work, out):
    record = exact_json(receipt_dir / f"inventory-{profile}.json", RECEIPTS[profile])
    source = ROOT / "core" / f"build-ninja-{profile}" / "bin"
    target = work / "runtime" / profile
    rows = copy_observed(source, target, record, SERVERS[profile])
    if profile == "gpu":
        static = record["static_sm61"]
        if (static["status"] != "SM61_OBJECT_PRESENT" or static["cuda_toolkit"] != "12.9" or
                static["server_sha256"] != SERVERS[profile] or
                static["backend_sha256"] != record["files"]["ggml-cuda.dll"]["sha256"]):
            raise ValueError("SM61 receipt mismatch")
        cuda = pathlib.Path(os.environ["ProgramFiles"]) / "NVIDIA GPU Computing Toolkit/CUDA/v12.9/bin"
        plain(cuda, True)
        libraries = []
        for name in CUDA_DLLS:
            path = cuda / name
            row = cuda_library(path, out)
            if (target / name).exists():
                raise ValueError("unexpected CUDA dependency collision")
            shutil.copyfile(path, target / name)
            if digest(target / name) != row["sha256"]:
                raise ValueError("CUDA library copy mismatch")
            libraries.append(row)
            rows.append({k: row[k] for k in ("name", "bytes", "sha256")})
        (out / "cuda-libraries.json").write_text(json.dumps(libraries, indent=2), encoding="utf-8")
    license_path = target / "LICENSE-llama.cpp.txt"
    license_path.write_bytes(git("show", REVISION + ":LICENSE", cwd=ROOT / "core/upstream"))
    rows.append({"name": license_path.name, "bytes": license_path.stat().st_size, "sha256": digest(license_path)})
    reference = {"schema": 1, "files": sorted(rows, key=lambda row: row["name"].casefold())}
    verify(target, reference)
    raw = (json.dumps(reference, indent=2) + "\n").encode("utf-8")
    (target / "runtime-manifest.json").write_bytes(raw)
    trusted = target.parent / "trusted"
    trusted.mkdir(exist_ok=True)
    (trusted / (profile + ".json")).write_bytes(raw)
    system = pathlib.Path(os.environ["SYSTEMROOT"])
    env = {k.upper(): v for k, v in os.environ.items() if k.upper() in {"SYSTEMROOT", "WINDIR", "SYSTEMDRIVE", "TEMP", "TMP", "USERPROFILE", "LOCALAPPDATA"}}
    env["PATH"] = os.pathsep.join(map(str, (target, system / "System32", system)))
    version = run([target / "llama-server.exe", "--version"], cwd=target, env=env, log=out / f"staged-{profile}-version.log")
    if REVISION[:7] not in version:
        raise ValueError("staged runtime revision mismatch")
    if profile == "gpu":
        devices = run([target / "llama-server.exe", "--list-devices"], cwd=target, env=env, log=out / "staged-gpu-devices.log")
        if not re.search(r"CUDA0[^\r\n]*GTX\s*1050", devices, re.I):
            raise ValueError("staged GPU device not confirmed")
    verify(target, reference)
    return target


def desktop(args, work, out):
    if args.desktop_zip:
        receipt = verify_candidate(plain(args.desktop_zip), args.desktop_sha256)
        revision = receipt["revision"]
        if not re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", revision):
            raise ValueError("invalid desktop source revision")
        git("merge-base", "--is-ancestor", revision, args.expected_head)
        git("diff", "--quiet", revision, args.expected_head, "--", "src-tauri", "frontend", "rust-toolchain.toml")
        target = work / "mini-chat-full.exe"
        with zipfile.ZipFile(args.desktop_zip) as archive, archive.open("mini-chat-full.exe") as src, target.open("xb") as dst:
            shutil.copyfileobj(src, dst)
        if digest(args.desktop_zip) != args.desktop_sha256.lower():
            raise ValueError("desktop archive changed during extraction")
        pe(target)
        return target, revision
    flags = ["cargo", "build", "--release", "--locked", "-j", "2"]
    if not args.allow_cargo_network:
        flags.append("--offline")
    run(flags, cwd=ROOT / "src-tauri", log=out / "desktop-build.log", timeout=3600)
    target = plain(ROOT / "src-tauri/target/release/mini-chat-full.exe")
    pe(target)
    return target, args.expected_head


def assemble(args, *, on_evidence=None):
    if os.name != "nt":
        raise OSError("local assembly requires Windows")
    check_source(args.expected_head)
    evidence = plain(ROOT / "EVIDENCIAS", True)
    receipt_dir = plain(args.receipt, True)
    if receipt_dir.parent.resolve() != evidence.resolve():
        raise ValueError("receipt must be a direct EVIDENCIAS subdirectory")
    if shutil.disk_usage(evidence).free < 4 * 1024**3:
        raise ValueError("at least 4 GiB free disk required for local assembly")
    out = evidence / ("MCF_ENTREGA_" + datetime.now().strftime("%Y%m%d_%H%M%S") + "_" + uuid.uuid4().hex[:8])
    out.mkdir()
    print("EVIDENCIAS:", out, flush=True)
    if on_evidence is not None:
        on_evidence(out)
    report = {"scope": "LOCAL_CANDIDATE_NOT_CERTIFIED", "source": args.expected_head,
              "physical_certification": "NOT_RUN", "publisher_verified": False,
              "commercial": "NO_GO", "phases": {}}
    def save():
        tmp = out / "RESULTADOS.tmp"
        tmp.write_text(json.dumps(report, indent=2), encoding="utf-8")
        tmp.replace(out / "RESULTADOS.json")
    save()
    try:
        with tempfile.TemporaryDirectory(prefix="assembly-", dir=out) as folder:
            work = pathlib.Path(folder)
            (work / "runtime").mkdir()
            cpu = stage_profile("cpu", receipt_dir, work, out)
            report["phases"]["cpu"] = "PASS"
            save()
            try:
                gpu = stage_profile("gpu", receipt_dir, work, out)
                report["phases"]["gpu"] = "PASS"
            except Exception as exc:
                gpu = None
                report["phases"]["gpu"] = {"status": "INCOMPLETE", "error": str(exc)}
                print("[GPU INCOMPLETE]", exc, flush=True)
                if getattr(args, "require_gpu", False):
                    # Do not spend time compiling or package a CPU fallback.
                    raise RuntimeError("dual assembly required; GPU stage incomplete") from exc
            save()
            exe, revision = desktop(args, work, out)
            report["desktop_revision"] = revision
            report["desktop_sha256"] = digest(exe)
            check_source(args.expected_head)
            archive = out / "MINI_CHAT_FULL_CANDIDATE.zip"
            result = build(exe, cpu, gpu, archive, revision)
            report["package"] = result
            report["verified"] = verify_candidate(archive, result["sha256"])
            report["staged"] = install(archive, out / "APP", result["sha256"])
            report["result"] = "CPU_GPU_LOCAL_CANDIDATE" if gpu else "CPU_ONLY_LOCAL_CANDIDATE"
            report["launch"] = str(out / "APP/INICIAR.cmd")
            print("[CANDIDATE STAGED]", report["launch"], flush=True)
            return 0 if gpu else 3
    except Exception as exc:
        report["result"] = "INCOMPLETE"
        report["error"] = str(exc)
        print("[FAIL]", exc, flush=True)
        return 2
    finally:
        save()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--execute", action="store_true")
    parser.add_argument("--expected-head")
    parser.add_argument("--receipt", type=pathlib.Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--desktop-zip", type=pathlib.Path)
    mode.add_argument("--build-desktop", action="store_true")
    parser.add_argument("--desktop-sha256")
    parser.add_argument("--allow-cargo-network", action="store_true")
    parser.add_argument("--require-gpu", action="store_true",
                        help="stop before desktop build if GPU staging is incomplete")
    args = parser.parse_args(argv)
    if not args.execute:
        print(json.dumps({"scope": "PLAN_ONLY", "engine_rebuild": False, "physical_certification": "NOT_RUN"}))
        return 0
    if not args.receipt or not re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", args.expected_head or ""):
        parser.error("exact source revision and receipt required")
    if not (args.desktop_zip or args.build_desktop):
        parser.error("select exact CI desktop ZIP or explicit local desktop build")
    if args.desktop_zip and not re.fullmatch(r"[0-9a-fA-F]{64}", args.desktop_sha256 or ""):
        parser.error("independent desktop archive SHA256 required")
    if args.allow_cargo_network and not args.build_desktop:
        parser.error("Cargo network option requires local desktop build")
    return assemble(args)


if __name__ == "__main__":
    sys.exit(main())
