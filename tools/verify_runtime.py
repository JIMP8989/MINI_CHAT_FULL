"""Offline runtime inventory. Reference SHA values must originate from a trusted release or build.
Does not download, execute, or authenticate the publisher."""
import argparse, hashlib, json, pathlib, re, struct
def entries(root):
    root=pathlib.Path(root)
    if root.is_symlink() or not root.is_dir(): raise ValueError("invalid runtime directory")
    result={}
    for p in sorted(root.iterdir()):
        if p.name=="runtime-manifest.json": continue
        if p.is_symlink() or not p.is_file(): raise ValueError("only regular flat runtime files allowed")
        k=p.name.casefold()
        if k in result: raise ValueError("ambiguous name")
        with p.open("rb") as f:
            if p.suffix.lower() in (".exe",".dll"):
                head=f.read(64)
                if len(head)!=64 or head[:2]!=b"MZ": raise ValueError("invalid PE")
                offset=struct.unpack_from("<I",head,60)[0]
                if offset<64 or offset>p.stat().st_size-6: raise ValueError("invalid PE offset")
                f.seek(offset); sig=f.read(6)
                if sig!=b"PE\0\0\x64\x86": raise ValueError("not AMD64 PE")
                f.seek(0)
            digest=hashlib.file_digest(f,"sha256").hexdigest()
        result[k]={"name":p.name,"sha256":digest,"bytes":p.stat().st_size}
    if "llama-server.exe" not in result: raise ValueError("llama-server.exe missing")
    return [result[k] for k in sorted(result)]
def verify(root, reference):
    if reference.get("schema")!=1 or not isinstance(reference.get("files"),list): raise ValueError("invalid manifest")
    if entries(root)!=reference["files"]: raise ValueError("runtime differs from reference")
    return {"status":"MATCH","files":len(reference["files"]),"publisher_verified":False}
def main():
    p=argparse.ArgumentParser();p.add_argument("directory");p.add_argument("--reference");a=p.parse_args()
    if a.reference: print(json.dumps(verify(a.directory,json.loads(pathlib.Path(a.reference).read_text(encoding="utf-8"))),indent=2))
    else: print(json.dumps({"schema":1,"files":entries(a.directory)},indent=2))
if __name__=="__main__":main()
