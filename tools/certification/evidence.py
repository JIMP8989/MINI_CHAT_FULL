"""Strict, run-bound evidence. Hashes establish consistency, not authenticity."""
from __future__ import annotations

import hashlib
import json
import math
import re
from datetime import datetime, timezone
from pathlib import Path

PHASES = ("preflight", "build_cuda", "calibrate", "benchmark",
          "recovery", "offline", "rollback", "quality")
REQUIRED = {
    "preflight": {"source", "lab_account", "hardware", "inputs", "resources"},
    "build_cuda": {"runtime_inventory", "sm61_static", "build_provenance"},
    "calibrate": {"context_8192", "positive_offload", "sampled_resources"},
    "benchmark": {"cpu_repetitions", "gpu_repetitions", "comparable_profiles"},
    "recovery": {"desktop_e2e", "restart", "clean_owned_exit", "crash_owned_exit", "engine_crash_reload"},
    "offline": {"network_isolated", "verified_extraction", "real_generation"},
    "rollback": {"distinct_packages", "rejected_candidate", "previous_inference",
                 "structural_history", "sqlite_integrity"},
    "quality": {"locked_build", "dependency_audit", "sbom"},
}
REQUIRED_ARTIFACTS = {
    "preflight": {"preflight-observed.json"},
    "build_cuda": {"build-observed.json"},
    "calibrate": {"calibrate-observed.json"},
    "benchmark": {"benchmark-observed.json", "benchmark-cpu.log", "benchmark-gpu.log"},
    "recovery": {"recovery-observed.json", "desktop-e2e.json"},
    "offline": {"offline-observed.json"},
    "rollback": {"rollback-observed.json"},
    "quality": {"quality-observed.json", "sbom.cdx.json", "locked-build.log", "cargo-deny.log"},
}
STATES = {"PASS", "FAIL", "BLOCKED", "NOT_RUN", "NOT_APPLICABLE"}
SHA = re.compile(r"[0-9a-f]{64}")
REV = re.compile(r"(?:[0-9a-f]{40}|[0-9a-f]{64})")


def utc() -> str:
    return datetime.now(timezone.utc).isoformat()


def plain_path(value, *, missing_leaf=False) -> Path:
    """Check the original path before any resolution; reject symlinks and Win32 reparse points.

    Only a new output leaf may be absent. The parent chain must already exist.
    This is a point-in-time guard, not protection against concurrent filesystem changes.
    """
    path = Path(value)
    if ".." in path.parts:
        raise ValueError("parent traversal not admitted")
    path = path.absolute()
    for part in (*reversed(path.parents), path):
        try:
            info = part.lstat()
        except FileNotFoundError:
            if missing_leaf and part == path:
                continue
            raise
        if part.is_symlink() or getattr(info, "st_file_attributes", 0) & 0x400:
            raise ValueError("redirected path not admitted: " + part.name)
    return path


def digest(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def read_json(path: Path, limit: int = 8 * 1024 * 1024) -> dict:
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError("duplicate JSON key")
            result[key] = value
        return result

    with path.open("rb") as stream:
        raw = stream.read(limit + 1)
    if len(raw) > limit:
        raise ValueError("oversized evidence")
    value = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=unique,
                       parse_constant=lambda _: (_ for _ in ()).throw(ValueError("nonfinite JSON")))
    if not isinstance(value, dict):
        raise ValueError("JSON object required")
    return value


def write_new(path: Path, value: dict) -> None:
    # Never replace earlier evidence, even on a failed or interrupted run.
    with path.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2, allow_nan=False)
        stream.write("\n")


def check(check_id: str, status: str, detail=None) -> dict:
    if status not in STATES:
        raise ValueError("unknown state")
    return {"id": check_id, "status": status, "detail": detail}


def overall(checks: list[dict]) -> str:
    states = {c["status"] for c in checks}
    if not checks or "BLOCKED" in states or "NOT_RUN" in states or "NOT_APPLICABLE" in states:
        return "FAIL" if "FAIL" in states else "BLOCKED"
    return "PASS" if states == {"PASS"} else "FAIL"


def receipt(identity: dict, phase: str, checks: list[dict], artifacts: dict) -> dict:
    if phase not in REQUIRED:
        raise ValueError("unknown phase")
    return {"schema_version": 1, "campaign_id": "MCF-CLOSE-003",
            "identity": identity, "phase": phase, "timestamp": utc(),
            "checks": checks, "artifacts": artifacts, "overall": overall(checks)}


