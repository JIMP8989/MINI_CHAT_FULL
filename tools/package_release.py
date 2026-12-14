"""Build a deterministic candidate ZIP from an explicit reviewed runtime.
No downloads, execution, real histories or model files. No overwrite of output.
Hash equality is not publisher authenticity. Python 3.11+."""
import argparse,hashlib,json,os,pathlib,shutil,stat,tempfile,zipfile
from verify_runtime import verify
from stage_runtime import load_reference
ROOT=pathlib.Path(__file__).resolve().parents[1]
def regular(p):
    s=p.lstat()
    if not stat.S_ISREG(s.st_mode) or getattr(s,"st_file_attributes",0)&0x400:
        raise ValueError("not a regular file: "+str(p))
    return p
def directory(p):
    s=p.lstat()
    if not stat.S_ISDIR(s.st_mode) or getattr(s,"st_file_attributes",0)&0x400:
        raise ValueError("not a regular directory: "+str(p))
    return p
def digest(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def pe(p):
    with regular(p).open("rb") as f:
        h=f.read(64)
        if len(h)!=64 or h[:2]!=b"MZ":raise ValueError("invalid executable")
        off=int.from_bytes(h[60:64],"little")
        if off<64 or off>p.stat().st_size-6:raise ValueError("invalid PE offset")
        f.seek(off)
        if f.read(6)!=b"PE\0\0\x64\x86":raise ValueError("not AMD64")
def runtime(src,dst):
    directory(src);mp=regular(src/"runtime-manifest.json")
    trusted=directory(src.parent/"trusted")
    reference=regular(trusted/(src.name+".json"))
    if reference.stat().st_size>256*1024 or mp.stat().st_size>256*1024:raise ValueError("runtime reference too large")
    if reference.read_bytes()!=mp.read_bytes():raise ValueError("runtime manifest differs from separate reference")
    ref=load_reference(reference)
    verify(src,ref)
    dst.mkdir(parents=True)
    for item in ref["files"]:
        name=item["name"]
        if not name.isascii() or not name or name.startswith(".") or name.endswith(".") or not all(c.isalnum() or c in "._-" for c in name):
            raise ValueError("unsupported runtime name")
        # The independently staged exact inventory is authoritative, including upstream
        # license files and linker/debug metadata. Do not silently drop members.
        # Runtime inputs must not contain personal data, weights or executable scripts.
        if pathlib.Path(name).suffix.lower() in {".gguf",".safetensors",".sqlite",".sqlite3",".db",".pem",".key",".pfx",".ps1",".cmd",".bat",".vbs",".js",".py",".msi",".lnk",".scr"}:
            raise ValueError("forbidden runtime payload: "+name)
        shutil.copyfile(regular(src/name),dst/name)
    shutil.copyfile(mp,dst/mp.name)
    verify(dst,ref)
    outref=dst.parent/'trusted';outref.mkdir(exist_ok=True)
    shutil.copyfile(reference,outref/(dst.name+'.json'))
def build(exe,cpu,gpu,out,revision):
    exe,cpu,out=map(pathlib.Path,(exe,cpu,out))
    if len(revision) not in (40,64) or any(c not in "0123456789abcdef" for c in revision):raise ValueError("invalid source revision")
    if out.exists() or out.is_symlink():raise FileExistsError(out)
    pe(exe)
    out.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="mcf-package-",dir=out.parent) as temp:
        temp=pathlib.Path(temp);payload=temp/"payload";payload.mkdir()
        shutil.copyfile(exe,payload/"mini-chat-full.exe")
        runtime(cpu,payload/"runtime"/"cpu")
        if gpu is not None:runtime(pathlib.Path(gpu),payload/"runtime"/"gpu")
        shutil.copyfile(ROOT/"LICENSE",payload/"LICENSE")
        shutil.copyfile(ROOT/"docs"/"THIRD_PARTY_NOTICES.md",payload/"THIRD_PARTY_NOTICES.md")
        shutil.copyfile(ROOT/"docs"/"16_MANUAL.md",payload/"MANUAL.md")
        (payload/"INICIAR.cmd").write_bytes(b'@echo off\r\ncd /d "%~dp0"\r\nstart "" "%~dp0mini-chat-full.exe"\r\n')
        (payload/"VERSION.json").write_text(json.dumps({"schema":1,"revision":revision,"status":"CANDIDATE_NOT_CERTIFIED","gpu":gpu is not None,"publisher_verified":False},sort_keys=True)+"\n",encoding="utf-8")
        files=sorted(p for p in payload.rglob("*") if p.is_file())
        (payload/"MANIFEST.sha256").write_text("".join(digest(p)+"  "+p.relative_to(payload).as_posix()+"\n" for p in files),encoding="utf-8",newline="\n")
        archive=temp/"candidate.zip"
        with zipfile.ZipFile(archive,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=True) as z:
            for p in sorted(p for p in payload.rglob("*") if p.is_file()):
                info=zipfile.ZipInfo(p.relative_to(payload).as_posix(),(1980,1,1,0,0,0))
                info.compress_type=zipfile.ZIP_DEFLATED;info.external_attr=0o100644<<16
                with p.open("rb") as src,z.open(info,"w",force_zip64=True) as dst:shutil.copyfileobj(src,dst,1024*1024)
        with zipfile.ZipFile(archive) as z:
            if z.testzip() is not None:raise ValueError("CRC mismatch")
            for p in files:
                with z.open(p.relative_to(payload).as_posix()) as f:
                    if hashlib.file_digest(f,"sha256").hexdigest()!=digest(p):raise ValueError("ZIP hash mismatch")
        # Exclusive publication, no replacement. Delete only the file reserved by us on failure.
        with out.open("xb") as dst:
            try:
                with archive.open("rb") as src:shutil.copyfileobj(src,dst,1024*1024)
                dst.flush();os.fsync(dst.fileno())
            except Exception:
                dst.close();out.unlink(missing_ok=True);raise
    return {"status":"CANDIDATE_PACKAGED","sha256":digest(out),"bytes":out.stat().st_size}
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--exe",required=True);p.add_argument("--cpu",required=True);p.add_argument("--gpu");p.add_argument("--out",required=True);p.add_argument("--revision",required=True);a=p.parse_args()
    print(json.dumps(build(a.exe,a.cpu,a.gpu,a.out,a.revision),indent=2))
