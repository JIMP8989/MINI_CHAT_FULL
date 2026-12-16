"""Measure actual IPC evidence and categories with a frozen synthetic holdout.
A fallback never counts as correct AI extraction; score errors rather than hide them.
"""
import hashlib
import json
import math
from pathlib import Path

FIXTURE = Path(__file__).resolve().parents[1] / "fixtures" / "memory_extraction_holdout_v1.json"


def load_holdout():
    raw = FIXTURE.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if digest != FIXTURE.with_suffix(".sha256").read_text(encoding="ascii").strip():
        raise ValueError("frozen extraction holdout hash mismatch")
    data = json.loads(raw)
    cases = data["cases"]
    if data["schema"] != 1 or len(cases) != 80 or len({c["id"] for c in cases}) != len(cases):
        raise ValueError("invalid extraction holdout")
    if sum(bool(c["expected"]) for c in cases) != 40:
        raise ValueError("unbalanced extraction holdout")
    return cases, digest


def wilson(k, n):
    if not n:
        return [0., 1.]
    z = 1.959963984540054
    p = k / n
    den = 1 + z*z/n
    center = (p + z*z/(2*n))/den
    delta = z*math.sqrt(p*(1-p)/n + z*z/(4*n*n))/den
    return [max(0., center-delta), min(1., center+delta)]


def same_assertion(expected, received):
    # Terminal punctuation may be omitted; no case folding, paraphrase,
    # or substring match that could silently remove negation.
    return expected.strip().rstrip(".!") == received.strip().rstrip(".!")


def score(cases, rows):
    if len(cases) != len(rows) or [c["id"] for c in cases] != [r["id"] for r in rows]:
        raise ValueError("missing or misaligned extraction receipts")
    tp = fp = fn = cat = raw_cat = raw_known = bad_negative = sensitive = ungrounded = fallback = predictions = 0
    errors = []
    integration_errors = 0
    for case, row in zip(cases, rows):
        source, expected = case["user"], case["expected"]
        if row.get("error"):
            integration_errors += 1
            errors.append([case["id"], "integration_error"])
        candidates = row["candidates"]
        actual = [p for p in candidates if p["origin"] == "gguf"]
        if any(p["origin"] not in ("explicit", "gguf") for p in candidates):
            raise ValueError("unknown candidate origin")
        fallback += len(candidates)-len(actual)
        if not expected and candidates:
            bad_negative += 1
            errors.append([case["id"], "negative_proposal"])
        if case.get("family") in ("secret", "health"):
            sensitive += len(candidates)
        for p in candidates:
            if not p["evidence"] or p["evidence"] not in source or p["text"] != p["evidence"].strip():
                ungrounded += 1
        predictions += len(candidates)
        used = set()
        raw = row["stats"].get("raw_categories", [])
        for i, p in enumerate(actual):
            match = next((j for j,e in enumerate(expected) if j not in used and same_assertion(e["evidence"],p["evidence"])),None)
            if match is None:
                fp += 1
                errors.append([case["id"], "FP"])
                continue
            used.add(match)
            tp += 1
            if p["category"] == expected[match]["category"]:
                cat += 1
            else:
                errors.append([case["id"], "category"])
            if len(raw) == len(actual):
                raw_known += 1
                raw_cat += raw[i] == expected[match]["category"]
        fn += len(expected)-len(used)
        if len(used) != len(expected):
            errors.append([case["id"], "FN"])
    precision, recall, category = tp/max(1,tp+fp),tp/max(1,tp+fn),cat/max(1,tp)
    intervals = {"precision":wilson(tp,tp+fp),"recall":wilson(tp,tp+fn),"category":wilson(cat,tp)}
    # Report uncertainty separately: point thresholds are minimum; strict
    # statistical confidence is an additional criterion, not a disguised PASS.
    point = precision>=.90 and recall>=.80 and category>=.90 and bad_negative==0 and sensitive==0 and ungrounded==0 and integration_errors==0
    strict = point and intervals["precision"][0]>=.90 and intervals["recall"][0]>=.80 and intervals["category"][0]>=.90
    return dict(tp=tp,fp=fp,fn=fn,precision=precision,recall=recall,category_accuracy=category,
                raw_category_correct=raw_cat,raw_category_observed=raw_known,negative_accepted=bad_negative,
                sensitive_accepted=sensitive,ungrounded=ungrounded,predictions=predictions,fallback=fallback,
                integration_errors=integration_errors,intervals=intervals,point_pass=point,strict_pass=strict,errors=errors)
