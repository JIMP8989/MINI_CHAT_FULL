#!/usr/bin/env python3
"""Exact operating-point audit of frozen MEM-011 pair scores.
No threshold selected here may be deployed: evaluation splits are already observed.
"""
import argparse
import json
import math
from pathlib import Path
from memory_verifier_train import read, predict, metrics, auroc, EVAL, TRAIN

def auc_point_lower_bound(tpr,fpr):
    """Any monotonic ROC through (FPR,TPR) has area >= TPR*(1-FPR).
    Linear interpolation through that point gives a different, not necessary,
    trapezoid value. An AUC above the bound is not a sufficient condition.
    """
    if not all(math.isfinite(x) and 0<=x<=1 for x in (tpr,fpr)):
        raise ValueError("invalid ROC rates")
    return tpr*(1-fpr)

def audit(rows):
    if not rows or not all(r["candidates"] for r in rows):
        raise ValueError("expected complete per-query top-10 score archive")
    scores=[s for r in rows for _,s in r["candidates"]]
    if any(not math.isfinite(s) or not 0<=s<=1 for s in scores):
        raise ValueError("invalid probability")
    # All thresholds unique, grouped ties are never split.
    thresholds=sorted(set(scores))+[math.nextafter(max(scores),math.inf)]
    points=[(t,metrics(rows,t)) for t in thresholds]
    def best(items,key):
        return None if not items else max(items,key=lambda pair:key(pair[1]))[1]
    safe=[p for p in points if p[1]["abstention"]>=.80]
    low_far=[p for p in points if p[1]["false_abstention"]<=.05]
    feasible=[p for p in safe if p[1]["recall10"]>=.75 and p[1]["false_abstention"]<=.05]
    joint_two=[p for p in safe if p[1]["recall10"]>=.75]
    return {"thresholds_examined":len(points),"auroc":auroc(rows),
            "recall_ceiling":points[0][1]["ceiling"],
            "monotone_roc_necessary_auc_bound_recall_abstention":auc_point_lower_bound(.75,.20),
            "monotone_roc_necessary_auc_bound_far_abstention":auc_point_lower_bound(.95,.20),
            "points_recall_abstention":len(joint_two),"points_all_three":len(feasible),
            "best_recall_at_required_abstention":best(safe,lambda m:(m["recall10"],-m["false_abstention"],m["abstention"])),
            "best_abstention_at_far_budget":best(low_far,lambda m:(m["abstention"],m["recall10"])),
            "scope":"retrospective oracle operating-point audit; no threshold selection or honest prospective performance estimate"}

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--model",required=True);ap.add_argument("--scores",nargs="+",required=True);ap.add_argument("--out",required=True)
    a=ap.parse_args()
    model=json.loads(Path(a.model).read_text(encoding="utf-8"))
    out={}
    for p in a.scores:
        d=read(p,TRAIN+EVAL)
        out[d["fixture"]]={k:audit(predict(v["model"],d["rows"])) for k,v in model["variants"].items()}
    Path(a.out).write_text(json.dumps(out,indent=2,allow_nan=False)+"\n",encoding="utf-8")
    print(json.dumps({d:{k:(v["points_all_three"],v["best_recall_at_required_abstention"]["recall10"]) for k,v in vs.items()} for d,vs in out.items()}))
if __name__=="__main__":main()
