"""Run the incremental neuro-symbolic checks from a clean canonical checkout.

This is NOT the commercial/physical certification. All neural models are
optional inputs but required to obtain coverage of their smoke contracts.
No downloads, profile changes, or access to personal databases.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--runtime-dir")
    p.add_argument("--embedding")
    p.add_argument("--embedding-sha256")
    p.add_argument("--reranker")
    p.add_argument("--reranker-sha256")
    p.add_argument("--nli-dir")
    p.add_argument("--nli-config-sha256")
    args = p.parse_args()
    out = args.out.resolve()
    if out.is_relative_to(ROOT):
        p.error("Use a new output directory outside the source checkout")
    out.mkdir(parents=True, exist_ok=False)
    report = {"scope": "INCREMENTAL_NOT_CERTIFICATION", "platform": platform.platform(),
              "commit": None, "steps": [], "physical": "NOT_RUN", "decision": "NO_GO"}

    def save():
        tmp = out / "report.tmp"
        tmp.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
        os.replace(tmp, out / "report.json")

    def step(name, cmd, timeout=600, blocked_code=None):
        item = {"name": name, "status": "RUNNING", "elapsed_seconds": 0}
        report["steps"].append(item)
        save()
        start = time.monotonic()
        path = out / (name + ".log")
        try:
            with path.open("xb") as stream:
                completed = subprocess.run(cmd, cwd=ROOT, stdout=stream,
                                           stderr=subprocess.STDOUT, timeout=timeout, check=False)
            item["exit"] = completed.returncode
            item["status"] = ("PASS" if completed.returncode == 0 else
                              "BLOCKED" if completed.returncode == blocked_code else "FAIL")
        except FileNotFoundError:
            item.update(status="BLOCKED", reason="Executable unavailable")
        except OSError as exc:
            item.update(status="FAIL", reason=type(exc).__name__)
        except subprocess.TimeoutExpired:
            item.update(status="FAIL", reason="Deadline exceeded")
        finally:
            item["elapsed_seconds"] = round(time.monotonic() - start, 3)
            if path.exists():
                item["log"] = path.name
                item["log_sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
            save()

    save()
    try:
        report["commit"] = subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True, timeout=10,
            stderr=subprocess.DEVNULL).strip()
        dirty = subprocess.check_output(
            ["git", "status", "--porcelain"], cwd=ROOT, text=True, timeout=10)
        if dirty.strip():
            raise ValueError("Checkout not clean")
    except (OSError, subprocess.SubprocessError, ValueError) as exc:
        report["steps"].append({"name": "source", "status": "BLOCKED", "reason": str(exc)})
        save()
        return 2
    report["steps"].append({"name": "source", "status": "PASS"})
    save()
    step("python", [sys.executable, "-m", "unittest", "discover", "-s", "tests"], 600)
    step("frontend", ["node", "--test", "tests/test_ux_simulation.cjs"], 180)
    step("rust", ["cargo", "test", "--locked", "--manifest-path", "src-tauri/Cargo.toml"], 1800)
    tool = [sys.executable, "tools/memory_neural_contract.py"]
    for mode, values in (
        ("embedding", [("--runtime-dir", args.runtime_dir), ("--model", args.embedding),
                       ("--model-sha256", args.embedding_sha256)]),
        ("reranker", [("--runtime-dir", args.runtime_dir), ("--model", args.reranker),
                       ("--model-sha256", args.reranker_sha256)]),
        ("nli", [("--nli-dir", args.nli_dir), ("--config-sha256", args.nli_config_sha256)])):
        flags = [v for pair in values if pair[1] for v in pair]
        step(mode, tool + [mode, "--isolated-lab"] + flags, 360, blocked_code=2)
    report["decision"] = "NO_GO"  # other E2E, quality and physical gates remain mandatory
    save()
    print(out / "report.json")
    return 1 if any(s["status"] == "FAIL" for s in report["steps"]) else (
        2 if any(s["status"] != "PASS" for s in report["steps"]) else 0)


if __name__ == "__main__":
    raise SystemExit(main())
