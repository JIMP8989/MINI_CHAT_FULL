#!/usr/bin/env python3
"""MEM-011 candidate-level sufficiency lab, stdlib only, no production access.

Training sources are previously observed synthetic fixtures. v3 is regression,
v4 is prospective only until first scoring. Entire-corpus folds (disjoint notes),
never random rows. No fitted model is activated by this tool.
"""
import argparse
import hashlib
import json
import math
import re
import unicodedata
from pathlib import Path

from memory_answerability_lab import FIXTURES, embed, rerank

TRAIN = ("memory_eval_dev_v9.json","memory_eval_holdout_v1.json","memory_eval_holdout_v2.json")
EVAL = ("memory_eval_holdout_v3.json","memory_eval_holdout_v4.json")
FEATURES = ("rerank","cos","gap","rank","overlap","memory_overlap","number_match","number_present",
            "entity_match","family_mismatch","slot_overlap","slot_mismatch","attribute_missing","statement")
STOP=set("el la los las un una de del al en a y o que se es son mi mis tu tus su sus me por para con como cual cuales cuanto cuanta cuantos cuantas quien donde cuando the a an of in on at to is are my your his her do does did what which who where when how many much and or for with".split())
# Attribute cues are intentionally general; these are not fixture answers.
SLOTS={
 "manufacturer": "marca fabricante brand manufacturer",
 "amount":"cuanto cuanta cuantos cuantas how much many cantidad count numero number",
 "cost":"cuesta coste costo precio cobro pago cost price expensive salary sueldo salario",
 "date":"cuando fecha año anos years year date when antiguedad",
 "duration":"duracion tiempo dura duration long tiempo horas minutos hours minutes",
 "dimension":"ancho alto largo longitud diametro capacidad medida tamano talla width height depth length diameter capacity size",
 "weight":"peso pesa weigh weight",
 "material":"material hecho hecha fibra compuesto made composition",
 "location":"donde lugar ubicacion situacion where location place",
 "language":"idioma lengua language",
 "color":"color tono shade colour",
 "name":"nombre llama name called",
 "method":"como mecanismo metodo proceso algoritmo how method mechanism",
 "format":"formato extension format file tipo",
 "role":"profesion empleo occupation trabajo job role",
 "kin":"hermano hermana madre padre abuelo abuela primo prima tio tia sister brother mother father grandmother grandfather aunt uncle cousin",
}
SLOT_WORDS={k:set(v.split()) for k,v in SLOTS.items()}
# Only explicit high-specificity missing attributes used as a feature, never as a veto.
SPECIFIC=("manufacturer","cost","date","duration","dimension","weight","language","color","name")
def words(s):
    return re.findall(r"[^\W_]+", "".join(c for c in unicodedata.normalize("NFD",s.lower()) if not unicodedata.combining(c)))
def content(s):
    return {w[:6] for w in words(s) if w not in STOP and len(w)>1}
def slot_set(s):
    w=set(words(s))
    return {k for k,v in SLOT_WORDS.items() if w&v}
def sig(z):
    return 1/(1+math.exp(-z)) if z>=0 else math.exp(z)/(1+math.exp(z))
def features(q,m,rank,cos,gap,rerank_score):
    a,b=content(q),content(m)
    qa,ma=slot_set(q),slot_set(m)
    qn,mn=set(re.findall(r"\d+",q)),set(re.findall(r"\d+",m))
    qe={w.casefold() for w in re.findall(r"\b[A-ZÁÉÍÓÚÑ][\w-]+",q)[1:]}
    me={w.casefold() for w in re.findall(r"\b[A-ZÁÉÍÓÚÑ][\w-]+",m)}
    kin_q=set(words(q))&SLOT_WORDS["kin"]
    kin_m=set(words(m))&SLOT_WORDS["kin"]
    return [sig(rerank_score),cos,gap,1/rank,len(a&b)/max(1,len(a)),len(a&b)/max(1,len(b)),
            float(bool(qn) and qn<=mn),float(bool(mn)),float(bool(qe) and qe<=me),
            float(bool(kin_q) and not bool(kin_q&kin_m)),float(bool(qa&ma)),
            float(bool(qa) and bool(ma) and not bool(qa&ma)),
            float(bool((qa&set(SPECIFIC))-ma)),float("?" not in q and "¿" not in q)]
def fixture(name):
    if name not in TRAIN+EVAL: raise ValueError("fixture not authorized")
    p=FIXTURES/name
    data=p.read_bytes()
    digest=hashlib.sha256(data).hexdigest()
    if digest!=p.with_suffix(".sha256").read_text(encoding="ascii").strip():raise ValueError("fixture hash mismatch")
    d=json.loads(data)
    ids=[m["id"] for m in d["memories"]]
    if len(ids)!=len(set(ids)) or any(c["expected"] is not None and c["expected"] not in ids for c in d["cases"]):raise ValueError("invalid fixture labels")
    return d,digest
