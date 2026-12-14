"""Windows-only, non-destructive physical observations for reviewed local binaries."""
from __future__ import annotations

import ctypes
import json
import os
import pathlib
import re
import secrets
import socket
import subprocess
import threading
import time
import urllib.request
from ctypes import wintypes

from evidence import digest, validate_probe
from probe_contract import NoRedirect, probe
from stage_runtime import load_reference
from verify_runtime import verify

ROOT = pathlib.Path(__file__).resolve().parents[2]


def powershell(script: str, *args: str, timeout: int = 90) -> str:
    # Fixed system executable; no interpolated user code.
    exe = pathlib.Path(os.environ["SystemRoot"]) / "System32/WindowsPowerShell/v1.0/powershell.exe"
    result = subprocess.run([str(exe), "-NoProfile", "-NonInteractive", "-File",
                             script, *args], cwd=ROOT, capture_output=True,
                            text=True, encoding="utf-8", errors="replace", timeout=timeout)
    if result.returncode:
        raise RuntimeError(f"{pathlib.Path(script).name} exit {result.returncode}: {result.stderr[-500:]}")
    return result.stdout.strip()


def passive_command(code: str, timeout: int = 20) -> str:
    exe = pathlib.Path(os.environ["SystemRoot"]) / "System32/WindowsPowerShell/v1.0/powershell.exe"
    result = subprocess.run([str(exe), "-NoProfile", "-NonInteractive", "-Command",
                             "$ErrorActionPreference='Stop'; " + code],
                            capture_output=True, text=True, timeout=timeout)
    if result.returncode:
        raise RuntimeError("Windows observation failed")
    return result.stdout.strip()


def smi_path() -> pathlib.Path:
    candidates = [pathlib.Path(os.environ["SystemRoot"]) / "System32/nvidia-smi.exe",
                  pathlib.Path(os.environ.get("ProgramFiles", "C:/Program Files")) /
                  "NVIDIA Corporation/NVSMI/nvidia-smi.exe"]
    for path in candidates:
        if path.is_file():
            # Same vendor signature control as inspect_hardware.ps1; fixed paths only.
            validated = passive_command(
                "$p=@((Join-Path $env:SystemRoot 'System32/nvidia-smi.exe'),"
                "(Join-Path $env:ProgramFiles 'NVIDIA Corporation/NVSMI/nvidia-smi.exe')) | "
                "Where-Object {Test-Path -LiteralPath $_ -PathType Leaf} | Select-Object -First 1;"
                "$s=Get-AuthenticodeSignature -LiteralPath $p;"
                "if($s.Status -eq 'Valid' -and $s.SignerCertificate.Subject -match 'NVIDIA'){ 'VALID' }")
            if validated != "VALID":
                raise RuntimeError("NVIDIA utility signature not verified")
            return path
    raise RuntimeError("NVIDIA utility unavailable")


def gpu_sample(smi: pathlib.Path) -> dict:
    row = subprocess.run([str(smi),
                          "--query-gpu=name,compute_cap,memory.total,memory.used,memory.free,utilization.gpu,temperature.gpu,driver_version",
                          "--format=csv,noheader,nounits"], capture_output=True, text=True,
                         check=True, timeout=8).stdout.strip().splitlines()
    if len(row) != 1:
        raise RuntimeError("exactly one NVIDIA GPU required for this physical campaign")
    name, cap, total, used, free, util, temperature, driver = [v.strip() for v in row[0].split(",")]
    nums = [int(x) for x in (total, used, free, util, temperature)]
    if not re.fullmatch(r"NVIDIA GeForce GTX 1050", name) or cap != "6.1" or not 3500 <= nums[0] <= 4400:
        raise RuntimeError("not the target GTX 1050 SM61 4 GiB")
    return dict(zip(("name", "compute_cap", "total_mib", "used_mib", "free_mib",
                     "util_percent", "temperature_c", "driver"),
                    (name, cap, *nums, driver)))


class PerformanceInfo(ctypes.Structure):
    _fields_ = [("cb", wintypes.DWORD)] + [(name, ctypes.c_size_t) for name in
        ("commit_total", "commit_limit", "commit_peak", "physical_total", "physical_available",
         "system_cache", "kernel_total", "kernel_paged", "kernel_nonpaged", "page_size")] + [
        ("handles", wintypes.DWORD), ("processes", wintypes.DWORD), ("threads", wintypes.DWORD)]


def memory() -> dict:
    info = PerformanceInfo()
    info.cb = ctypes.sizeof(info)
    psapi = ctypes.WinDLL("psapi", use_last_error=True)
    psapi.GetPerformanceInfo.argtypes = [ctypes.POINTER(PerformanceInfo), wintypes.DWORD]
    psapi.GetPerformanceInfo.restype = wintypes.BOOL
    if not psapi.GetPerformanceInfo(ctypes.byref(info), info.cb):
        raise OSError("GetPerformanceInfo failed")
    mib = lambda pages: pages * info.page_size // (1024**2)
    return {"ram_total_mib": mib(info.physical_total), "ram_available_mib": mib(info.physical_available),
            "commit_used_mib": mib(info.commit_total), "commit_available_mib": mib(info.commit_limit-info.commit_total)}


