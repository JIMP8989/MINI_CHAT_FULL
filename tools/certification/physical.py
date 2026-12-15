"""Windows-only, non-destructive physical observations for reviewed local binaries."""
from __future__ import annotations

import ctypes
import json
import math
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
from dataclasses import dataclass, asdict

from evidence import digest, plain_path, validate_probe, write_new
from nvidia_catalog import verify_catalog_package
from offload_evidence import (clean_log_text, cuda_model_buffers, parse_offload_summary, read_log,
                              StartupObservabilityError, startup_gpu_evidence)
from windows_observation import (AdmissionBlocked, checked_capture, check_memory,
                                 owns_loopback, windows_ps_command, windows_ps_environment, validate_nvidia_signature)
from probe_contract import NoRedirect, probe
from stage_runtime import load_reference
from verify_runtime import verify

ROOT = pathlib.Path(__file__).resolve().parents[2]


def powershell(script: str, *args: str, timeout: int = 90) -> str:
    # Explicit Windows PowerShell and its own modules; no change to execution policy.
    exe, env = windows_ps_environment()
    stdout, _ = checked_capture([exe, "-NoProfile", "-NonInteractive", "-File", script, *args],
                                cwd=ROOT, env=env, timeout=timeout)
    return stdout.strip()


def passive_command(code: str, timeout: int = 20) -> str:
    return windows_ps_command(code, timeout=timeout)


def smi_path(log: pathlib.Path | None = None) -> pathlib.Path:
    candidates = [pathlib.Path(os.environ["SystemRoot"]) / "System32/nvidia-smi.exe",
                  pathlib.Path(os.environ.get("ProgramFiles", "C:/Program Files")) /
                  "NVIDIA Corporation/NVSMI/nvidia-smi.exe"]
    for path in candidates:
        if path.is_file():
            # Inspect the original path and every ancestor before reading or executing.
            path = plain_path(path)
            # Verify this exact fixed path, not another PATH candidate.
            before = digest(path)
            quoted = str(path).replace("'", "''")
            result = json.loads(windows_ps_command(
                "Import-Module Microsoft.PowerShell.Security -ErrorAction Stop;"
                f"$s=Get-AuthenticodeSignature -LiteralPath '{quoted}';"
                f"$v=(Get-Item -LiteralPath '{quoted}' -ErrorAction Stop).VersionInfo;"
                "[ordered]@{status=[string]$s.Status;subject=[string]$s.SignerCertificate.Subject;"
                "signature_type=[string]$s.SignatureType;thumbprint=[string]$s.SignerCertificate.Thumbprint;"
                "company=[string]$v.CompanyName;original_filename=[string]$v.OriginalFilename;"
                "internal_name=[string]$v.InternalName;file_version=[string]$v.FileVersion;"
                "description=[string]$v.FileDescription;product=[string]$v.ProductName}|ConvertTo-Json -Compress",
                log=log))
            proof = None
            # Do not catch arbitrary trust errors or synthesize PE metadata. Only the
            # explicit missing-name catalog case can use live package verification.
            if (result.get("signature_type") == "Catalog"
                    and result.get("original_filename") == ""
                    and result.get("internal_name") == ""):
                proof = verify_catalog_package(path, result, log)
                signer = proof["policy"]
                if proof["utility_sha256"] != before or digest(plain_path(path)) != before:
                    raise RuntimeError("NVIDIA utility changed before verified telemetry")
                telemetry = gpu_sample(path, log=None if log is None else log.with_name("nvidia-catalog-telemetry.log"))
                if telemetry["driver"] != proof["smi_version"]:
                    raise RuntimeError("verified utility and active device telemetry versions disagree")
                proof["initial_device_telemetry"] = telemetry
            else:
                signer = validate_nvidia_signature(result)
            if digest(plain_path(path)) != before:
                raise RuntimeError("NVIDIA utility changed during signature verification")
            if log is not None:
                write_new(log.with_name("nvidia-identity.json"),
                          {"path": str(path), "sha256": before, "publisher_policy": signer,
                           "catalog_proof": proof, **result})
            return path
    raise RuntimeError("NVIDIA utility unavailable at fixed driver locations")


