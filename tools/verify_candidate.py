"""Read-only validation of the candidate ZIP against its exact internal SHA inventory.
Use an independently obtained archive SHA for transport integrity. No extraction or execution."""
import argparse,hashlib,json,pathlib,re,stat,zipfile
def verify_candidate(archive,expected_sha=None):
    p=pathlib.Path(archive)
    with p.open("rb") as f:outer=hashlib.file_digest(f,"sha256").hexdigest()
    if expected_sha is not None and outer!=expected_sha.lower():raise ValueError("archive digest mismatch")
    with zipfile.ZipFile(p) as z:
        members=z.infolist();names=set();folded=set()
        if not 1<=len(members)<=600 or sum(i.file_size for i in members)>16*1024**3:raise ValueError("archive limits")
        for i in members:
            n=i.filename;parts=n.split("/")
            if i.is_dir() or not all(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,179}",part) and not part.endswith(".") for part in parts):raise ValueError("invalid ZIP path")
            if any(re.match(r"(?i)(?:con|prn|aux|nul|com[1-9]|lpt[1-9])(?:\.|$)",part) for part in parts):raise ValueError("reserved ZIP path")
            if n.casefold() in folded or (i.external_attr>>16)&0o170000 not in (0,stat.S_IFREG):raise ValueError("ambiguous ZIP path")
            folded.add(n.casefold());names.add(n)
        required={"MANIFEST.sha256","VERSION.json","INICIAR.cmd","THIRD_PARTY_NOTICES.md","mini-chat-full.exe","runtime/cpu/llama-server.exe","runtime/cpu/runtime-manifest.json","runtime/trusted/cpu.json"}
        if not required<=names:raise ValueError("required file missing")
        if z.getinfo("MANIFEST.sha256").file_size>256*1024 or z.getinfo("VERSION.json").file_size>16*1024:raise ValueError("metadata too large")
        manifest={}
        for line in z.read("MANIFEST.sha256").decode("utf-8").splitlines():
            digest,sep,name=line.partition("  ")
            if not sep or not re.fullmatch(r"[0-9a-f]{64}",digest) or name in manifest:raise ValueError("invalid manifest")
            manifest[name]=digest
        if set(manifest)!=names-{"MANIFEST.sha256"}:raise ValueError("inventory mismatch")
        for name,digest in manifest.items():
            with z.open(name) as f:
                if hashlib.file_digest(f,"sha256").hexdigest()!=digest:raise ValueError("file digest mismatch: "+name)
        if z.read("runtime/cpu/runtime-manifest.json")!=z.read("runtime/trusted/cpu.json"):raise ValueError("CPU reference mismatch")
        version=json.loads(z.read("VERSION.json"))
        if version.get("status")!="CANDIDATE_NOT_CERTIFIED":raise ValueError("unexpected candidate status")
        if version.get("gpu"):
            if not {"runtime/gpu/llama-server.exe","runtime/gpu/runtime-manifest.json","runtime/trusted/gpu.json"}<=names:raise ValueError("GPU profile incomplete")
            if z.read("runtime/gpu/runtime-manifest.json")!=z.read("runtime/trusted/gpu.json"):raise ValueError("GPU reference mismatch")
        return {"status":"MATCH","sha256":outer,"files":len(names),"revision":version["revision"],"publisher_verified":False}
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("archive");p.add_argument("--sha256");a=p.parse_args();print(json.dumps(verify_candidate(a.archive,a.sha256),indent=2))
