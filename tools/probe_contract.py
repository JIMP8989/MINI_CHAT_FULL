"""Localhost-only contracts for a trusted server or an explicit Windows CPU LAB.
No downloads, private conversations, or physical hardware claims."""
import argparse,getpass,hashlib,json,os,pathlib,secrets,socket,subprocess,time,urllib.request,urllib.error
from check_model import inspect_layout
from stage_runtime import load_reference
from verify_runtime import verify

MAX_STREAM=1024*1024
MAX_LINE=256*1024

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):return None

def stream_evidence(stream,started=None):
    """Require a complete bounded SSE response containing visible model text."""
    size=0;pending=[];finish=None;content=False;usage=None;started=time.monotonic() if started is None else started;first=None
    while True:
        if time.monotonic()-started>180:raise TimeoutError("SSE contract deadline exceeded")
        line=stream.readline(MAX_LINE+1)
        if not line:break
        size+=len(line)
        if size>MAX_STREAM or len(line)>MAX_LINE:raise ValueError("stream too large")
        if line in (b"\n",b"\r\n"):
            if not pending:continue
            raw=b"\n".join(pending);pending=[]
            if raw==b"[DONE]":
                if not finish or not content:raise ValueError("incomplete stream")
                return {"finish_reason":finish,"usage":usage,"ttft_seconds":first-started,
                        "elapsed_seconds":time.monotonic()-started}
            event=json.loads(raw)
            if not isinstance(event,dict) or "error" in event:raise ValueError("inference error")
            reported=event.get("usage")
            if reported is not None:
                if not isinstance(reported,dict):raise ValueError("invalid usage")
                counts={name:reported.get(name) for name in ("prompt_tokens","completion_tokens")}
                if any(type(n) is not int or n<0 for n in counts.values()):raise ValueError("invalid usage counts")
                if usage is not None and usage!=counts:raise ValueError("inconsistent usage")
                usage=counts
            choices=event.get("choices")
            if not isinstance(choices,list):raise ValueError("invalid choices")
            for choice in choices:
                if not isinstance(choice,dict) or choice.get("index",0)!=0:raise ValueError("invalid choice")
                delta=choice.get("delta",{})
                if not isinstance(delta,dict):raise ValueError("invalid delta")
                text=delta.get("content")
                if text is not None and not isinstance(text,str):raise ValueError("invalid content")
                if text and text.strip() and first is None:first=time.monotonic()
                content=content or bool(text and text.strip())
                reason=choice.get("finish_reason")
                if reason is not None:
                    if reason not in ("stop","length"):raise ValueError("unexpected finish reason")
                    if finish is not None:raise ValueError("duplicate finish")
                    finish=reason
        elif line.startswith(b"data:"):
            raw=line[5:].rstrip(b"\r\n")
            if raw.startswith(b" "):raw=raw[1:]
            pending.append(raw)
    raise ValueError("incomplete stream")

def stream_result(stream):
    return stream_evidence(stream)["finish_reason"]


def near_limit_messages(count_tokens, ctx, maximum=16):
    """Find a synthetic full chat template within 128 tokens of the budget."""
    target=ctx-32-maximum
    low,high=0,ctx*2
    best=None
    while low<=high:
        middle=(low+high)//2
        messages=[{"role":"user","content":"Dato:"+" dato"*middle+". Responde con una palabra: hola."}]
        count=count_tokens(messages)
        if type(count) is not int or count<=0:raise ValueError("invalid token count")
        if count<=target:
            if best is None or count>best[1]:best=(messages,count)
            low=middle+1
        else:high=middle-1
    if best is None or best[1]<target-128:raise ValueError("could not construct near-limit prompt")
    return best


def probe(port,key,ctx,near_limit=False):
    if type(port) is not int or not 1<=port<=65535 or ctx not in (8192,16384,32768): raise ValueError("invalid port/context")
    if not isinstance(key,str) or not key or "\r" in key or "\n" in key:raise ValueError("invalid key")
    opener=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect())
    def call(route,payload=None,authenticated=True,timeout=30):
        headers={"Content-Type":"application/json"}
        if authenticated: headers["Authorization"]="Bearer "+key
        req=urllib.request.Request(f"http://127.0.0.1:{port}"+route,data=None if payload is None else json.dumps(payload).encode(),headers=headers)
        return opener.open(req,timeout=timeout)
    def read(route,payload=None):
        with call(route,payload) as r:
            raw=r.read(2*1024*1024+1)
            if len(raw)>2*1024*1024: raise ValueError("response too large")
            return json.loads(raw)
    try:
        with call("/props",authenticated=False): pass
    except urllib.error.HTTPError as exc:
        with exc:
            if exc.code not in (401,403): raise
    else: raise ValueError("unauthenticated props accepted")
    health=read("/health")
    if not isinstance(health,dict) or health.get("status")!="ok":raise ValueError("server not healthy")
    props=read("/props")
    if props.get("default_generation_settings",{}).get("n_ctx")!=ctx or props.get("total_slots")!=1: raise ValueError("context or slot mismatch")
    def count(messages):
        prompt=read("/apply-template",{"messages":messages})["prompt"]
        tokens=read("/tokenize",{"content":prompt,"add_special":True,"parse_special":True})["tokens"]
        if not isinstance(tokens,list) or not tokens or any(type(t) is not int or not 0<=t<=2147483647 for t in tokens):raise ValueError("invalid tokens")
        return len(tokens)
    messages=[{"role":"user","content":"Responde únicamente con una palabra: hola."}]
    maximum=16 if near_limit else 64
    if near_limit:messages,n=near_limit_messages(count,ctx,maximum)
    else:n=count(messages)
    if n+32+maximum>ctx:raise ValueError("invalid token budget")
    started=time.monotonic()
    with call("/v1/chat/completions",{"messages":messages,"stream":True,"max_tokens":maximum,"temperature":0,"stream_options":{"include_usage":True}},timeout=180) as stream:
        evidence=stream_evidence(stream,started)
    usage=evidence["usage"]
    if near_limit and (usage is None or usage["prompt_tokens"]!=n or not 0<usage["completion_tokens"]<=maximum):
        raise ValueError("real prompt/usage mismatch or missing usage")
    return {"context":ctx,"slots":1,"prompt_tokens":n,"output_limit":maximum,"contract":"PASS",**evidence,
            "scope":"near-limit synthetic real inference; no physical GPU certification" if near_limit else "short synthetic prompt only; no capacity or GPU certification"}


