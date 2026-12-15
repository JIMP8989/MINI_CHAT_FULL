"""Shared bounded native log and resource evidence checks; never launch an engine."""
from __future__ import annotations

import json
import math
import re
import stat
from pathlib import Path

MAX_LOG_BYTES = 32 * 1024 * 1024
MAX_TELEMETRY_BYTES = 8 * 1024 * 1024


def clean_log_text(raw: str) -> str:
    return re.sub(r"\x1b\[[0-?]*[ -/]*[@-~]", "", raw)


def cuda_model_buffers(raw: str) -> list[float]:
    values = [float(v) for v in re.findall(
        r"\bCUDA0[ \t]+model buffer size[ \t]*=[ \t]*([0-9]+(?:\.[0-9]+)?)[ \t]+MiB\b",
        clean_log_text(raw))]
    return [v for v in values if math.isfinite(v) and v > 0]


def parse_offload_summary(raw: str, requested: int) -> dict:
    """Interpret the pinned llama.cpp total, not a request or buffer count."""
    counts = {(int(done), int(total)) for done, total in
              re.findall(r"(?m)^.*?offloaded[ \t]+(\d+)[ \t]*/[ \t]*(\d+)[ \t]+layers to GPU[ \t\r]*$", clean_log_text(raw))}
    if not counts and requested == 0:
        return {"observed": 0, "total": None, "complete": False}
    if len(counts) != 1:
        raise RuntimeError("GPU offload summary missing or contradictory")
    done, total = counts.pop()
    if not 1 <= total <= 513 or not 0 <= done <= total or done != requested:
        raise RuntimeError(f"GPU offload mismatch: requested {requested}, logged {done}/{total}")
    return {"observed": done, "total": total, "complete": done == total}



class StartupObservabilityError(RuntimeError):
    """Required GPU startup evidence is absent or inconsistent."""


def startup_gpu_evidence(raw: str, requested: int, expected_total: int | None = None) -> dict:
    """Require native layer and device buffer evidence before any GPU request."""
    try:
        offload = parse_offload_summary(raw, requested)
    except RuntimeError as exc:
        raise StartupObservabilityError(str(exc)) from exc
    if requested <= 0 or not offload["observed"]:
        raise StartupObservabilityError("positive GPU offload required")
    if expected_total is not None and offload["total"] != expected_total:
        raise StartupObservabilityError("offload total does not match audited GGUF")
    if not cuda_model_buffers(raw):
        raise StartupObservabilityError("positive CUDA0 model buffer missing")
    return offload


def bounded_bytes(path: Path, limit: int) -> bytes:
    if path.is_symlink() or not stat.S_ISREG(path.stat().st_mode):
        raise ValueError("regular evidence file required")
    with path.open("rb") as stream:
        raw = stream.read(limit + 1)
    if len(raw) > limit:
        raise ValueError("oversized evidence file")
    return raw


def read_log(path: Path) -> str:
    return bounded_bytes(path, MAX_LOG_BYTES).decode("utf-8", errors="replace")


def read_telemetry(path: Path) -> list[dict]:
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError("duplicate telemetry key")
            result[key] = value
        return result

    raw = bounded_bytes(path, MAX_TELEMETRY_BYTES)
    if not raw or not raw.endswith(b"\n"):
        raise ValueError("missing or incomplete telemetry")
    rows = []
    for line in raw.splitlines():
        if len(line) > 4096 or len(rows) >= 100000:
            raise ValueError("oversized telemetry row/series")
        row = json.loads(line, object_pairs_hook=unique,
                         parse_constant=lambda _: (_ for _ in ()).throw(ValueError("nonfinite telemetry")))
        if type(row) is not dict:
            raise ValueError("telemetry object required")
        rows.append(row)
    return rows


def reconcile(row: dict, raw: str, telemetry: list[dict], nvidia: dict | None) -> None:
    """Recompute the recorded corroboration; not signed provenance or PID attribution."""
    layers = row["layers_requested"]
    if type(layers) is not int or not 0 <= layers <= 128:
        raise ValueError("invalid requested layers")
    try:
        offload = parse_offload_summary(raw, layers)
    except RuntimeError as exc:
        raise ValueError(str(exc)) from exc
    if (offload["observed"] != row["offloaded_layers_observed"]
            or offload["total"] != row["offload_total_layers"]
            or offload["complete"] is not row["offload_complete"]):
        raise ValueError("native offload log disagrees with receipt")
    buffers = cuda_model_buffers(raw)
    if buffers != row["cuda0_model_buffers_mib"] or (layers and not buffers) or (not layers and buffers):
        raise ValueError("CUDA model buffers disagree with receipt")
    if telemetry != row["resource_series"] or not telemetry:
        raise ValueError("raw telemetry differs from receipt")
    stages = set()
    prior = -1.0
    gpu_samples = []
    active = False
    for sample in telemetry:
        elapsed = sample["elapsed_seconds"]
        if type(elapsed) not in (int, float) or not math.isfinite(elapsed) or elapsed < 0 or elapsed <= prior:
            raise ValueError("invalid telemetry chronology")
        prior = elapsed
        stage = sample["stage"]
        if stage not in {"load", "generation"}:
            raise ValueError("unexpected telemetry stage")
        stages.add(stage)
        ram, available, commit, reserve = (sample[k] for k in ("ram_total_mib", "ram_available_mib",
                                                               "commit_used_mib", "commit_available_mib"))
        if (any(type(v) is not int for v in (ram, available, commit, reserve))
                or not 1024 <= available <= ram or commit < 0 or reserve < 1024):
            raise ValueError("invalid or exhausted sampled memory reserve")
        gpu = sample.get("gpu")
        if gpu is None:
            if layers:
                raise ValueError("missing GPU telemetry")
            continue
        if (not isinstance(nvidia, dict)
                or any(gpu.get(k) != nvidia.get(k) for k in ("name", "compute_cap", "total_mib", "driver"))
                or gpu.get("name") != "NVIDIA GeForce GTX 1050" or gpu.get("compute_cap") != "6.1"):
            raise ValueError("GPU telemetry identity mismatch")
        total, used, free, util, temp = (gpu[k] for k in ("total_mib", "used_mib", "free_mib",
                                                         "util_percent", "temperature_c"))
        if (any(type(v) is not int for v in (total, used, free, util, temp))
                or not 3500 <= total <= 4400 or not 0 <= used <= total
                or not (256 if layers else 0) <= free <= total or not 0 <= util <= 100
                or not 0 <= temp < 80):
            raise ValueError("invalid GPU observation or exhausted reserve")
        gpu_samples.append(gpu)
        active |= stage == "generation" and util > 0
    if stages != {"load", "generation"} or (layers and not active):
        raise ValueError("missing load/generation or GPU activity")
    if active is not row["gpu_activity_observed"]:
        raise ValueError("device activity disagrees with receipt")
    peaks = {
        "sampled_system_ram_used_peak_mib": max(s["ram_total_mib"]-s["ram_available_mib"] for s in telemetry),
        "sampled_system_commit_peak_mib": max(s["commit_used_mib"] for s in telemetry),
        "sampled_device_vram_peak_mib": max((g["used_mib"] for g in gpu_samples), default=None),
        "sampled_gpu_temperature_peak_c": max((g["temperature_c"] for g in gpu_samples), default=None),
    }
    if any(row.get(k) != v for k, v in peaks.items()):
        raise ValueError("sampled peaks disagree with telemetry")
