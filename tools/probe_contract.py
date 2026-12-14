"""Explicit, localhost-only 8192 contract test for a trusted running server.
Does not spawn a process, change settings, download files or send private conversations."""
import argparse,getpass,json,urllib.request,urllib.error
def probe(port,key,ctx):
    if not 1<=port<=65535 or ctx not in (8192,16384,32768): raise ValueError("invalid port/context")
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
        if exc.code not in (401,403): raise
    else: raise ValueError("unauthenticated props accepted")
    props=read("/props")
    if props.get("default_generation_settings",{}).get("n_ctx")!=ctx or props.get("total_slots")!=1: raise ValueError("context or slot mismatch")
    messages=[{"role":"user","content":"Responde únicamente con una palabra: hola."}]
    prompt=read("/apply-template",{"messages":messages})["prompt"]
    tokens=read("/tokenize",{"content":prompt,"add_special":True,"parse_special":True})["tokens"]
    if not tokens or any(type(t) is not int or t<0 for t in tokens) or len(tokens)+32+64>ctx: raise ValueError("invalid token budget")
    done=False;finish=None;content=False;size=0
    with call("/v1/chat/completions",{"messages":messages,"stream":True,"max_tokens":64,"temperature":0}) as stream:
        for line in stream:
            size+=len(line)
            if size>1024*1024: raise ValueError("stream too large")
            if not line.startswith(b"data:"): continue
            raw=line[5:].strip()
            if raw==b"[DONE]": done=True;break
            event=json.loads(raw)
            if "error" in event: raise ValueError("inference error")
            for c in event.get("choices",[]):
                finish=c.get("finish_reason") or finish
                content=content or bool(c.get("delta",{}).get("content"))
    if not (done and finish and content): raise ValueError("incomplete stream")
    return {"context":ctx,"slots":1,"prompt_tokens":len(tokens),"finish_reason":finish,"contract":"PASS","scope":"short synthetic prompt only; no capacity or GPU certification"}
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--port",type=int,required=True);p.add_argument("--context",type=int,default=8192);a=p.parse_args()
    print(json.dumps(probe(a.port,getpass.getpass("Local server key: "),a.context),indent=2))
