"""Reproduce FTS5 baseline on the fixed synthetic retrieval corpus. No model downloads."""
import json, math, re, sqlite3, unicodedata
from collections import defaultdict
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
STOP=set("de en la el un es al se lo mi tu su si no of to in is it or an as que con para por las los una del como este esta sobre the and for with what how from mis mas pero muy".split())
def terms(text):
    text=text.lower().translate(str.maketrans("áéíóúü","aeiouu"))
    return list(dict.fromkeys(w for w in re.findall(r"[^\W_]+",text) if 2<=len(w)<=64 and w not in STOP))[:24]
def scores(expected,hits):
    hits=hits[:10]
    if expected is None:return (0,0,0,int(not hits),0)
    i=hits.index(expected)+1 if expected in hits else None
    return ((1/i,1,1/math.log2(i+1),0,int(i<=5)) if i else (0,0,0,0,0))
def run():
    corpus=json.loads((ROOT/'tests/fixtures/memory_eval.json').read_text('utf-8'))
    c=sqlite3.connect(':memory:')
    c.execute("CREATE VIRTUAL TABLE docs USING fts5(id UNINDEXED,text,tokenize='unicode61 remove_diacritics 2')")
    c.executemany("INSERT INTO docs VALUES(?,?)",[(m['id'],m['text']) for m in corpus['memories']])
    rows=defaultdict(list)
    for item in corpus['cases']:
        ts=terms(item['query']);q=" OR ".join(f'"{t}"*' for t in ts)
        hits=[r[0] for r in c.execute("SELECT id FROM docs WHERE docs MATCH ? ORDER BY bm25(docs),id LIMIT 10",(q,))] if q else []
        r=scores(item['expected'],hits);rows[item['family']].append(r)
        if item['expected'] is not None:rows['positive'].append(r)
    return {k:dict(n=len(v),mrr10=sum(x[0] for x in v)/len(v),recall10=sum(x[1] for x in v)/len(v),ndcg10=sum(x[2] for x in v)/len(v),rejected=sum(x[3] for x in v),recall5=sum(x[4] for x in v)/len(v)) for k,v in sorted(rows.items())}
if __name__=='__main__':print(json.dumps({"scope":"synthetic; lexical FTS5 baseline, no physical or embedding claim","sqlite":sqlite3.sqlite_version,"metrics":run()},indent=2))
