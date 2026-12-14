"""Read-only GGUF header and SHA-256 inventory. No network."""
import argparse, hashlib, json, pathlib, struct
def inspect(path):
    p=pathlib.Path(path)
    if p.suffix.lower()!=".gguf" or not p.is_file(): raise ValueError("GGUF required")
    with p.open("rb") as f:
        h=f.read(24)
        if len(h)!=24 or h[:4]!=b"GGUF": raise ValueError("bad header")
        v,t,k=struct.unpack("<IQQ",h[4:])
        if v not in (2,3): raise ValueError("unsupported version")
        f.seek(0)
        digest=hashlib.file_digest(f,"sha256").hexdigest()
    return {"file":p.name,"bytes":p.stat().st_size,"version":v,"tensor_count":t,"metadata_count":k,"sha256":digest}
if __name__=="__main__":
    parser=argparse.ArgumentParser();parser.add_argument("path");parser.add_argument("--expected-sha256")
    a=parser.parse_args();r=inspect(a.path)
    if a.expected_sha256 and r["sha256"]!=a.expected_sha256.lower(): raise SystemExit("SHA256 mismatch")
    print(json.dumps(r,indent=2))