def write(p,d):
    Path(p).write_text(json.dumps(d,ensure_ascii=False,sort_keys=True,indent=2)+"\n",encoding="utf-8")
def collect(name,embed_port,rerank_port,out,cache=None):
    d,digest=fixture(name)
    notes=d["memories"];cases=d["cases"]
    vs=embed(embed_port,[m["text"] for m in notes],"passage: ")
    qs=embed(embed_port,[c["query"] for c in cases],"query: ")
    cached=json.loads(Path(cache).read_text()) if cache else None
    if cached and (cached["fixture"]!=name or cached["fixture_sha256"]!=digest or len(cached["rows"])!=len(cases)):raise ValueError("cache identity mismatch")
    rows=[]
    for i,(c,qv) in enumerate(zip(cases,qs)):
        hits=sorted([(sum(a*b for a,b in zip(qv,v)),n["id"],n["text"]) for n,v in zip(notes,vs)],key=lambda row:(-row[0],row[1]))[:10]
        if len(hits)!=10:raise ValueError("need 10 candidates")
        ids=[h[1] for h in hits]
        if cached:
            old=cached["rows"][i]
            if old["case"]!=i or old["ids"]!=ids:raise ValueError("cache ranking mismatch")
            scores=old["rerank_scores"]
        else:scores=rerank(rerank_port,c["query"],[h[2] for h in hits])
        if len(scores)!=len(hits) or not all(math.isfinite(x) for x in scores):raise ValueError("invalid scores")
        gap=hits[0][0]-hits[-1][0]
        rows.append({"qid":i,"expected":c["expected"],"family":c["family"],"candidates":[{"id":h[1],"x":features(c["query"],h[2],j+1,h[0],gap,scores[j])} for j,h in enumerate(hits)]})
        if i%20==0:print(f"{name} {i+1}/{len(cases)}",flush=True)
    write(out,{"fixture":name,"sha256":digest,"features":FEATURES,"rows":rows,"scope":"real GGUF scores, synthetic raw dense candidate diagnostic"})
def read(p,allowed):
    d=json.loads(Path(p).read_text(encoding="utf-8"))
    if d["fixture"] not in allowed or d["features"]!=list(FEATURES):raise ValueError("invalid split or feature version")
    fixture_data,digest=fixture(d["fixture"])
    if digest!=d["sha256"] or len(d["rows"])!=len(fixture_data["cases"]):raise ValueError("invalid frozen source")
    ids={m["id"] for m in fixture_data["memories"]}
    for i,(r,c) in enumerate(zip(d["rows"],fixture_data["cases"])):
        hits=r["candidates"];keys=[h["id"] for h in hits]
        if r["qid"]!=i or r["expected"]!=c["expected"] or r["family"]!=c["family"] or len(keys)!=10 or len(set(keys))!=10 or not set(keys)<=ids:raise ValueError("invalid case identity")
        if any(len(h["x"])!=len(FEATURES) or not all(isinstance(v,(float,int)) and math.isfinite(v) for v in h["x"]) for h in hits):raise ValueError("invalid feature matrix")
    return d
def fit(rows,indices):
    X=[]; Y=[]
    for r in rows:
        for c in r["candidates"]:
            X.append([c["x"][i] for i in indices]);Y.append(int(c["id"]==r["expected"]))
    n=len(X); k=len(indices)
    if n==0 or not 0<sum(Y)<n:raise ValueError("both classes required")
    mean=[sum(r[j] for r in X)/n for j in range(k)]
    sd=[max(1e-8,math.sqrt(sum((r[j]-mean[j])**2 for r in X)/n)) for j in range(k)]
    X=[[1.]+[(v-m)/s for v,m,s in zip(row,mean,sd)] for row in X]
    # Balanced logistic likelihood with fixed L2, deterministic gradient descent.
    w=[0.]*(k+1); positives=sum(Y); weights=[n/(2*(positives if y else n-positives)) for y in Y]
    for _ in range(350):
        g=[0.]*(k+1)
        for x,y,v in zip(X,Y,weights):
            delta=(sig(sum(a*b for a,b in zip(x,w)))-y)*v
            for j in range(k+1):g[j]+=delta*x[j]
        for j in range(k+1):w[j]-=.15*(g[j]/n+(.025*w[j] if j else 0.))
    return {"indices":indices,"mean":mean,"scale":sd,"weights":w[1:],"bias":w[0]}
def probability(model,x):
    return sig(model["bias"]+sum(w*(x[i]-m)/s for i,m,s,w in zip(model["indices"],model["mean"],model["scale"],model["weights"])))
def predict(model,rows):
    return [{"expected":r["expected"],"family":r["family"],"candidates":[(c["id"],probability(model,c["x"])) for c in r["candidates"]]} for r in rows]
