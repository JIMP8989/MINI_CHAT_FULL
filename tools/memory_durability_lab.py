#!/usr/bin/env python3
"""Focal actual GGUF regression, Rust admission/parser via stdin adapter.
Not Tauri IPC, not product DB, not Windows or physical certification.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path
from memory_answerability_lab import post
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tests/e2e"))
from memory_quality import load_holdout,load_durability_focus,score

def run(adapter,port,fixture,out):
    cases,digest=load_durability_focus() if fixture=="focus" else load_holdout(5)
    rows=[]
    with subprocess.Popen([adapter],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,encoding="utf-8") as proc:
        def req(op,source="",raw=""):
            proc.stdin.write(json.dumps({"op":op,"source":source,"raw":raw},ensure_ascii=False)+"\n");proc.stdin.flush()
            result=json.loads(proc.stdout.readline())
            if "error" in result:raise ValueError(result["error"])
            return result["result"]
        cfg=req("config")
        for c in cases:
            row={"id":c["id"],"candidates":[],"stats":{"raw_categories":[]}}
            try:
                sources=req("sources",c["user"])
                for source in sources:
                    b={"messages":[{"role":"system","content":cfg["system"]},{"role":"user","content":json.dumps({"user_message":source},ensure_ascii=False,separators=(",",":"))}],
                       "response_format":{"type":"json_schema","json_schema":{"name":"memory_proposal","schema":cfg["schema"],"strict":True}},
                       "temperature":0,"max_tokens":cfg["tokens"],"stream":False,"cache_prompt":False,
                       "chat_template_kwargs":{"enable_thinking":False},"reasoning_effort":"none"}
                    result=post(port,"/v1/chat/completions",b)["choices"][0]
                    if result["finish_reason"]!="stop":raise ValueError("truncated model response")
                    r=req("parse",source,result["message"]["content"])
                    for p,cat in zip(r["proposals"],r["stats"]["raw_categories"]):
                        if any(q["text"].lower()==p["text"].lower() for q in row["candidates"]):continue
                        row["candidates"].append(dict(p,origin="gguf"));row["stats"]["raw_categories"].append(cat)
                if not row["candidates"] and len(sources)==1 and sources[0]==c["user"].strip():
                    fallback=req("fallback",c["user"])
                    if fallback:row["candidates"].append(dict(fallback,origin="explicit"))
                if len(row["candidates"])>3:raise ValueError("too many facts")
            except Exception as e:
                # Do not turn transport/parser errors into negative rejections.
                row["error"]=str(e);row["candidates"]=[]
            rows.append(row)
        proc.stdin.close()
        if proc.wait(timeout=10):raise RuntimeError("adapter failed")
    m=score(cases,rows)
    result={"scope":"focal Rust + actual GGUF, no native IPC/Windows accreditation","fixture_sha256":digest,"metrics":m,"rows":rows}
    Path(out).write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(m,ensure_ascii=False))
    return 0 if m["point_pass" if fixture=="focus" else "strict_pass"] and m["fallback"]==0 else 2

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--adapter",required=True);p.add_argument("--port",type=int,required=True)
    p.add_argument("--fixture",choices=("v5","focus"),required=True);p.add_argument("--out",required=True)
    a=p.parse_args();raise SystemExit(run(a.adapter,a.port,a.fixture,a.out))
