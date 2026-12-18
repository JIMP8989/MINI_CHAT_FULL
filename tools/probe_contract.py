"""Localhost-only contracts for a trusted server or an explicit Windows CPU LAB.
No downloads, private conversations, or physical hardware claims."""
from contextlib import contextmanager
import argparse,getpass,hashlib,json,math,os,pathlib,secrets,socket,statistics,subprocess,time,urllib.request,urllib.error
from check_model import inspect_layout
from stage_runtime import load_reference
from verify_runtime import verify

MAX_STREAM=1024*1024
MAX_LINE=256*1024

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):return None

def server_decode_rate(event, maximum):
    """Optional final llama.cpp stats; do not estimate decode speed from chunks."""
    stats=event.get("timings")
    if not isinstance(stats,dict):return None
    n,ms,rate=(stats.get(k) for k in ("predicted_n","predicted_ms","predicted_per_second"))
    if type(n) is not int or not 1<=n<=maximum+1:return None
    try:
        if any(type(x) not in (int,float) or not math.isfinite(x) or x<=0 for x in (ms,rate)):return None
        expected=n*1000/ms
    except (OverflowError,ZeroDivisionError):
        return None
    return rate if math.isfinite(expected) and abs(rate-expected)<=expected*.05+.01 else None


class StrictStream:
    """Pinned server wire contract, shared vectors with Rust. Not a generic API."""
    def __init__(self,prompt,limit):
        self.prompt,self.limit=prompt,limit
        self.identity,self.finish,self.usage=None,None,None
        self.visible=False
        self.events=self.bytes=0
    def accept(self,event):
        self.events+=1
        if self.events>16384:raise ValueError("too many SSE events")
        identity=event.get("id")
        if (event.get("object")!="chat.completion.chunk" or not isinstance(identity,str)
                or not 0<len(identity.encode())<=256 or (self.identity is not None and identity!=self.identity)
                or self.usage is not None):
            raise ValueError("invalid stream identity/order")
        self.identity=identity
        choices=event.get("choices")
        if not isinstance(choices,list):raise ValueError("invalid choices")
        usage=event.get("usage")
        if not choices:
            if self.finish is None or not isinstance(usage,dict):raise ValueError("usage without terminal")
            p,c=usage.get("prompt_tokens"),usage.get("completion_tokens")
            if type(p) is not int or p!=self.prompt or type(c) is not int or not 0<c<=self.limit:
                raise ValueError("usage mismatch")
            if "total_tokens" in usage and (type(usage["total_tokens"]) is not int or usage["total_tokens"]!=p+c):
                raise ValueError("invalid total")
            details=usage.get("prompt_tokens_details")
            if details is not None:
                if not isinstance(details,dict):raise ValueError("invalid details")
                if "cached_tokens" in details and (type(details["cached_tokens"]) is not int or not 0<=details["cached_tokens"]<=p):
                    raise ValueError("invalid cached tokens")
            self.usage=c
            return
        if len(choices)!=1 or self.finish is not None or usage is not None:raise ValueError("invalid choice order")
        choice=choices[0]
        if not isinstance(choice,dict) or type(choice.get("index")) is not int or choice["index"]!=0:raise ValueError("invalid index")
        delta=choice.get("delta")
        if not isinstance(delta,dict) or ("role" in delta and delta["role"]!="assistant"):raise ValueError("invalid delta or role")
        if any(delta.get(k) is not None for k in ("tool_calls","function_call")):raise ValueError("tool calls unsupported")
        if "finish_reason" not in choice or choice["finish_reason"] not in (None,"stop","length"):raise ValueError("invalid finish")
        for field in ("reasoning_content","content"):
            value=delta.get(field)
            if value is None:continue
            if not isinstance(value,str):raise ValueError("invalid content")
            if value and choice["finish_reason"] is not None:raise ValueError("text at terminal")
            self.bytes+=len(value.encode())
            if self.bytes>1024*1024:raise ValueError("text limit exceeded")
            if field=="content" and value.strip():self.visible=True
        self.finish=choice["finish_reason"]
    def terminal(self):
        if self.finish is None or self.usage is None or not self.visible:raise ValueError("incomplete strict SSE contract")


