"""Check SDLC references; never certify software."""
import json,pathlib,re,sys
ROOT=pathlib.Path(__file__).resolve().parents[1]
def check():
    errors=[]; docs=ROOT/"docs"
    for i in range(1,17):
        files=list(docs.glob(f"{i:02d}_*.md"))
        if len(files)!=1: errors.append(f"family {i}"); continue
        if len(files[0].read_text(encoding="utf-8"))<800: errors.append(f"short {files[0].name}")
    data=json.loads((docs/"requirements.json").read_text(encoding="utf-8"))
    prd=(docs/"03_PRD.md").read_text(encoding="utf-8")
    stories=(docs/"05_STORIES.md").read_text(encoding="utf-8")
    qa=(docs/"12_QA.md").read_text(encoding="utf-8")
    ids=set()
    for r in data["requirements"]:
        rid=r["id"]
        if rid in ids or rid not in prd: errors.append(f"requirement {rid}")
        ids.add(rid)
        if not (ROOT/r["source"]).is_file(): errors.append(f"source {rid}")
        if any(not re.search(r"\b"+re.escape(x)+r"\b",stories) for x in r["stories"]): errors.append(f"story {rid}")
        if any(not re.search(r"\b"+re.escape(x)+r"\b",qa) for x in r["tests"]): errors.append(f"test {rid}")
        if not re.fullmatch(r"G[0-7]",r["gate"]): errors.append(f"gate {rid}")
    if ids!={f"R{i:02d}" for i in range(1,20)}: errors.append("coverage")
    return errors,len(ids)
if __name__=="__main__":
    errors,n=check()
    print(json.dumps({"families":16,"requirements":n,"errors":errors,"status":"FAIL" if errors else "PASS","scope":"structural only"}))
    sys.exit(bool(errors))