def validate_identity(identity: dict) -> None:
    if (not isinstance(identity, dict)
            or not re.fullmatch(r"[0-9a-f]{32}", str(identity.get("run_id", "")))
            or not REV.fullmatch(str(identity.get("git_head", "")))
            or identity.get("branch") != "main"
            or identity.get("profile") not in {"PhysicalCPU", "PhysicalFull"}
            or not SHA.fullmatch(str(identity.get("request_sha256", "")))
            or not SHA.fullmatch(str(identity.get("lab_account_sha256", "")))
            or not SHA.fullmatch(str(identity.get("candidate_sha256", "")))
            or not SHA.fullmatch(str(identity.get("model_sha256", "")))
            or not REV.fullmatch(str(identity.get("runtime_revision", "")))):
        raise ValueError("invalid or incomplete run identity")


def validate_receipt(value: dict, identity: dict, phase: str, root: Path) -> None:
    validate_identity(identity)
    if (value.get("schema_version") != 1 or value.get("campaign_id") != "MCF-CLOSE-003"
            or value.get("identity") != identity or value.get("phase") != phase):
        raise ValueError("receipt identity mismatch")
    try:
        date = datetime.fromisoformat(value["timestamp"])
        if date.tzinfo is None or date > datetime.now(timezone.utc):
            raise ValueError("invalid evidence timestamp")
    except (KeyError, TypeError, ValueError) as exc:
        raise ValueError("invalid evidence timestamp") from exc
    checks = value.get("checks")
    if not isinstance(checks, list) or any(not isinstance(c, dict) or
            c.get("status") not in STATES or not isinstance(c.get("id"), str) for c in checks):
        raise ValueError("invalid checks")
    ids = [c["id"] for c in checks]
    if len(ids) != len(set(ids)) or set(ids) != REQUIRED[phase]:
        raise ValueError("missing, duplicate or unexpected required checks")
    if value.get("overall") != overall(checks) or overall(checks) != "PASS":
        raise ValueError("phase not PASS")
    artifacts = value.get("artifacts")
    if not isinstance(artifacts, dict) or not REQUIRED_ARTIFACTS[phase] <= set(artifacts):
        raise ValueError("missing required evidence artifacts")
    for name, sha in artifacts.items():
        relative = Path(name)
        path = root / relative
        if (relative.is_absolute() or ".." in relative.parts or not SHA.fullmatch(str(sha))
                or not path.is_file()
                or not plain_path(path).is_relative_to(plain_path(root)) or digest(path) != sha):
            raise ValueError("evidence artifact mismatch: " + name)


def validate_probe(row: dict, *, near_limit: bool = True) -> None:
    if row.get("contract") != "PASS" or row.get("context") != 8192 or row.get("slots") != 1:
        raise ValueError("invalid inference context")
    prompt, output, usage = row.get("prompt_tokens"), row.get("output_limit"), row.get("usage")
    if (type(prompt) is not int or type(output) is not int or not isinstance(usage, dict)
            or not 1 <= output <= 256 or not 1 <= prompt <= 8192
            or prompt + output + 32 > 8192 or (near_limit and prompt < 8192 - 32 - output - 128)
            or usage.get("prompt_tokens") != prompt
            or type(usage.get("completion_tokens")) is not int
            or not 1 <= usage["completion_tokens"] <= output
            or row.get("finish_reason") not in {"length", "stop"}):
        raise ValueError("invalid inference usage or near-limit budget")
    for field in ("ttft_seconds", "elapsed_seconds", "end_to_end_tokens_per_second"):
        v = row.get(field)
        if type(v) not in (int, float) or not math.isfinite(v) or v <= 0:
            raise ValueError("invalid measurement: " + field)
    if row["ttft_seconds"] > row["elapsed_seconds"]:
        raise ValueError("invalid timing order")
    expected_rate = usage["completion_tokens"] / row["elapsed_seconds"]
    if not math.isclose(row["end_to_end_tokens_per_second"], expected_rate, rel_tol=1e-6):
        raise ValueError("end-to-end rate inconsistent with tokens and wall time")


def validate_gpu_observation(row: dict) -> None:
    """Corroboration, not process-exclusive attribution: counts, buffer and device activity."""
    requested, observed, total = (row.get(k) for k in
        ("layers_requested", "offloaded_layers_observed", "offload_total_layers"))
    buffers = row.get("cuda0_model_buffers_mib")
    if (any(type(n) is not int for n in (requested, observed, total))
            or not 1 <= requested == observed <= total <= 513 or requested > 128
            or row.get("offload_complete") is not (observed == total)
            or row.get("gpu_activity_observed") is not True
            or not isinstance(buffers, list) or not buffers
            or any(type(v) not in (int, float) or not math.isfinite(v) or v <= 0 for v in buffers)):
        raise ValueError("inconsistent or incomplete GPU corroboration")
