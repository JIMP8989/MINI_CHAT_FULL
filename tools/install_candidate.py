"""Verify and stage a candidate in a NEW versioned directory; never replace active files.
Only install into a directory controlled by the owner. Does not launch the product."""
import argparse,hashlib,json,os,pathlib,shutil,tempfile,zipfile
from verify_candidate import verify_candidate
def install(archive,destination,expected_sha):
    archive=pathlib.Path(archive);destination=pathlib.Path(destination)
    if not isinstance(expected_sha,str) or len(expected_sha)!=64 or any(c not in "0123456789abcdefABCDEF" for c in expected_sha):raise ValueError("independent SHA256 required")
    if destination.exists() or destination.is_symlink():raise FileExistsError("destination exists; preserve it")
    destination.parent.mkdir(parents=True,exist_ok=True)
    if destination.parent.is_symlink() or getattr(destination.parent.lstat(),"st_file_attributes",0)&0x400:raise ValueError("destination parent is a link")
    with tempfile.TemporaryDirectory(prefix="mcf-install-",dir=destination.parent) as d:
        temp=pathlib.Path(d);copy=temp/"candidate.zip";shutil.copyfile(archive,copy)
        evidence=verify_candidate(copy,expected_sha)
        payload=temp/"payload";payload.mkdir()
        with zipfile.ZipFile(copy) as z:
            for entry in z.infolist():
                target=payload.joinpath(*entry.filename.split("/"))
                target.parent.mkdir(parents=True,exist_ok=True)
                with z.open(entry) as src,target.open("xb") as dst:shutil.copyfileobj(src,dst,1024*1024)
            for entry in z.infolist():
                target=payload.joinpath(*entry.filename.split("/"))
                with z.open(entry) as src,target.open("rb") as dst:
                    if hashlib.file_digest(src,"sha256").digest()!=hashlib.file_digest(dst,"sha256").digest():raise ValueError("extraction digest mismatch")
        if destination.exists() or destination.is_symlink():raise FileExistsError("destination appeared")
        # Windows rename rejects an existing destination. On other OS use only a private LAB folder.
        if os.name!="nt":raise OSError("candidate installation supported only on Windows")
        payload.rename(destination)
    return {"status":"STAGED_NEW_VERSION","path":str(destination),"archive_sha256":evidence["sha256"],"revision":evidence["revision"],"activated":False}
def check_existing_guard(archive,destination,expected_sha):
    """Negative LAB check only; require an existing destination before trying."""
    path=pathlib.Path(destination)
    if not path.is_dir() or path.is_symlink():raise ValueError("existing regular LAB directory required")
    try:install(archive,path,expected_sha)
    except FileExistsError:return {"status":"EXISTING_VERSION_PRESERVED","activated":False}
    raise RuntimeError("existing destination unexpectedly accepted")

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("archive");p.add_argument("destination");p.add_argument("--sha256",required=True);p.add_argument("--expect-existing",action="store_true");a=p.parse_args()
    result=check_existing_guard(a.archive,a.destination,a.sha256) if a.expect_existing else install(a.archive,a.destination,a.sha256)
    print(json.dumps(result,indent=2))
