#!/usr/bin/env python3
"""Small regression probe: actual 3B GGUF evidence reader on observed v4.
Fixed 12 groups chosen by SHA-256 of IDs, first positive paraphrase and first
near negative, top-5 raw E5 candidates from the verified score archive.
Not a blind quality gate; never activates any model or changes thresholds.
"""
import argparse,hashlib,json
from pathlib import Path
from memory_verifier_train import read
from memory_policy_lab import frozen,metrics
from memory_answerability_lab import judge

def selected(fixture):
    groups=sorted({c["group"] for c in fixture["cases"]},key=lambda g:(hashlib.sha256(g.encode()).hexdigest(),g))[:12]
    indices=[]
    for group in groups:
        for family in ("paraphrase","no_hit_near"):
            indices.append(next(i for i,c in enumerate(fixture["cases"]) if c["group"]==group and c["family"]==family))
    return indices

def run(scores,port,out):
    d=read(scores,("memory_eval_holdout_v4.json",));f,h=frozen(d["fixture"])
    by_id={n["id"]:n["text"] for n in f["memories"]}
    rows=[]
    for i in selected(f):
        case=f["cases"][i];ids=[c["id"] for c in d["rows"][i]["candidates"][:5]]
        ans=judge(port,case["query"],[by_id[id] for id in ids])
        row={"case":i,"group":case["group"],"expected":[case["expected"]] if case["expected"] is not None else [],
             "top5":ids,"reader":[ids[ans["id"]-1]] if ans["status"]=="literal" else [],"reader_status":ans["status"]}
        rows.append(row);print(len(rows),"/",24,flush=True)
    report={"scope":"observed v4, deterministic 24-case subset, actual GGUF evidence selection only; no acceptance",
            "fixture_sha256":h,"input_sha256":hashlib.sha256(Path(scores).read_bytes()).hexdigest(),
            "metrics":{"reader":metrics(rows,"reader"),"top5":metrics(rows,"top5")},"rows":rows}
    Path(out).write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(report["metrics"])
if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--scores",required=True);ap.add_argument("--port",type=int,required=True);ap.add_argument("--out",required=True)
    a=ap.parse_args();run(a.scores,a.port,a.out)
