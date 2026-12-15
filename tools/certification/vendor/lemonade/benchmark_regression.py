# Extracted from Lemonade .github/scripts/validate_backend_bench.py
# Apache-2.0; Copyright 2026 Lemonade Community. See LICENSE.
# Only pure comparison functions; the upstream downloader/installer is excluded.
from __future__ import annotations

THRESHOLDS = {
    "tps_warn": -0.05,
    "tps_critical": -0.15,
    "ttft_warn": +0.10,
}


def bench_models(data: dict, model: str | None = None) -> list[dict]:
    """Return matching model entries, including the legacy flat format."""
    entries = data.get("models")
    if isinstance(entries, list):
        return [me for me in entries if model is None or me.get("model") == model]
    return [data] if model is None or data.get("model", model) == model else []


def check_regression(
    current: dict, previous: dict, fork_id: str, model: str
) -> list[dict]:
    alerts = []

    def by_backend_scenario(data):
        out = {}
        for me in bench_models(data, model):
            for r in me.get("results", []):
                for sc in r.get("scenarios", []):
                    key = (
                        r.get("recipe"),
                        r["backend"],
                        r.get("ctx_size"),
                        r.get("backend_args", ""),
                        sc["name"],
                    )
                    out[key] = (me.get("metrics_version"), sc)
        return out

    def metric_means(current_scenario, previous_scenario, metric):
        curr = current_scenario.get(metric)
        prev = previous_scenario.get(metric)
        if not isinstance(curr, dict) or not isinstance(prev, dict):
            return None
        method = curr.get("method")
        if not isinstance(method, str) or not method or method == "mixed":
            return None
        if method != prev.get("method"):
            return None
        means = (curr.get("mean"), prev.get("mean"))
        if not all(
            type(mean) in (int, float) and 0 < mean < float("inf") for mean in means
        ):
            return None
        return means

    curr_scenarios = by_backend_scenario(current)
    prev_scenarios = by_backend_scenario(previous)
    for key, (curr_version, curr_sc) in curr_scenarios.items():
        if key not in prev_scenarios:
            continue
        prev_version, prev_sc = prev_scenarios[key]
        if (
            type(curr_version) is not int
            or type(prev_version) is not int
            or curr_version != prev_version
        ):
            continue
        sc_name = key[-1]
        if tps := metric_means(curr_sc, prev_sc, "tps"):
            curr_tps, prev_tps = tps
            delta = (curr_tps - prev_tps) / prev_tps
            sev = (
                "CRITICAL"
                if delta <= THRESHOLDS["tps_critical"]
                else "WARN" if delta <= THRESHOLDS["tps_warn"] else None
            )
            if sev:
                alerts.append(
                    {
                        "severity": sev,
                        "fork_id": fork_id,
                        "model": model,
                        "scenario": sc_name,
                        "metric": "tps",
                        "delta_pct": round(delta * 100, 2),
                        "prev": round(prev_tps, 2),
                        "curr": round(curr_tps, 2),
                    }
                )
        if ttft := metric_means(curr_sc, prev_sc, "ttft_ms"):
            curr_ttft, prev_ttft = ttft
            delta = (curr_ttft - prev_ttft) / prev_ttft
            if delta >= THRESHOLDS["ttft_warn"]:
                alerts.append(
                    {
                        "severity": "WARN",
                        "fork_id": fork_id,
                        "model": model,
                        "scenario": sc_name,
                        "metric": "ttft_ms",
                        "delta_pct": round(delta * 100, 2),
                        "prev": round(prev_ttft, 2),
                        "curr": round(curr_ttft, 2),
                    }
                )
    return alerts


