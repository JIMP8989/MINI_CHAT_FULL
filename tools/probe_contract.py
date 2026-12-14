"""Explicit, localhost-only 8192 contract test for a trusted running server.
Does not spawn a process, change settings, download files or send private conversations."""
import argparse,getpass,json,urllib.request,urllib.error

MAX_STREAM=1024*1024
MAX_LINE=256*1024
def stream_result(stream):
    """Require a complete bounded SSE response containing visible model text."""
    size=0;pending=[];finish=None;content=False
    while True:
        line=stream.readline(MAX_LINE+1)
        if not line:break
        size+=len(line)
        if size>MAX_STREAM or len(line)>MAX_LINE:raise ValueError("stream too large")
        if line in (b"\n",b"\r\n"):
            if not pending:continue
            raw=b"\n".join(pending);pending=[]
            if raw==b"[DONE]":
                if not finish or not content:raise ValueError("incomplete stream")
                return finish
            event=json.loads(raw)
            if not isinstance(event,dict) or "error" in event:raise ValueError("inference error")
            choices=event.get("choices")
            if not isinstance(choices,list):raise ValueError("invalid choices")
            for choice in choices:
                if not isinstance(choice,dict) or choice.get("index",0)!=0:raise ValueError("invalid choice")
                delta=choice.get("delta",{})
                if not isinstance(delta,dict):raise ValueError("invalid delta")
                text=delta.get("content")
                if text is not None and not isinstance(text,str):raise ValueError("invalid content")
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

def probe(port,key,ctx):
    if type(port) is not int or not 1<=port<=65535 or ctx not in (8192,16384,32768): raise ValueError("invalid port/context")
    if not isinstance(key,str) or not key or "\r" in key or "\n" in key:raise ValueError("invalid key")
    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self,*a,**k): return None
    opener=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect())
    def call(route,payload=None,authenticated=True):
        headers={"Content-Type":"application/json"}
        if authenticated: headers["Authorization"]="Bearer "+key
        req=urllib.request.Request(f"http://127.0.0.1:{port}"+route,data=None if payload is None else json.dumps(payload).encode(),headers=headers)
        return opener.open(req,timeout=30)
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
    messages=[{"role":"user","content":"Responde únicamente con una palabra: hola."}]
    prompt=read("/apply-template",{"messages":messages})["prompt"]
    tokens=read("/tokenize",{"content":prompt,"add_special":True,"parse_special":True})["tokens"]
    if not tokens or any(type(t) is not int or t<0 for t in tokens) or len(tokens)+32+64>ctx: raise ValueError("invalid token budget")
    with call("/v1/chat/completions",{"messages":messages,"stream":True,"max_tokens":64,"temperature":0}) as stream:
        finish=stream_result(stream)
    return {"context":ctx,"slots":1,"prompt_tokens":len(tokens),"finish_reason":finish,"contract":"PASS","scope":"short synthetic prompt only; no capacity or GPU certification"}
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--port",type=int,required=True);p.add_argument("--context",type=int,default=8192);a=p.parse_args()
    print(json.dumps(probe(a.port,getpass.getpass("Local server key: "),a.context),indent=2))
