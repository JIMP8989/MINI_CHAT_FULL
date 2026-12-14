"""Desktop smoke against the project's own Tauri executable on a disposable Windows LAB.
Requires trusted tauri-driver and a matching native Edge driver already installed.
Uses W3C WebDriver directly; no npm dependencies or real GGUF claims."""
import argparse,hashlib,json,pathlib,re,socket,subprocess,sys,tempfile,time,urllib.request,urllib.error,urllib.parse,uuid
ROOT=pathlib.Path(__file__).resolve().parents[2]
ELEMENT="element-6066-11e4-a52e-4f735466cecf"
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*a,**kw):return None
def port():
    with socket.socket() as s:s.bind(("127.0.0.1",0));return s.getsockname()[1]
MAX_RESPONSE = 2 * 1024 * 1024
OWN_APP_ORIGINS = {"http://tauri.localhost", "https://tauri.localhost", "tauri://localhost"}


class WebDriverError(RuntimeError):
    def __init__(self, status, error, message):
        self.status, self.error = status, error
        super().__init__(f"WebDriver HTTP {status}: {error}: {message}")


def app_origin(url):
    if not isinstance(url, str):
        return None
    try:
        parsed = urllib.parse.urlsplit(url)
    except ValueError:
        return None
    origin = f"{parsed.scheme}://{parsed.netloc}"
    return origin if origin in OWN_APP_ORIGINS else None


def wait_for_app(call, timeout=45, clock=time.monotonic, pause=time.sleep):
    """Select the real local app document; never navigate or run script on unrelated pages."""
    end = clock() + timeout
    last = {"windows": 0, "app_origin": False, "document_ready": False,
            "title_matches": False, "prompt_present": False, "native_bridge": False}
    while clock() < end:
        try:
            handles = call("GET", "/window/handles")
            if not isinstance(handles, list) or len(handles) > 16 or any(
                not isinstance(handle, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,128}", handle)
                for handle in handles
            ):
                raise RuntimeError("invalid WebDriver window handles")
            last["windows"] = len(handles)
            for handle in handles:
                if clock() >= end:
                    break
                try:
                    call("POST", "/window", {"handle": handle})
                    if app_origin(call("GET", "/url")) is None:
                        continue
                    last["app_origin"] = True
                    state = call("POST", "/execute/sync", {"script":
                        "return {document_ready: document.readyState === 'complete',"
                        "title_matches: document.title === 'MINI CHAT FULL',"
                        "prompt_present: document.getElementById('prompt') !== null,"
                        "native_bridge: typeof window.__TAURI__?.core?.invoke === 'function'};",
                        "args": []})
                    if not isinstance(state, dict):
                        raise RuntimeError("invalid app readiness response")
                    for key in ("document_ready", "title_matches", "prompt_present", "native_bridge"):
                        last[key] = state.get(key) is True
                    if all(last[key] for key in ("document_ready", "title_matches", "prompt_present", "native_bridge")):
                        print(json.dumps({"stage": "app document readiness", "status": "PASS", **last}),
                              file=sys.stderr)
                        return
                except WebDriverError as exc:
                    if exc.error not in ("no such window", "stale element reference"):
                        raise
        except WebDriverError as exc:
            if exc.error not in ("no such window", "stale element reference"):
                raise
        pause(.5)
    raise TimeoutError("Expected local MINI CHAT FULL document did not become ready: " + json.dumps(last))

def decode_response(response, status):
    """Validate a bounded W3C response; retain diagnostics without treating errors as success."""
    raw = response.read(MAX_RESPONSE + 1)
    if len(raw) > MAX_RESPONSE:
        raise RuntimeError(f"WebDriver HTTP {status}: response exceeds limit")
    try:
        envelope = json.loads(raw)
    except (ValueError, UnicodeError) as exc:
        raise RuntimeError(f"WebDriver HTTP {status}: invalid JSON") from exc
    if not isinstance(envelope, dict) or "value" not in envelope:
        raise RuntimeError(f"WebDriver HTTP {status}: missing W3C value")
    value = envelope["value"]
    if not 200 <= status < 300 or (isinstance(value, dict) and value.get("error")):
        # Keep only bounded error fields in disposable LAB logs, never the full response/stacktrace.
        details = value if isinstance(value, dict) else {}
        error = " ".join(str(details.get("error", "unknown error"))[:160].split())
        message = " ".join(str(details.get("message", ""))[:800].split())
        raise WebDriverError(status, error, message)
    return value

