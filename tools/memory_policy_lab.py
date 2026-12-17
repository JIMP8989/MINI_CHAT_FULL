#!/usr/bin/env python3
"""Shadow policy evaluation; synthetic, actual GGUF if ports provided. No product DB.

The native adapter must expose shadow_lookup via JSON lines. This harness tests
candidate selection, not generated answer correctness. No model/gate activation.
"""
import argparse
import hashlib
import json
import subprocess
from pathlib import Path
from memory_answerability_lab import FIXTURES, embed, judge

def frozen(name):
    p=FIXTURES/name
    b=p.read_bytes()
    h=hashlib.sha256(b).hexdigest()
    if h!=p.with_suffix(".sha256").read_text(encoding="ascii").strip():
        raise ValueError("fixture hash mismatch")
    return json.loads(b),h

def metrics(rows,key):
    pos=[r for r in rows if r["expected"]]
    neg=[r for r in rows if not r["expected"]]
    if not pos or not neg:raise ValueError("both query classes required")
    ids=lambda r:r[key]
    tp=sum(bool(set(ids(r))&set(r["expected"])) for r in pos)
    tn=sum(not ids(r) for r in neg)
    fr=sum(not ids(r) for r in pos)
    return {"recall":tp/len(pos),"abstention":tn/len(neg),"false_abstention":fr/len(pos),
            "positive":len(pos),"negative":len(neg),"hits":tp,"rejected":tn,
            "unsupported_ids":sum(len(set(ids(r))-set(r["expected"])) for r in rows)}

def run(adapter,embed_port,chat_port,out):
    fixture,digest=frozen("memory_policy_shadow_v1.json")
    rows=[]
    with subprocess.Popen([adapter],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,encoding="utf-8") as p:
        def lookup(query,notes):
            p.stdin.write(json.dumps({"op":"lookup","source":query,"notes":notes,"enabled":True},ensure_ascii=False)+"\n")
            p.stdin.flush()
            reply=json.loads(p.stdout.readline())
            if "error" in reply:raise RuntimeError(reply["error"])
            return reply["result"]
        for group in fixture["groups"]:
            notes=[(n["id"],n["text"]) for n in group["notes"]]
            by_id=dict(notes)
            vecs=embed(embed_port,[t for _,t in notes],"passage: ") if embed_port else None
            qvecs=embed(embed_port,[c["query"] for c in group["cases"]],"query: ") if embed_port else None
            for i,c in enumerate(group["cases"]):
                proof=lookup(c["query"],notes)
                if not set(proof["ids"])<=set(by_id):raise ValueError("unknown proof ID")
                row={"id":c["id"],"group":group["id"],"expected":c["expected"],"status":proof["status"],"proof":proof["ids"]}
                if vecs:
                    q=qvecs[i]
                    raw=[n[0] for _,n in sorted(zip([sum(a*b for a,b in zip(q,v)) for v in vecs],notes),key=lambda x:(-x[0],x[1][0]))[:3]]
                    row["raw_top3"]=raw
                    if chat_port:
                        for mode,ids in (("raw_reader",raw),("policy_reader",proof["ids"][:3])):
                            if not ids:
                                row[mode]=[];row[mode+"_status"]="not_called";continue
                            ans=judge(chat_port,c["query"],[by_id[x] for x in ids])
                            row[mode]=[ids[ans["id"]-1]] if ans["status"]=="literal" else []
                            row[mode+"_status"]=ans["status"]
                rows.append(row)
            print(group["id"],flush=True)
        # Old broad/open retrieval fixtures are regression tests, not holdouts.
        coverage={}
        for name in ("memory_eval_holdout_v3.json","memory_eval_holdout_v4.json"):
            d,h=frozen(name);notes=[(n["id"],n["text"]) for n in d["memories"]]
            rr=[]
            for c in d["cases"]:
                proof=lookup(c["query"],notes)
                rr.append({"expected":[c["expected"]] if c["expected"] is not None else [],"proof":proof["ids"],"status":proof["status"]})
            coverage[name]={"sha256":h,"metrics":metrics(rr,"proof"),"recognized":sum(r["status"]!="unsupported" for r in rr)}
        p.stdin.close()
        if p.wait(timeout=10):raise RuntimeError("native adapter failed")
    model_keys=["proof"]+(["raw_top3"] if embed_port else [])+(["raw_reader","policy_reader"] if chat_port else [])
    results={k:metrics(rows,k) for k in model_keys}
    report={"scope":"synthetic evidence-selection diagnostic, no production retrieval/answers; exact closed grammar and open/third-party negatives; no acceptance",
            "fixture_sha256":digest,"metrics":results,"broader_regression":coverage,"rows":rows}
    Path(out).write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(results),flush=True)

if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--adapter",required=True);ap.add_argument("--embed-port",type=int)
    ap.add_argument("--chat-port",type=int);ap.add_argument("--out",required=True)
    a=ap.parse_args()
    if a.chat_port and not a.embed_port:ap.error("chat requires real embeddings")
    run(a.adapter,a.embed_port,a.chat_port,a.out)
