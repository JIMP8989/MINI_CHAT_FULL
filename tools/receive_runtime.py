"""Receipt of an explicitly selected official CPU ZIP; does not execute binaries.
The lock pins the archive bytes; cryptographic publisher verification is separate."""
import argparse,hashlib,json,pathlib,re,shutil,stat,tempfile,zipfile
from verify_runtime import entries,verify
from stage_runtime import load_reference,publish_profile
ROOT=pathlib.Path(__file__).resolve().parents[1]
def receive(archive,destination,lock):
    archive,destination=map(pathlib.Path,(archive,destination))
    if lock.get("schema")!=1 or lock.get("repository")!="ggml-org/llama.cpp" or lock.get("profile")!="cpu":raise ValueError("invalid CPU lock")
    a=lock["asset"];tag=lock["tag"]
    if not re.fullmatch(r"b[0-9]+",tag) or a["name"]!=f"llama-{tag}-bin-win-cpu-x64.zip":raise ValueError("unexpected asset")
    if archive.name!=a["name"] or archive.stat().st_size!=a["size"]:raise ValueError("asset identity mismatch")
    with archive.open("rb") as f:
        if hashlib.file_digest(f,"sha256").hexdigest()!=a["sha256"]:raise ValueError("archive digest mismatch")
    if destination.name!="cpu" or destination.exists() or destination.is_symlink():raise ValueError("new cpu destination required")
    destination.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="mcf-receipt-",dir=destination.parent) as d:
        tmp=pathlib.Path(d)/"cpu";tmp.mkdir()
        with zipfile.ZipFile(archive) as z:
            members=z.infolist()
            if not 1<=len(members)<=256 or sum(i.file_size for i in members)>512*1024*1024:raise ValueError("archive exceeds limits")
            seen=set()
            for i in members:
                if i.is_dir():raise ValueError("unexpected nested directory")
                n=i.filename
                if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,179}",n) or n.endswith(".") or n.casefold() in seen or n.casefold()=="runtime-manifest.json":raise ValueError("ambiguous archive member")
                if (i.external_attr>>16)&0o170000 not in (0,stat.S_IFREG):raise ValueError("nonregular archive member")
                if re.match(r"(?i)(?:con|prn|aux|nul|com[1-9]|lpt[1-9])(?:\.|$)",n):raise ValueError("reserved Windows name")
                if re.search(r"(?i)(?:cuda|cublas|vulkan|sycl|hipblas|rocm)",n):raise ValueError("unexpected accelerator component in CPU archive")
                seen.add(n.casefold())
                with z.open(i) as src,(tmp/n).open("xb") as dst:shutil.copyfileobj(src,dst,1024*1024)
            if z.testzip() is not None:raise ValueError("CRC error")
        manifest={"schema":1,"files":entries(tmp)}
        (tmp/"runtime-manifest.json").write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf-8")
        verify(tmp,manifest)
        if destination.exists() or destination.is_symlink():raise FileExistsError(destination)
        publish_profile(tmp,destination)
    return {"status":"RECEIPT_MATCH","files":len(manifest["files"]),"tag":tag,"archive_sha256":a["sha256"],"publisher_verified":False}
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("archive");p.add_argument("destination");p.add_argument("--lock",default=str(ROOT/"config/runtime.lock.json"));a=p.parse_args()
    print(json.dumps(receive(a.archive,a.destination,load_reference(a.lock)),indent=2))