def stream_evidence(stream,started=None,maximum=4096,clock=None,*,deadline_seconds=180,strict_prompt_tokens=None):
    """Require a complete bounded SSE response containing visible model text."""
    if type(deadline_seconds) is not int or not 1 <= deadline_seconds <= 900:
        raise ValueError("invalid SSE deadline")
    clock=time.monotonic if clock is None else clock
    size=0;pending=[];finish=None;content=False;usage=None;started=clock() if started is None else started;first=None;decode=None;cached=None
    strict=StrictStream(strict_prompt_tokens,maximum) if strict_prompt_tokens is not None else None
    while True:
        if clock()-started>=deadline_seconds:
            raise TimeoutError(f"SSE contract deadline exceeded ({deadline_seconds}s)")
        line=stream.readline(MAX_LINE+1)
        observed=clock()
        if observed-started>=deadline_seconds:
            raise TimeoutError(f"SSE contract deadline exceeded ({deadline_seconds}s)")
        if not line:break
        size+=len(line)
        if size>MAX_STREAM or len(line)>MAX_LINE:raise ValueError("stream too large")
        if line in (b"\n",b"\r\n"):
            if not pending:continue
            raw=b"\n".join(pending);pending=[]
            if raw==b"[DONE]":
                if not finish or not content:raise ValueError("incomplete stream")
                if strict:strict.terminal()
                elapsed=observed-started
                return {"finish_reason":finish,"usage":usage,"ttft_seconds":first-started,
                        "elapsed_seconds":elapsed,
                        "end_to_end_tokens_per_second":usage["completion_tokens"]/elapsed if usage and elapsed>0 else None,
                        "server_decode_tokens_per_second":decode, "cached_prompt_tokens":cached}
            event=json.loads(raw)
            if not isinstance(event,dict) or "error" in event:raise ValueError("inference error")
            if strict:strict.accept(event)
            rate=server_decode_rate(event,maximum)
            if rate is not None:decode=rate
            reported=event.get("usage")
            if reported is not None:
                if not isinstance(reported,dict):raise ValueError("invalid usage")
                counts={name:reported.get(name) for name in ("prompt_tokens","completion_tokens")}
                if any(type(n) is not int or n<0 for n in counts.values()) or not 0<counts["prompt_tokens"] or counts["completion_tokens"]>maximum:
                    raise ValueError("invalid usage counts")
                total=reported.get("total_tokens")
                if total is not None and (type(total) is not int or total!=sum(counts.values())):
                    raise ValueError("inconsistent total usage")
                if usage is not None and usage!=counts:raise ValueError("inconsistent usage")
                details=reported.get("prompt_tokens_details")
                if details is not None:
                    if not isinstance(details,dict):raise ValueError("invalid prompt token details")
                    n_cached=details.get("cached_tokens")
                    if n_cached is not None:
                        if type(n_cached) is not int or not 0<=n_cached<=counts["prompt_tokens"]:
                            raise ValueError("invalid cached token count")
                        if cached is not None and cached!=n_cached:raise ValueError("inconsistent cached token count")
                        cached=n_cached
                usage=counts
            choices=event.get("choices")
            if not isinstance(choices,list) or len(choices)>1:raise ValueError("invalid choices")
            for choice in choices:
                if not isinstance(choice,dict) or choice.get("index",0)!=0:raise ValueError("invalid choice")
                delta=choice.get("delta",{})
                if not isinstance(delta,dict):raise ValueError("invalid delta")
                text=delta.get("content")
                reasoning=delta.get("reasoning_content")
                if any(v is not None and not isinstance(v,str) for v in (text,reasoning)):
                    raise ValueError("invalid content")
                if finish is not None and (text or reasoning):raise ValueError("content after finish")
                if first is None and (text or reasoning):first=observed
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


def probe(port,key,ctx,near_limit=False,uncached=False,max_tokens=None,*,deadline_seconds=180,progress=None):
    if type(deadline_seconds) is not int or not 180 <= deadline_seconds <= 900:
        raise ValueError("probe deadline must be 180..900 seconds")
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
    maximum=(16 if near_limit else 64) if max_tokens is None else max_tokens
    if type(maximum) is not int or not 1<=maximum<=256:raise ValueError("output limit outside diagnostic range")
    if near_limit:messages,n=near_limit_messages(count,ctx,maximum)
    else:n=count(messages)
    if n+32+maximum>ctx:raise ValueError("invalid token budget")
    if progress is not None:
        progress(f"dispatch: prompt={n} tokens; output_limit={maximum}; SSE deadline={deadline_seconds}s")
    started=time.monotonic()
    body={"messages":messages,"stream":True,"max_tokens":maximum,"temperature":0,"stream_options":{"include_usage":True}}
    body["cache_prompt"]=not uncached
    try:
        with call("/v1/chat/completions",body,timeout=deadline_seconds) as stream:
            if stream.headers.get_content_type()!="text/event-stream":raise ValueError("unexpected SSE content type")
            evidence=stream_evidence(stream,started,maximum,deadline_seconds=deadline_seconds,strict_prompt_tokens=n)
    except TimeoutError as exc:
        raise TimeoutError(f"inference timeout: elapsed={time.monotonic()-started:.1f}s; "
                           f"deadline={deadline_seconds}s; prompt={n}; {exc}") from exc
    usage=evidence["usage"]
    if usage is None or usage["prompt_tokens"]!=n or not 0<usage["completion_tokens"]<=maximum:
        raise ValueError("real prompt/usage mismatch or missing usage")
    return {"context":ctx,"slots":1,"prompt_tokens":n,"output_limit":maximum,"contract":"PASS",
            "stream_deadline_seconds":deadline_seconds,"cache_prompt":not uncached,**evidence,
            "scope":"near-limit synthetic real inference; no physical GPU certification" if near_limit else "short synthetic prompt only; no capacity or GPU certification"}


