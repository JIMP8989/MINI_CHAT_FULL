"""Stage a reviewed runtime into a NEW folder. No downloads or execution.
The independent reference must be supplied explicitly, not generated as trust proof."""
import argparse,json,pathlib,shutil,tempfile,os
from verify_runtime import verify
def load_reference(path):
    p=pathlib.Path(path)
    if p.stat().st_size>256*1024: raise ValueError("reference too large")
    def unique(pairs):
        d={}
        for k,v in pairs:
            if k in d: raise ValueError("duplicate JSON key")
            d[k]=v
        return d
    return json.loads(p.read_text(encoding="utf-8"),object_pairs_hook=unique)
def stage(source,reference,destination):
    source=pathlib.Path(source); destination=pathlib.Path(destination)
    if destination.exists() or destination.is_symlink(): raise FileExistsError("destination already exists; preserve it")
    if destination.name not in ("cpu","gpu"): raise ValueError("destination profile must be cpu or gpu")
    if destination.parent.is_symlink(): raise ValueError("destination parent is a link")
    ref=load_reference(reference)
    verify(source,ref)
    destination.parent.mkdir(parents=True,exist_ok=True)
    tmp=pathlib.Path(tempfile.mkdtemp(prefix=".runtime-stage-",dir=destination.parent))
    try:
        for item in ref["files"]:
            name=item["name"]
            if not name.isascii() or not all(c.isalnum() or c in "._-" for c in name) or name.startswith(".") or name.endswith("."):
                raise ValueError("unsupported runtime file name")
            shutil.copyfile(source/name,tmp/name)
        (tmp/"runtime-manifest.json").write_text(json.dumps(ref,indent=2)+"\n",encoding="utf-8")
        verify(tmp,ref)
        if destination.exists() or destination.is_symlink(): raise FileExistsError("destination appeared")
        tmp.rename(destination)
    finally:
        if tmp.exists(): shutil.rmtree(tmp)
    return {"status":"STAGED_MATCH","files":len(ref["files"]),"publisher_verified":False}
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("source");p.add_argument("reference");p.add_argument("destination");a=p.parse_args()
    print(json.dumps(stage(a.source,a.reference,a.destination),indent=2))
