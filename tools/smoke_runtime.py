"""CLI smoke for the already attested CPU runtime; no model is loaded.
Used only after acquire_runtime.ps1 verifies the upstream archive attestation."""
import argparse,json,pathlib,subprocess
from verify_runtime import verify
from stage_runtime import load_reference
def run(directory):
    d=pathlib.Path(directory).resolve(strict=True)
    reference=d.parent/"trusted"/"cpu.json"
    if reference.read_bytes()!=(d/"runtime-manifest.json").read_bytes():raise ValueError("runtime reference mismatch")
    verify(d,load_reference(reference))
    exe=d/"llama-server.exe"
    version=subprocess.run([str(exe),"--version"],cwd=d,stdin=subprocess.DEVNULL,capture_output=True,timeout=30,check=True)
    helptext=subprocess.run([str(exe),"--help"],cwd=d,stdin=subprocess.DEVNULL,capture_output=True,timeout=30,check=True)
    output=(helptext.stdout+helptext.stderr).decode("utf-8",errors="replace")
    required=["--host","--port","--model","--ctx-size","--parallel","--no-context-shift","--no-ui","--no-agent","--no-slots","--cache-ram","--fit","--device","--no-kv-offload"]
    missing=[flag for flag in required if flag not in output]
    if missing:raise RuntimeError("upstream CLI contract missing: "+", ".join(missing))
    return {"status":"CLI_SMOKE_PASS","version":(version.stdout+version.stderr).decode("utf-8",errors="replace").strip()[:2048],"required_flags":required,"scope":"no model/inference"}
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("directory");a=p.parse_args();print(json.dumps(run(a.directory),indent=2))