def gpu_sample(smi: pathlib.Path, *, log: pathlib.Path | None = None) -> dict:
    system = pathlib.Path(os.environ["SystemRoot"])
    env = {k.upper(): v for k, v in os.environ.items()}
    env["PATH"] = os.pathsep.join(map(str, (smi.parent, system/"System32", system)))
    stdout, _ = checked_capture([smi,
                          "--query-gpu=name,compute_cap,memory.total,memory.used,memory.free,utilization.gpu,temperature.gpu,driver_version",
                          "--format=csv,noheader,nounits"],
                          cwd=smi.parent, env=env, timeout=8, log=log)
    row = stdout.strip().splitlines()
    if len(row) != 1:
        raise RuntimeError("exactly one NVIDIA GPU required for this physical campaign")
    name, cap, total, used, free, util, temperature, driver = [v.strip() for v in row[0].split(",")]
    nums = [int(x) for x in (total, used, free, util, temperature)]
    if not re.fullmatch(r"NVIDIA GeForce GTX 1050", name) or cap != "6.1" or not 3500 <= nums[0] <= 4400:
        raise RuntimeError("not the target GTX 1050 SM61 4 GiB")
    total, used, free, util, temperature = nums
    if not (0 <= used <= total and 0 <= free <= total and 0 <= util <= 100 and 0 <= temperature <= 120):
        raise RuntimeError("invalid NVIDIA device telemetry")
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


@dataclass(frozen=True)
class Tuning:
    threads: int = 4
    threads_batch: int = 4
    batch: int = 256
    ubatch: int = 128

    def flags(self) -> list[str]:
        if (type(self.threads) is not int or self.threads not in (2, 4)
                or type(self.threads_batch) is not int or self.threads_batch not in (2, 4, 8)
                or type(self.batch) is not int or self.batch not in (128, 256, 512)
                or type(self.ubatch) is not int or self.ubatch not in (64, 128, 256)
                or self.ubatch > self.batch):
            raise ValueError("unapproved bounded tuning profile")
        return ["-t", str(self.threads), "-tb", str(self.threads_batch),
                "-b", str(self.batch), "-ub", str(self.ubatch)]


def run_profile(directory: pathlib.Path, model: pathlib.Path, layers: int, kv: str,
                samples: int, log: pathlib.Path, smi: pathlib.Path | None) -> dict:
    """One owned process, private API key, sequential authentic contract requests."""
    inventory = verified_runtime(directory)
    return observe_runtime(directory, model, layers, kv, samples, log, smi,
                           profile=directory.name, inventory=inventory)


def latest_prompt_progress(log, offset):
    """Last complete pinned llama.cpp prefill log after this request began; not an ETA."""
    try:
        with log.open("rb") as stream:
            stream.seek(0, os.SEEK_END)
            size = stream.tell()
            if size <= offset:
                return None
            stream.seek(max(offset, size - 65536))
            raw = stream.read(65536)
    except OSError:
        return None
    # Ignore an incomplete trailing line and do not expose raw logs.
    lines = raw.split(b"\n")[:-1]
    pattern = (rb"prompt processing, n_tokens =\s*(\d+), progress =\s*([0-9.]+),"
               rb"\s*t =\s*([0-9.]+) s /\s*([0-9.]+) tokens per second")
    for line in reversed(lines):
        match = re.search(pattern, line)
        if match:
            try:
                tokens = int(match.group(1))
                fraction, elapsed, rate = map(float, match.groups()[1:])
                if (0 <= tokens <= 8192 and 0 <= fraction <= 1 and elapsed >= 0 and rate >= 0
                        and all(math.isfinite(v) for v in (fraction, elapsed, rate))):
                    return {"processed_tokens": tokens, "fraction": fraction,
                            "reported_seconds": elapsed, "prompt_tokens_per_second": rate}
            except ValueError:
                pass
    return None