def repeat_probe(port,key,ctx,near_limit=False,samples=3,warmup=False,probe_fn=probe):
    """Explicit sequential calibration of an already running trusted server."""
    if type(samples) is not int or not 1<=samples<=5 or type(warmup) is not bool:
        raise ValueError("samples must be 1..5; warmup is optional")
    if warmup:probe_fn(port,key,ctx,near_limit,uncached=True)
    rows=[probe_fn(port,key,ctx,near_limit,uncached=True) for _ in range(samples)]
    fields=("ttft_seconds","elapsed_seconds","end_to_end_tokens_per_second","server_decode_tokens_per_second")
    medians={}
    for field in fields:
        values=[row.get(field) for row in rows]
        medians[field]=statistics.median(values) if all(type(v) in (int,float) and math.isfinite(v) and v>=0 for v in values) else None
    return {"status":"REPEATED_CONTRACT_PASS","samples":samples,"warmup":warmup,"cache_prompt":False,
            "context":ctx,"records":rows,"medians":medians,
            "scope":"trusted localhost server; no GPU, hardware memory or power certification"}


def measure_cpu(port, key, *, screen=False, checkpoint=None):
    """Keep screening separate from the mandatory near-limit contract."""
    if screen:
        return {"status":"SCREEN_ONLY","near_limit":"NOT_RUN",
                "short":repeat_probe(port,key,8192,samples=3,warmup=True)}
    short=probe(port,key,8192)
    if checkpoint is not None:
        checkpoint({"status":"INCOMPLETE","short":short,"near_limit":"PENDING"})
    near=probe(port,key,8192,near_limit=True)
    return {"status":"CPU_LAB_PASS","short":short,"near_limit":near}


@contextmanager
def cpu_lab_session(directory,model):
    """Yield one authenticated loopback session and always reap the owned child."""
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
            identity = {"model_sha256": model_sha, "runtime_manifest_sha256": hashlib.sha256(reference.read_bytes()).hexdigest(), "context": 8192, "backend": "CPU"}
            yield port,key,identity,loaded,layout,lock
        finally:
            if child.poll() is None:
                child.terminate()
                try:child.wait(timeout=10)
                except subprocess.TimeoutExpired:child.kill();child.wait(timeout=10)

def run_cpu_lab(directory, model, *, propositional_callback=None, screen=False, checkpoint=None):
    """Start only the attested Windows CPU runtime in a disposable test account."""
    if screen and propositional_callback is not None:
        raise ValueError("screening cannot replace the full propositional LAB")
    with cpu_lab_session(directory,model) as (port,key,identity,loaded,layout,lock):
        def partial(record):
            if checkpoint is not None:
                checkpoint({**identity,"load_seconds":loaded,**record})
        result=measure_cpu(port,key,screen=screen,checkpoint=partial)
        if propositional_callback is not None:
            report = propositional_callback(port, key, identity)
            result["propositional_lab"] = {"status": report["status"], "metrics": report["metrics"]}
        return {**identity,**result,"model":lock["repository"],"license":lock["license"],
                "load_seconds":loaded,"layout":layout,"scope":"Synthetic Windows CPU LAB only; no certification or desktop E2E"}

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--port",type=int);p.add_argument("--context",type=int,default=8192)
    p.add_argument("--near-limit",action="store_true");p.add_argument("--samples",type=int,default=1);p.add_argument("--warmup",action="store_true");p.add_argument("--runtime-dir");p.add_argument("--model");p.add_argument("--isolated-lab",action="store_true");p.add_argument("--screen-short",action="store_true",help="CPU LAB: warmup and three short samples only, never a capacity PASS")
    p.add_argument("--short-receipt",type=pathlib.Path,help="New partial receipt before the near-limit phase")
    a=p.parse_args()
    if (a.screen_short or a.short_receipt) and (not a.runtime_dir or a.near_limit or (a.screen_short and a.short_receipt)):
        p.error("screen or partial receipt requires CPU LAB and mutually exclusive modes")
    if a.runtime_dir or a.model:
        if not (a.runtime_dir and a.model and a.isolated_lab) or a.port is not None or a.context!=8192 or a.samples!=1 or a.warmup:p.error("require explicit runtime, reviewed model and disposable 8192 LAB")
        def save_short(record):
            with a.short_receipt.open("x",encoding="utf-8") as stream:
                json.dump(record,stream,allow_nan=False,indent=2)
        result=run_cpu_lab(a.runtime_dir,a.model,screen=a.screen_short,
                           checkpoint=save_short if a.short_receipt else None)
    else:
        if a.port is None:p.error("require --port for an existing verified local server")
        key=getpass.getpass("Local server key: ")
        result=(repeat_probe(a.port,key,a.context,a.near_limit,a.samples,a.warmup)
                if a.samples!=1 or a.warmup else probe(a.port,key,a.context,a.near_limit))
    print(json.dumps(result,indent=2))