def run_cpu_lab(directory, model):
    """Start only the attested Windows CPU runtime in a disposable test account."""
    if os.name!="nt":raise OSError("Windows CPU LAB required")
    d=pathlib.Path(directory).resolve(strict=True)
    if d.name!="cpu":raise ValueError("CPU runtime required")
    reference=d.parent/"trusted"/"cpu.json"
    if reference.read_bytes()!=(d/"runtime-manifest.json").read_bytes():raise ValueError("runtime reference mismatch")
    verify(d,load_reference(reference))
    lock=load_reference(pathlib.Path(__file__).resolve().parents[1]/"config/lab_model.lock.json")
    model=pathlib.Path(model).resolve(strict=True)
    if model.name!=lock["file"] or model.stat().st_size!=lock["bytes"]:raise ValueError("model identity mismatch")
    with model.open("rb") as stream:model_sha=hashlib.file_digest(stream,"sha256").hexdigest()
    if model_sha!=lock["sha256"]:raise ValueError("model hash mismatch")
    layout=inspect_layout(model)
    with socket.socket() as reserve:
        reserve.bind(("127.0.0.1",0));port=reserve.getsockname()[1]
    key=secrets.token_hex(32)
    # The synthetic LAB key is inherited only by the child, never placed in argv or logs.
    env={name:os.environ[name] for name in ("SystemRoot","WINDIR","SystemDrive","TEMP","TMP","USERPROFILE","LOCALAPPDATA") if name in os.environ}
    root=pathlib.Path(env["SystemRoot"])
    env["PATH"]=os.pathsep.join(map(str,(d,root/"System32",root)))
    env["LLAMA_API_KEY"]=key
    args=[str(d/"llama-server.exe"),"--host","127.0.0.1","--port",str(port),"-m",str(model),"-c","8192","-np","1","-t","4","-b","256","-ub","128","--fit","off","--no-context-shift","--no-ui","--no-agent","--no-slots","--cache-ram","0","-ngl","0","--device","none","--no-kv-offload","--flash-attn","auto","-ctk","f16","-ctv","f16"]
    started=time.monotonic()
    with subprocess.Popen(args,cwd=d,env=env,stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL) as child:
        try:
            opener=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect())
            while True:
                if child.poll() is not None:raise RuntimeError(f"CPU server exited: {child.returncode}")
                if time.monotonic()-started>180:raise TimeoutError("CPU model loading timeout")
                try:
                    with opener.open(f"http://127.0.0.1:{port}/health",timeout=2) as response:
                        if response.status==200 and json.loads(response.read(4096)).get("status")=="ok":break
                except (OSError,ValueError):pass
                time.sleep(.5)
            loaded=time.monotonic()-started
            short=probe(port,key,8192)
            near=probe(port,key,8192,near_limit=True)
            return {"status":"CPU_LAB_PASS","model_sha256":model_sha,"model":lock["repository"],"license":lock["license"],
                    "load_seconds":loaded,"layout":layout,"short":short,"near_limit":near,"scope":"Windows CI LAB, not owner hardware or desktop E2E"}
        finally:
            if child.poll() is None:
                child.terminate()
                try:child.wait(timeout=10)
                except subprocess.TimeoutExpired:child.kill();child.wait(timeout=10)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--port",type=int);p.add_argument("--context",type=int,default=8192)
    p.add_argument("--near-limit",action="store_true");p.add_argument("--runtime-dir");p.add_argument("--model");p.add_argument("--isolated-lab",action="store_true");a=p.parse_args()
    if a.runtime_dir or a.model:
        if not (a.runtime_dir and a.model and a.isolated_lab) or a.port is not None or a.context!=8192:p.error("require explicit runtime, reviewed model and disposable 8192 LAB")
        result=run_cpu_lab(a.runtime_dir,a.model)
    else:
        if a.port is None:p.error("require --port for an existing verified local server")
        result=probe(a.port,getpass.getpass("Local server key: "),a.context,a.near_limit)
    print(json.dumps(result,indent=2))