def metrics(rows,t):
    pos=[r for r in rows if r["expected"] is not None];neg=[r for r in rows if r["expected"] is None]
    if not pos or not neg:raise ValueError("missing query class")
    def accepted(r):return [(i,s) for i,s in r["candidates"] if s>=t]
    hits=sum(any(i==r["expected"] for i,s in accepted(r)) for r in pos)
    refused=sum(not accepted(r) for r in pos)
    reject=sum(not accepted(r) for r in neg)
    ceiling=sum(any(i==r["expected"] for i,s in r["candidates"]) for r in pos)
    top1=sum(bool(a:=accepted(r)) and max(a,key=lambda z:z[1])[0]==r["expected"] for r in pos)
    accepted_count=sum(len(accepted(r)) for r in rows)
    return {"recall10":hits/len(pos),"abstention":reject/len(neg),"false_abstention":refused/len(pos),
            "top1_supported":top1/len(pos),"candidate_precision":hits/max(1,accepted_count),"ceiling":ceiling/len(pos),
            "positive":len(pos),"negative":len(neg),"hits":hits,"negative_rejected":reject,"positive_rejected":refused}
def auroc(rows):
    scores=[(max(s for _,s in r["candidates"]),r["expected"] is not None) for r in rows]
    p=[s for s,y in scores if y];n=[s for s,y in scores if not y]
    return sum((a>b)+.5*(a==b) for a in p for b in n)/(len(p)*len(n))
def choose(rows):
    # At least 80% abstention, seek recall, then minimal false rejection;
    # diagnostic candidate can be reported even when the full policy fails.
    values=sorted({s for r in rows for _,s in r["candidates"]})
    eligible=[]
    for t in values:
        m=metrics(rows,t)
        if m["abstention"]>=.80 and m["recall10"]>0:eligible.append((t,m))
    if not eligible:return None,None
    return max(eligible,key=lambda pair:(pair[1]["recall10"],-pair[1]["false_abstention"],pair[1]["abstention"],pair[0]))
def train(paths,out):
    data=[read(p,TRAIN) for p in paths]
    if set(x["fixture"] for x in data)!=set(TRAIN) or len(data)!=len(TRAIN):raise ValueError("three unique training corpora required")
    variants={"signals":[0,1,2,3],"lexical":list(range(4,len(FEATURES))),"all":list(range(len(FEATURES)))}
    candidates={}
    for key,indices in variants.items():
        oof=[]
        for fold in data:
            tr=[r for d in data if d is not fold for r in d["rows"]]
            oof+=predict(fit(tr,indices),fold["rows"])
        t,m=choose(oof)
        if t is None:continue
        candidates[key]={"threshold":t,"oof":m,"auroc":auroc(oof),"model":fit([r for d in data for r in d["rows"]],indices)}
    if not candidates:raise ValueError("no usable candidate threshold")
    chosen=max(candidates,key=lambda k:(candidates[k]["oof"]["recall10"],-candidates[k]["oof"]["false_abstention"],candidates[k]["oof"]["abstention"]))
    write(out,{"schema":1,"features":FEATURES,"training":[{"fixture":d["fixture"],"sha256":d["sha256"]} for d in data],"selection":"OOF leave-one-corpus-out; thresholds fixed before v3/v4 scoring","chosen":chosen,"variants":candidates})
def evaluate(p,model_path,out):
    d=read(p,EVAL);model=json.loads(Path(model_path).read_text(encoding="utf-8"))
    if model["features"]!=list(FEATURES) or d["sha256"] in {x["sha256"] for x in model["training"]}:raise ValueError("evaluation not independent of training rows")
    report={}
    for k,v in model["variants"].items():
        rows=predict(v["model"],d["rows"]);m=metrics(rows,v["threshold"]);m["auroc"]=auroc(rows)
        m["point_pass"]=m["recall10"]>=.75 and m["abstention"]>=.80 and m["false_abstention"]<=.05
        report[k]=m
    write(out,{"fixture":d["fixture"],"fixture_sha256":d["sha256"],"model_sha256":hashlib.sha256(Path(model_path).read_bytes()).hexdigest(),"chosen_before_evaluation":model["chosen"],"results":report,"scope":"synthetic diagnostic; not Rust production ranking or Windows acceptance"})
def main():
    ap=argparse.ArgumentParser(description=__doc__);sub=ap.add_subparsers(dest="command",required=True)
    c=sub.add_parser("collect");c.add_argument("fixture",choices=TRAIN+EVAL);c.add_argument("--embed-port",type=int,required=True);c.add_argument("--rerank-port",type=int,required=True);c.add_argument("--out",required=True);c.add_argument("--cache")
    t=sub.add_parser("train");t.add_argument("scores",nargs=3);t.add_argument("--out",required=True)
    e=sub.add_parser("eval");e.add_argument("scores");e.add_argument("--model",required=True);e.add_argument("--out",required=True)
    a=ap.parse_args()
    if a.command=="collect":collect(a.fixture,a.embed_port,a.rerank_port,a.out,a.cache)
    elif a.command=="train":train(a.scores,a.out)
    else:evaluate(a.scores,a.model,a.out)
if __name__=="__main__":main()