def wddm_shared():
    """All Windows adapters' shared usage, not attribution to the NVIDIA process."""
    raw = passive_command(
        "$r=@(Get-CimInstance Win32_PerfFormattedData_GPUPerformanceCounters_GPUAdapterMemory);"
        "if($r.Count -eq 0){throw 'No GPU adapter counters'};"
        "[long](($r|Measure-Object -Property SharedUsage -Sum).Sum)")
    return int(raw)//(1024**2)


def network_snapshot() -> dict:
    result = json.loads(passive_command(
        "$a=@(Get-NetAdapter -IncludeHidden | Where-Object Status -eq 'Up');"
        "$r=@(Get-NetRoute | Where-Object {$_.DestinationPrefix -in @('0.0.0.0/0','::/0')});"
        "[ordered]@{up_adapters=$a.Count;default_routes=$r.Count}|ConvertTo-Json -Compress"))
    # Deliberately conservative: operator must isolate all network adapters beforehand.
    if result != {"up_adapters": 0, "default_routes": 0}:
        raise RuntimeError("physical offline isolation not observed; no network settings changed")
    return result


def verified_runtime(directory: pathlib.Path) -> dict:
    reference = directory.parent / "trusted" / (directory.name + ".json")
    if reference.read_bytes() != (directory / "runtime-manifest.json").read_bytes():
        raise ValueError("runtime manifest differs from reviewed reference")
    result = verify(directory, load_reference(reference))
    return {**result, "server_sha256": digest(directory / "llama-server.exe"),
            "manifest_sha256": digest(reference)}


def parse_offload_summary(raw: str, requested: int) -> dict:
    """Interpret the pinned llama.cpp total, not a request or buffer count."""
    counts = {(int(done), int(total)) for done, total in
              re.findall(r"(?m)^.*?offloaded\s+(\d+)/(\d+)\s+layers to GPU\s*$", raw)}
    if not counts and requested == 0:
        return {"observed": 0, "total": None, "complete": False}
    if len(counts) != 1:
        raise RuntimeError("GPU offload summary missing or contradictory")
    done, total = counts.pop()
    if not 1 <= total <= 513 or not 0 <= done <= total or done != requested:
        raise RuntimeError(f"GPU offload mismatch: requested {requested}, logged {done}/{total}")
    return {"observed": done, "total": total, "complete": done == total}