def observe_runtime(directory: pathlib.Path, model: pathlib.Path, layers: int, kv: str,
                    samples: int, log: pathlib.Path, smi: pathlib.Path | None, *,
                    profile: str, inventory: dict, tuning: Tuning = Tuning(),
                    short_samples: int = 0, cuda_bin: pathlib.Path | None = None,
                    diagnostic_dir: pathlib.Path | None = None, progress=None,
                    thermal_guard: bool = False, near_timeout_seconds: int = 180,
                    warm_cache: bool = False, expected_total: int | None = None) -> dict:
    """Common measurement core. Caller verifies runtime; only run_profile makes candidate evidence."""
    if type(near_timeout_seconds) is not int or not 180 <= near_timeout_seconds <= 900:
        raise ValueError("near-limit timeout must be 180..900 seconds")
    if type(warm_cache) is not bool or (warm_cache and profile != "gpu"):
        raise ValueError("cache experiment requires a GPU profile")
    tuning_flags = tuning.flags()
    if (profile not in {"cpu", "gpu"} or (cuda_bin is not None and profile != "gpu")
            or type(short_samples) is not int or not 0 <= short_samples <= 3):
        raise ValueError("invalid diagnostic profile")
    if not 0 <= layers <= 128 or kv not in {"f16", "q8_0"} or not 1 <= samples <= 3:
        raise ValueError("unapproved profile")
    if (layers == 0) != (profile == "cpu") or (layers == 0 and kv != "f16"):
        raise ValueError("CPU must be independent of CUDA")
    start_mem = memory()
    # Conservative blanket admission for the pinned compact LAB fixture.
    if diagnostic_dir is not None:
        write_new(diagnostic_dir / "admission-memory.json", start_mem)
    check_memory(start_mem)
    baseline_gpu = gpu_sample(smi) if smi is not None else None
    shared_start = None
    if smi is not None:
        try:
            shared_start = wddm_shared()
        except (OSError, ValueError, RuntimeError, subprocess.SubprocessError):
            # Unknown is diagnostic, never substituted by zero.
            pass
    if diagnostic_dir is not None and baseline_gpu is not None:
        write_new(diagnostic_dir / "admission-gpu.json", baseline_gpu)
    if layers and (baseline_gpu is None or baseline_gpu["free_mib"] < 1536):
        raise AdmissionBlocked("insufficient dedicated VRAM headroom: " + str(baseline_gpu))
    if thermal_guard and baseline_gpu is not None and baseline_gpu["temperature_c"] >= 75:
        raise AdmissionBlocked(f"R3 admission temperature={baseline_gpu['temperature_c']} C; allow cooling")
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    key = secrets.token_hex(32)
    env = {name: os.environ[name] for name in ("SystemRoot", "WINDIR", "SystemDrive",
           "TEMP", "TMP", "USERPROFILE", "LOCALAPPDATA") if name in os.environ}
    root = pathlib.Path(env["SystemRoot"])
    # Only the explicitly verified local CUDA toolchain can extend the local LAB PATH.
    paths = (directory, root/"System32", root) if cuda_bin is None else (directory, cuda_bin, root/"System32", root)
    env["PATH"] = os.pathsep.join(map(str, paths))
    env["LLAMA_API_KEY"] = key
    args = [str(directory/"llama-server.exe"), "--host", "127.0.0.1", "--port", str(port),
            "-m", str(model), "-c", "8192", "-np", "1", *tuning_flags,
            # b13171 routes native INFO through TRACE (4); CPU keeps its prior level.
            "--log-verbosity", "4" if layers else "3", "--log-colors", "off",
            "--fit", "off", "--no-context-shift", "--no-ui", "--no-agent", "--no-slots",
            "--cache-ram", "0", "-ngl", str(layers), "--flash-attn",
            "on" if kv == "q8_0" else "auto", "-ctk", kv, "-ctv", kv]
    if not layers:
        args += ["--device", "none", "--no-kv-offload"]
    else:
        args += ["--device", "CUDA0"]
    stop = threading.Event()
    series, issues = [], []
    started = time.monotonic()
    stage = ["load"]
    request_state = [("load", started, 0, None)]
    def monitor():
        next_heartbeat = started + 10
        while not stop.is_set():
            try:
                now = time.monotonic()
                active = request_state[0]
                label, request_start, offset, hard_limit = active
                if hard_limit is not None and now-request_start >= hard_limit and request_state[0] is active:
                    raise TimeoutError(f"owned request wall budget exceeded ({hard_limit}s including preflight)")
                row = {"elapsed_seconds": now-started, "stage": stage[0],
                       "request": label, "request_elapsed_seconds": max(0, now-request_start), **memory()}
                if smi is not None:
                    row["gpu"] = gpu_sample(smi)
                series.append(row)
                if diagnostic_dir is not None:
                    with (diagnostic_dir / "telemetry.jsonl").open("a", encoding="utf-8") as trace:
                        trace.write(json.dumps(row, allow_nan=False) + "\n")
                if min(row["ram_available_mib"], row["commit_available_mib"]) < 1024 or (
                        layers and row["gpu"]["free_mib"] < 256):
                    raise RuntimeError("critical sampled resource reserve")
                if thermal_guard and row.get("gpu", {}).get("temperature_c", 0) >= 80:
                    raise RuntimeError("R3 conservative thermal stop")
                if progress is not None and now >= next_heartbeat:
                    gpu_note = ""
                    pp = latest_prompt_progress(log, offset) if hard_limit is not None else None
                    pp_note = (f"; último prefill reportado={pp['fraction']:.0%}, "
                               f"{pp['processed_tokens']} tokens, {pp['prompt_tokens_per_second']:.2f} tok/s"
                               if pp is not None else "; prefill aún no observado")
                    if "gpu" in row:
                        g = row["gpu"]
                        gpu_note = f"; GPU {g['util_percent']}%, {g['temperature_c']} C, VRAM libre {g['free_mib']} MiB"
                    progress(f"HEARTBEAT {label}: {row['request_elapsed_seconds']:.0f}s; RAM libre "
                             f"{row['ram_available_mib']} MiB; commit libre {row['commit_available_mib']} MiB"
                             f"{gpu_note}{pp_note}; no es ETA")
                    next_heartbeat = now + 10
            except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as exc:
                issues.append(str(exc)[:160])
                stop.set()
                if child.poll() is None:
                    try:
                        child.terminate()
                    except OSError:
                        pass
                break
            stop.wait(1)
    with log.open("xb") as output:
        child = subprocess.Popen(args, cwd=directory, env=env, stdin=subprocess.DEVNULL,
                                 stdout=output, stderr=subprocess.STDOUT)
        thread = threading.Thread(target=monitor, daemon=True)
        thread.start()
        try:
            opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect())
            while True:
                if stop.is_set() or child.poll() is not None:
                    raise RuntimeError(f"owned engine stopped: {issues or child.returncode}")
                if time.monotonic()-started > 180:
                    raise TimeoutError("load timed out")
                try:
                    with opener.open(f"http://127.0.0.1:{port}/health", timeout=2) as response:
                        if json.loads(response.read(4096)).get("status") == "ok":
                            break
                except (OSError, ValueError):
                    pass
                time.sleep(.5)
            if not owns_loopback(port, child.pid):
                raise RuntimeError("local listener ownership mismatch")
            loaded = time.monotonic()-started
            if layers:
                # The logger is asynchronous. Allow a bounded drain after health,
                # without generating tokens or weakening the final log review.
                deadline = time.monotonic() + 5
                while True:
                    if stop.is_set() or child.poll() is not None:
                        raise RuntimeError(f"owned engine stopped: {issues or child.returncode}")
                    try:
                        if log.stat().st_size > 16*1024*1024:
                            raise StartupObservabilityError("oversized startup log")
                        startup_gpu_evidence(read_log(log), layers, expected_total)
                        break
                    except StartupObservabilityError:
                        if time.monotonic() >= deadline:
                            raise
                        time.sleep(.2)
            stage[0] = "generation"
            records, short_records, warm_records = [], [], []
            cache_error = None
            workloads = [(False, short_samples, short_records, True, "short"),
                         (True, samples, records, True, "near")]
            if warm_cache:
                workloads.append((True, 1, warm_records, False, "warm"))
            for near, count, destination, uncached, label in workloads:
                for i in range(count):
                    if stop.is_set() or child.poll() is not None:
                        raise RuntimeError(f"owned engine stopped: {issues or child.returncode}")
                    deadline = near_timeout_seconds if near else 180
                    request_state[0] = (f"{label} {i+1}/{count}", time.monotonic(), log.stat().st_size, deadline+120)
                    if progress is not None:
                        progress(f"{label} {i+1}/{count} started; SSE deadline={deadline}s")
                    try:
                        row = probe(port, key, 8192, near_limit=near, uncached=uncached,
                                    deadline_seconds=deadline, progress=progress)
                        validate_probe(row, near_limit=near)
                    except Exception as exc:
                        timed_out = isinstance(exc, TimeoutError) or any(
                            "owned request wall budget exceeded" in issue for issue in issues)
                        if diagnostic_dir is not None:
                            write_new(diagnostic_dir / f"{label}-{i+1}-failure.json",
                                      {"status": "TIMEOUT" if timed_out else "FAIL",
                                       "elapsed_seconds": time.monotonic()-request_state[0][1],
                                       "stream_deadline_seconds": deadline,
                                       "last_prompt_progress": latest_prompt_progress(log, request_state[0][2]),
                                       "error": str(exc)[:300], "monitor_issues": list(issues)})
                        if label == "warm" and not issues and child.poll() is None:
                            cache_error = str(exc)[:300]
                            if progress is not None:
                                progress("optional warm-cache observation incomplete; cold records retained")
                            break
                        if timed_out and not isinstance(exc, TimeoutError):
                            raise TimeoutError("owned request wall budget exceeded") from exc
                        raise
                    finally:
                        request_state[0] = ("between requests", time.monotonic(), log.stat().st_size, None)
                    destination.append(row)
                    if diagnostic_dir is not None:
                        write_new(diagnostic_dir / f"{label}-{i+1}.json", row)
                    if progress is not None:
                        progress(f"{label} {i+1}/{count} PASS: TTFT={row['ttft_seconds']:.2f}s; "
                                 f"E2E={row['end_to_end_tokens_per_second']:.2f} tok/s")
            if stop.is_set() or child.poll() is not None:
                raise RuntimeError(f"owned engine stopped: {issues or child.returncode}")
        finally:
            stop.set()
            thread.join(12)
            if thread.is_alive():
                issues.append("resource monitor did not stop within deadline")
            if child.poll() is None:
                child.terminate()
                try:
                    child.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    child.kill()
                    child.wait(timeout=10)
            if diagnostic_dir is not None:
                write_new(diagnostic_dir / "monitor.json", {"issues": issues, "samples": len(series)})
    # Logs are synthetic and bounded for parsing; do not include secrets in JSON.
    if log.stat().st_size > 16*1024*1024:
        raise RuntimeError("unexpected oversized engine log")
    raw = read_log(log)
    offload = parse_offload_summary(raw, layers)
    observed = offload["observed"]
    buffers = cuda_model_buffers(raw)
    samples_gpu = [row["gpu"] for row in series if "gpu" in row]
    gpu_active = any(row["stage"] == "generation" and row.get("gpu", {}).get("util_percent", 0) > 0
                     for row in series)
    if layers and (not observed or not buffers or not gpu_active):
        raise RuntimeError("GPU layers/model buffer/activity not positively observed")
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
    warm_observation = {"status": "NOT_REQUESTED"}
    if warm_cache:
        warm_observation = {"status": "INCOMPLETE", "error": cache_error}
        if warm_records:
            cold, warm = records[-1], warm_records[0]
            comparable = (cold["prompt_tokens"], cold["output_limit"]) == (warm["prompt_tokens"], warm["output_limit"])
            count = warm.get("cached_prompt_tokens")
            confirmed = comparable and type(count) is int and count > 0
            warm_observation = {"status": "CACHE_REUSE_OBSERVED" if confirmed else "CACHE_REUSE_NOT_CONFIRMED",
                "cold": cold, "warm": warm,
                "ttft_ratio_cold_over_warm": cold["ttft_seconds"]/warm["ttft_seconds"]
                    if confirmed and warm["ttft_seconds"] > 0 else None,
                "scope": "one identical synthetic prompt in same in-memory slot; not a product benchmark"}
    return {"cache_reuse_experiment": warm_observation,
            "wddm_all_adapters_shared_before_mib": shared_start,
            "wddm_all_adapters_shared_after_mib": shared_after,
            "profile": profile, "layers_requested": layers, "kv": kv, "tuning": asdict(tuning),
            "cuda0_model_buffers_mib": buffers,
            "offloaded_layers_observed": observed, "offload_total_layers": offload["total"],
            "offload_complete": offload["complete"], "gpu_activity_observed": gpu_active,
            "inventory": inventory, "model_sha256": digest(model), "load_seconds": loaded,
            "records": records, "short_records": short_records, "resource_series": series,
            "sampled_system_ram_used_peak_mib": max(r["ram_total_mib"]-r["ram_available_mib"] for r in series),
            "sampled_system_commit_peak_mib": max(r["commit_used_mib"] for r in series),
            "sampled_device_vram_peak_mib": max((g["used_mib"] for g in samples_gpu), default=None),
            "sampled_gpu_temperature_peak_c": max((g["temperature_c"] for g in samples_gpu), default=None),
            "scope": "sampled system/device totals, not process-exclusive peaks; WDDM shared memory not attributed"}