def request(p,method,path,body=None,timeout=15):
    op=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect())
    req=urllib.request.Request(f"http://127.0.0.1:{p}"+path,method=method,
        data=None if body is None else json.dumps(body).encode(),headers={"Content-Type":"application/json"})
    try:
        with op.open(req,timeout=timeout) as response:
            return decode_response(response, response.status)
    except urllib.error.HTTPError as exc:
        # HTTPError is also a response stream. Read the bounded W3C error
        # before closing it so a failed session retains its actual cause.
        with exc:
            return decode_response(exc, exc.code)
def validate_profile(model,profile,layers):
    if profile not in ("cpu","gpu") or type(layers) is not int:raise ValueError("invalid profile")
    if profile=="cpu" and layers!=0:raise ValueError("CPU requires zero GPU layers")
    if profile=="gpu" and (model is None or not 1<=layers<=128):raise ValueError("GPU requires explicit GGUF and layers 1..128")

def session_payload(exe):
    """Send the native Tauri capability in a W3C New Session payload."""
    return {"capabilities": {"alwaysMatch": {"browserName": "wry",
            "tauri:options": {"application": str(exe), "args": [], "webviewOptions": {}}}, "firstMatch": [{}]}}


def validate_session(value):
    if not isinstance(value, dict):
        raise RuntimeError("invalid WebDriver session envelope")
    sid = value.get("sessionId")
    if not isinstance(sid, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,128}", sid):
        raise RuntimeError("invalid WebDriver session ID")
    caps = value.get("capabilities")
    if not isinstance(caps, dict):
        raise RuntimeError("missing WebDriver session capabilities")
    return sid, caps


def log_tail(stream, limit=8192):
    """Read only a bounded tail of the disposable driver diagnostic stream."""
    stream.flush()
    end = stream.seek(0, 2)
    stream.seek(max(0, end - limit))
    return stream.read(limit).decode("utf-8", errors="replace")


