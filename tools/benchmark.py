"""Run only against a deliberately started, trusted localhost llama-server.
Reports end-to-end and TTFT separately. No model downloads or automatic GPU stress."""
import argparse,json,time,urllib.request
def run(port,key):
    if not 1<=port<=65535: raise ValueError("invalid port")
    opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self,*args,**kwargs): return None
    opener=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect())
    req=urllib.request.Request(f"http://127.0.0.1:{port}/v1/chat/completions",data=json.dumps({"messages":[{"role":"user","content":"Explica brevemente qué es una variable."}],"stream":True,"max_tokens":128,"temperature":0}).encode(),headers={"Content-Type":"application/json","Authorization":"Bearer "+key})
    start=time.monotonic();first=None;done=False;usage=None
    with opener.open(req,timeout=180) as response:
        for line in response:
            if not line.startswith(b"data:"): continue
            data=line[5:].strip()
            if data==b"[DONE]": done=True;break
            x=json.loads(data)
            if x.get("usage"): usage=x["usage"]
            if any(c.get("delta",{}).get("content") for c in x.get("choices",[])) and first is None: first=time.monotonic()
    if not done or first is None: raise RuntimeError("incomplete stream")
    return {"ttft_seconds":first-start,"total_seconds":time.monotonic()-start,"usage":usage,"note":"No tok/s if server provides no token count; no VRAM measured."}
if __name__=="__main__":
    import getpass
    p=argparse.ArgumentParser();p.add_argument("--port",type=int,required=True);a=p.parse_args()
    print(json.dumps(run(a.port,getpass.getpass("Local server key: ")),indent=2))