def run_profile(directory: pathlib.Path, model: pathlib.Path, layers: int, kv: str,
                samples: int, log: pathlib.Path, smi: pathlib.Path | None) -> dict:
    """One owned process, private API key, sequential authentic contract requests."""
    inventory = verified_runtime(directory)
    if not 0 <= layers <= 128 or kv not in {"f16", "q8_0"} or not 1 <= samples <= 3:
        raise ValueError("unapproved profile")
    if (layers == 0) != (directory.name == "cpu") or (layers == 0 and kv != "f16"):
        raise ValueError("CPU must be independent of CUDA")
    start_mem = memory()
    # Conservative blanket admission for the pinned compact LAB fixture.
    if min(start_mem["ram_available_mib"], start_mem["commit_available_mib"]) < 4096:
        raise RuntimeError("insufficient measured RAM/commit headroom")
    baseline_gpu = gpu_sample(smi) if smi is not None else None
    shared_start = None
    if smi is not None:
        try:
            shared_start = wddm_shared()
        except (OSError, ValueError, RuntimeError, subprocess.SubprocessError):
            # Unknown is diagnostic, never substituted by zero.
            pass
    if layers and (baseline_gpu is None or baseline_gpu["free_mib"] < 1536):
        raise RuntimeError("insufficient dedicated VRAM headroom")
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    key = secrets.token_hex(32)
    env = {name: os.environ[name] for name in ("SystemRoot", "WINDIR", "SystemDrive",
           "TEMP", "TMP", "USERPROFILE", "LOCALAPPDATA") if name in os.environ}
    root = pathlib.Path(env["SystemRoot"])
    env["PATH"] = os.pathsep.join(map(str, (directory, root/"System32", root)))
    env["LLAMA_API_KEY"] = key
    args = [str(directory/"llama-server.exe"), "--host", "127.0.0.1", "--port", str(port),
            "-m", str(model), "-c", "8192", "-np", "1", "-t", "4", "-b", "256", "-ub", "128",
            "--fit", "off", "--no-context-shift", "--no-ui", "--no-agent", "--no-slots",
            "--cache-ram", "0", "-ngl", str(layers), "--flash-attn",
            "on" if kv == "q8_0" else "auto", "-ctk", kv, "-ctv", kv]
    if not layers:
        args += ["--device", "none", "--no-kv-offload"]
    stop = threading.Event()
    series, issues = [], []
    started = time.monotonic()
    stage = ["load"]
    def monitor():
        while not stop.is_set():
            try:
                row = {"elapsed_seconds": time.monotonic()-started, "stage": stage[0], **memory()}
                if smi is not None:
                    row["gpu"] = gpu_sample(smi)
                series.append(row)
                if min(row["ram_available_mib"], row["commit_available_mib"]) < 768 or (
                        layers and row["gpu"]["free_mib"] < 128):
                    issues.append("critical sampled resource reserve")
                    if child.poll() is None:
                        child.terminate()
                    stop.set()
            except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as exc:
                issues.append(type(exc).__name__)
            stop.wait(1)
    with log.open("xb") as output:
        child = subprocess.Popen(args, cwd=directory, env=env, stdin=subprocess.DEVNULL,
                                 stdout=output, stderr=subprocess.STDOUT)
        thread = threading.Thread(target=monitor, daemon=True)
        thread.start()
        try:
            opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect())
            while True:
                if child.poll() is not None:
                    raise RuntimeError(f"owned engine exited: {child.returncode}")
                if time.monotonic()-started > 180:
                    raise TimeoutError("load timed out")
                try:
                    with opener.open(f"http://127.0.0.1:{port}/health", timeout=2) as response:
                        if json.loads(response.read(4096)).get("status") == "ok":
                            break
                except (OSError, ValueError):
                    pass
                time.sleep(.5)
            owners = json.loads(passive_command(
                f"@(Get-NetTCPConnection -State Listen -LocalPort {port} | "
                "Select-Object LocalAddress,OwningProcess)|ConvertTo-Json -Compress"))
            owners = owners if isinstance(owners, list) else [owners]
            if owners != [{"LocalAddress":"127.0.0.1","OwningProcess":child.pid}]:
                raise RuntimeError("local listener ownership mismatch")
            loaded = time.monotonic()-started
            stage[0] = "generation"
            records = []
            for _ in range(samples):
                if child.poll() is not None:
                    raise RuntimeError("owned engine exited")
                row = probe(port, key, 8192, near_limit=True, uncached=True)
                validate_probe(row)
                records.append(row)
        finally:
            stop.set()
            thread.join(12)
            if child.poll() is None:
                child.terminate()
                try:
                    child.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    child.kill()
                    child.wait(timeout=10)
    # Logs are synthetic and bounded for parsing; do not include secrets in JSON.
    if log.stat().st_size > 16*1024*1024:
        raise RuntimeError("unexpected oversized engine log")
    raw = log.read_text(encoding="utf-8", errors="replace")
    offload = parse_offload_summary(raw, layers)
    observed = offload["observed"]
    samples_gpu = [row["gpu"] for row in series if "gpu" in row]
    gpu_active = any(row["stage"] == "generation" and row.get("gpu", {}).get("util_percent", 0) > 0
                     for row in series)
    if layers and (not observed or not gpu_active):
        raise RuntimeError("GPU offload/activity not positively observed")
    if issues or not {"load", "generation"} <= {row["stage"] for row in series}:
        raise RuntimeError("incomplete resource sampling")
    if min(row["ram_available_mib"] for row in series) < 1024 or min(row["commit_available_mib"] for row in series) < 1024:
        raise RuntimeError("sampled resource reserve exhausted")
    if layers and min(g["free_mib"] for g in samples_gpu) < 256:
        raise RuntimeError("sampled dedicated VRAM reserve exhausted")
    shared_after = None
    if smi is not None:
        try:
            shared_after = wddm_shared()
        except (OSError, ValueError, RuntimeError, subprocess.SubprocessError):
            pass
    return {"wddm_all_adapters_shared_before_mib": shared_start,
            "wddm_all_adapters_shared_after_mib": shared_after,
            "profile": directory.name, "layers_requested": layers, "kv": kv,
            "offloaded_layers_observed": observed, "offload_total_layers": offload["total"],
            "offload_complete": offload["complete"], "gpu_activity_observed": gpu_active,
            "inventory": inventory, "model_sha256": digest(model), "load_seconds": loaded,
            "records": records, "resource_series": series,
            "sampled_system_ram_used_peak_mib": max(r["ram_total_mib"]-r["ram_available_mib"] for r in series),
            "sampled_system_commit_peak_mib": max(r["commit_used_mib"] for r in series),
            "sampled_device_vram_peak_mib": max((g["used_mib"] for g in samples_gpu), default=None),
            "sampled_gpu_temperature_peak_c": max((g["temperature_c"] for g in samples_gpu), default=None),
            "scope": "sampled system/device totals, not process-exclusive peaks; WDDM shared memory not attributed"}
