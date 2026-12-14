"""Bounded benchmark for an explicitly started trusted localhost llama-server.
No downloads, launch, credentials in argv, automatic stress or external connections."""
import argparse,getpass,json,time,urllib.request
MAX_STREAM=8*1024*1024
MAX_LINE=1024*1024
def parse_stream(response,started,max_tokens=128,clock=time.monotonic):
    first=None;usage=None;finish=None;done=False;total=0;lines=[]
    while True:
        if clock()-started>180:raise TimeoutError("benchmark deadline exceeded")
        line=response.readline(MAX_LINE+1)
        if not line:break
        total+=len(line)
        if len(line)>MAX_LINE or total>MAX_STREAM:raise ValueError("SSE exceeds limits")
        if line in (b"\n",b"\r\n"):
            if not lines:continue
            data=b"\n".join(lines);lines=[]
            if data==b"[DONE]":done=True;break
            x=json.loads(data)
            if not isinstance(x,dict) or "error" in x:raise ValueError("invalid server event")
            u=x.get("usage")
            if isinstance(u,dict) and u.get("completion_tokens") is not None:
                n=u["completion_tokens"]
                if type(n) is not int or not 0<=n<=max_tokens:raise ValueError("invalid token usage")
                usage=n
            for c in x.get("choices",[]):
                if c.get("finish_reason"):finish=c["finish_reason"]
                d=c.get("delta") or {}
                if first is None and (d.get("content") or d.get("reasoning_content")):first=clock()
        elif line.startswith(b"data:"):
            data=line[5:].rstrip(b"\r\n")
            if data.startswith(b" "):data=data[1:]
            lines.append(data)
    if not done or first is None or not finish:raise RuntimeError("incomplete stream")
    elapsed=clock()-started
    return {"ttft_seconds":first-started,"total_seconds":elapsed,"completion_tokens":usage,
            "end_to_end_tokens_per_second":usage/elapsed if usage is not None and elapsed>0 else None,
            "finish_reason":finish,"decode_tokens_per_second":None,"note":"No chunk-based token estimates; no hardware measurements."}
def run(port,key,max_tokens=128):
    if type(port) is not int or not 1<=port<=65535:raise ValueError("invalid port")
    if type(max_tokens) is not int or not 1<=max_tokens<=256:raise ValueError("max_tokens outside benchmark limit")
    if not key or "\r" in key or "\n" in key:raise ValueError("invalid key")
    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self,*args,**kwargs):return None
    opener=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect())
    req=urllib.request.Request(f"http://127.0.0.1:{port}/v1/chat/completions",
       data=json.dumps({"messages":[{"role":"user","content":"Explica brevemente qué es una variable."}],
       "stream":True,"max_tokens":max_tokens,"temperature":0,"stream_options":{"include_usage":True}}).encode(),
       headers={"Content-Type":"application/json","Authorization":"Bearer "+key})
    started=time.monotonic()
    with opener.open(req,timeout=15) as response:return parse_stream(response,started,max_tokens)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--port",type=int,required=True);p.add_argument("--max-tokens",type=int,default=128);a=p.parse_args()
    print(json.dumps(run(a.port,getpass.getpass("Local server key: "),a.max_tokens),indent=2))