def run(exe,driver,native,model=None,profile="cpu",layers=0):
    validate_profile(model,profile,layers)
    model_sha=None
    if model is not None:
        model=pathlib.Path(model).resolve(strict=True)
        if not model.is_file() or model.suffix.lower()!=".gguf":raise ValueError("explicit GGUF required")
        with model.open("rb") as stream:model_sha=hashlib.file_digest(stream,"sha256").hexdigest()
    exe,driver,native=map(lambda p:pathlib.Path(p).resolve(strict=True),(exe,driver,native))
    if exe.name.lower()!="mini-chat-full.exe" or driver.name.lower()!="tauri-driver.exe" or native.name.lower()!="msedgedriver.exe":raise ValueError("unexpected executable name")
    p,q=port(),port()
    while p==q:q=port()
    diagnostics = tempfile.TemporaryFile(mode="w+b")
    try:
        child=subprocess.Popen([str(driver),"--port",str(p),"--native-port",str(q),"--native-driver",str(native)],stdin=subprocess.DEVNULL,stdout=diagnostics,stderr=subprocess.STDOUT)
    except BaseException:
        diagnostics.close()
        raise
    sid=None;checks=[]
    stage="driver readiness"
    try:
        deadline=time.monotonic()+25
        while True:
            if child.poll() is not None:raise RuntimeError("tauri-driver exited")
            try:
                status = request(p,"GET","/status",timeout=2)
                if isinstance(status, dict) and status.get("ready") is True:
                    break
            except OSError:
                pass
            if time.monotonic()>deadline:raise TimeoutError("driver not ready")
            time.sleep(.25)
        stage = "W3C session creation"
        v = request(p,"POST","/session",session_payload(exe),timeout=90)
        sid, capabilities = validate_session(v)
        print(json.dumps({"stage": stage, "status": "PASS", "capability_keys": sorted(capabilities),
                          "browser_name": str(capabilities.get("browserName", ""))[:80],
                          "browser_version": str(capabilities.get("browserVersion", ""))[:80]}), file=sys.stderr)
        stage = "app document readiness"
        base="/session/"+sid
        def call(method,path,body=None):return request(p,method,base+path,body)
        if capabilities.get("browserName") != "webview2":raise RuntimeError("Expected native WebView2 session")
        wait_for_app(call)
        stage = "native desktop assertions"
        def element(selector):
            return "/element/"+call("POST","/element",{"using":"css selector","value":selector})[ELEMENT]
        def visible(selector):return call("GET",element(selector)+"/displayed")
        def enabled(selector):return call("GET",element(selector)+"/enabled")
        def click(selector):call("POST",element(selector)+"/click",{})
        def text(selector):return call("GET",element(selector)+"/text")
        def check(name,value):
            if not value:raise AssertionError(name)
            checks.append(name)
        check("startup_prompt",visible("#prompt"))
        check("model_not_loaded","Sin modelo" in text("#active"))
        check("send_disabled_without_model",not enabled("#send"))
        check("stop_disabled_without_operation",not enabled("#stop"))
        check("context_minimum",call("GET",element("#context")+"/property/value")=="8192")
        click("#toggle");check("settings_hidden",not visible("#settings"))
        click("#toggle");check("settings_visible",visible("#settings"))
        click("#theme");click("#theme");check("theme_toggle_roundtrip",visible("#prompt"))
        click("#new");check("new_chat",visible("#welcome"))
        check("backup_controls",visible("#backup") and visible("#restoreHistory"))
        check("native_ipc",call("POST","/execute/sync",{"script":"return typeof window.__TAURI__?.core?.invoke === 'function';","args":[]}) is True)
        def fill(selector,value):
            path=element(selector);call("POST",path+"/clear",{});call("POST",path+"/value",{"text":str(value)})
        def wait_for(predicate,label,timeout=180):
            until=time.monotonic()+timeout
            while time.monotonic()<until:
                if predicate():return
                time.sleep(.25)
            raise AssertionError(label+": "+text("#status"))
        # Exercise the real Tauri commands and SQLite through the desktop WebView.
        # No clipboard or mocked native bridge; the fixture is disposable synthetic text.
        stage = "portable JSON native IPC and visible history"
        fixture={"version":1,"id":str(uuid.uuid4()),"title":"MCF LAB "+uuid.uuid4().hex,
                 "messages":[{"role":"user","content":"¿Unicode válido?"},{"role":"assistant","content":"Texto <b>inerte</b> — sí."}]}
        portable=call("POST","/execute/async",{"script":"""
            const fixture=arguments[0], done=arguments[arguments.length-1];
            (async()=>{
              const invoke=window.__TAURI__.core.invoke;
              const one=await invoke('import_chat_json',{raw:JSON.stringify(fixture)});
              const exported=JSON.parse(await invoke('export_chat_json',{id:one.id}));
              const two=await invoke('import_chat_json',{raw:JSON.stringify(exported)});
              let rejected=false;
              try {await invoke('import_chat_json',{raw:'{"version":2}'});} catch (_) {rejected=true;}
              const original=await invoke('get_chat',{id:one.id});
              done({one,two,exported,original,rejected});
            })().catch(error=>done({error:String(error)}));
        ""","args":[fixture]})
        check("json_native_roundtrip",isinstance(portable,dict) and "error" not in portable)
        check("import_independent_ids",portable["one"]["id"]!=fixture["id"] and portable["one"]["id"]!=portable["two"]["id"])
        check("json_unicode_roundtrip",portable["exported"]["messages"]==fixture["messages"] and portable["original"]["messages"]==fixture["messages"])
        check("json_invalid_rejected",portable["rejected"] is True)
        fill("#historySearch",fixture["title"])
        wait_for(lambda:call("POST","/execute/sync",{"script":"return Array.from(document.querySelectorAll('#history button')).filter(b=>b.textContent===arguments[0]).length === 2;","args":[fixture["title"]]}),"two independent history copies",30)
        click("#history > div > button:first-child")
        wait_for(lambda:call("POST","/execute/sync",{"script":"return document.querySelector('.msg.assistant')?.dataset.raw===arguments[0];","args":[fixture["messages"][1]["content"]]}),"rendered SQLite conversation",30)
        check("imported_content_inert",call("POST","/execute/sync",{"script":"return document.querySelector('.msg.assistant b')===null;","args":[]}) is True)
        check("both_history_copies_visible",True)
        call("POST",element("#historySearch")+"/clear",{})
        wait_for(lambda:enabled("#new"),"history loaded",30);click("#new")
        check("new_after_import",visible("#welcome"))
        stage="native desktop inference"
        if model is not None:
            fill("#folder",model.parent);click("#scan")
            wait_for(lambda:enabled("#scan"),"scan completed",30)
            options=call("POST","/execute/sync",{"script":"return Array.from(document.querySelectorAll('#models option')).map(o=>({value:o.value,disabled:o.disabled}));","args":[]})
            matches=[o["value"] for o in options if not o["disabled"] and pathlib.Path(o["value"]).name==model.name]
            check("model_admitted",len(matches)==1)
            call("POST","/execute/sync",{"script":"document.querySelector('#models').value=arguments[0];document.querySelector('#context').value='8192';document.querySelector('#gpu').value=arguments[1];document.querySelector('#kv').value='no';","args":[matches[0],profile]})
            fill("#layers",layers);fill("#max","64");fill("#temp","0")
            click("#load")
            wait_for(lambda:enabled("#send"),"requested profile load confirmed",200)
            check("effective_8192","8192 tokens" in text("#active"))
            active_title=call("GET",element("#active")+"/property/title")
            check("model_sha_matches_local_file",model_sha in active_title)
            check("requested_profile",("GPU " if profile=="gpu" else "CPU") in text("#active"))
            fill("#prompt","Responde brevemente: ¿cuánto es 2 + 2?");click("#send")
            wait_for(lambda:text("#status").startswith("Finalizado:"),"first turn completed",180)
            reply=call("POST","/execute/sync",{"script":"return document.querySelector('.msg.assistant')?.dataset.raw || '';","args":[]})
            check("nonempty_final_response",bool(reply.strip()))
            check("real_token_budget","entrada / 8192" in text("#budget"))
            fill("#prompt","Explica tu respuesta en una frase.");click("#send")
            wait_for(lambda:text("#status").startswith("Finalizado:"),"second turn completed",180)
            check("two_assistant_turns",call("POST","/execute/sync",{"script":"return document.querySelectorAll('.msg.assistant[data-raw]').length;","args":[]})==2)
            click("#toggle");click("#unload")
            wait_for(lambda:"Sin modelo" in text("#active"),"unload completed",30)
            check("send_disabled_after_unload",not enabled("#send"))
        return {"status":"PASS","checks":checks,"model_sha256":model_sha,
                "requested_profile":profile,"requested_gpu_layers":layers,
                "scope":"desktop inference with explicitly supplied GGUF; GPU execution not independently proven" if model is not None else "native desktop smoke with disposable synthetic JSON/SQLite records, no model"}
    except Exception:
        print(json.dumps({"status": "FAIL", "stage": stage, "driver_returncode": child.poll(),
                          "passed_checks": checks}), file=sys.stderr)
        raise
    finally:
        try:
            if sid:request(p,"DELETE","/session/"+sid,timeout=10)
        finally:
            try:
                if child.poll() is None:
                    child.terminate()
                    try:child.wait(timeout=10)
                    except subprocess.TimeoutExpired:child.kill();child.wait(timeout=10)
                tail = log_tail(diagnostics)
                if tail:
                    print("Driver diagnostics (bounded tail):\n" + tail, file=sys.stderr)
            finally:
                diagnostics.close()
if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("--exe",required=True);ap.add_argument("--driver",required=True);ap.add_argument("--native-driver",required=True);ap.add_argument("--isolated-lab",action="store_true",required=True)
    ap.add_argument("--model",help="Explicit local GGUF; only in disposable LAB");ap.add_argument("--profile",choices=("cpu","gpu"),default="cpu");ap.add_argument("--layers",type=int,default=0);a=ap.parse_args();print(json.dumps(run(a.exe,a.driver,a.native_driver,a.model,a.profile,a.layers),ensure_ascii=False,indent=2))
