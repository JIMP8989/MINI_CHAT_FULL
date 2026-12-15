"""Native desktop certification on an explicitly disposable Windows user account."""
from __future__ import annotations

import contextlib
import ctypes
import json
import pathlib
import sqlite3
import subprocess
import tempfile
import time
from ctypes import wintypes

from desktop_smoke import (ELEMENT, port, request, session_payload, validate_session,
                           wait_for_app, WebDriverError, chat_digest)
from physical import passive_command


@contextlib.contextmanager
def session(exe, driver, native):
    p, q = port(), port()
    while p == q:
        q = port()
    with tempfile.TemporaryFile() as log:
        child = subprocess.Popen([str(driver), "--port", str(p), "--native-port", str(q),
                                  "--native-driver", str(native)], stdin=subprocess.DEVNULL,
                                 stdout=log, stderr=subprocess.STDOUT)
        sid = None
        try:
            deadline = time.monotonic()+30
            while True:
                if child.poll() is not None or time.monotonic() >= deadline:
                    raise RuntimeError("owned WebDriver unavailable")
                try:
                    if request(p, "GET", "/status", timeout=2).get("ready") is True:
                        break
                except OSError:
                    pass
                time.sleep(.25)
            sid, cap = validate_session(request(p, "POST", "/session", session_payload(exe), timeout=90))
            if cap.get("browserName") != "webview2":
                raise RuntimeError("not native WebView2")
            def call(method, path, body=None):
                return request(p, method, "/session/"+sid+path, body, timeout=240)
            wait_for_app(call)
            yield call
        finally:
            try:
                if sid:
                    try:
                        request(p, "DELETE", "/session/"+sid, timeout=10)
                    except (OSError, WebDriverError):
                        # A deliberately closed/crashed app can have no remaining session.
                        pass
            finally:
                if child.poll() is None:
                    child.terminate()
                    try:
                        child.wait(timeout=10)
                    except subprocess.TimeoutExpired:
                        child.kill()
                        child.wait(timeout=10)


def wait(predicate, label, seconds=200):
    until = time.monotonic()+seconds
    while time.monotonic() < until:
        if predicate():
            return
        time.sleep(.3)
    raise TimeoutError(label)


def generation(call, model, expected_sha, profile="cpu", layers=0, kv="f16"):
    """Real native IPC model admission and UI generation, not a guessed localhost port."""
    def element(selector):
        return "/element/" + call("POST", "/element", {"using": "css selector", "value": selector})[ELEMENT]
    def text(selector):
        return call("GET", element(selector)+"/text")
    def click(selector):
        call("POST", element(selector)+"/click", {})
    def fill(selector, value):
        call("POST", element(selector)+"/clear", {})
        call("POST", element(selector)+"/value", {"text": str(value)})
    click("#toggle")
    fill("#folder", model.parent)
    click("#scan")
    def enabled(selector):
        return call("GET", element(selector)+"/enabled")
    wait(lambda: enabled("#scan"), "model scan", 45)
    from desktop_smoke import matching_model_options
    options = call("POST", "/execute/sync", {"script":
        "return Array.from(document.querySelectorAll('#models option')).map(o=>({value:o.value,disabled:o.disabled}));",
        "args": []})
    matches = matching_model_options(options, model)
    if len(matches) != 1:
        raise RuntimeError("reviewed model not uniquely selectable")
    call("POST", "/execute/sync", {"script": """
        const select=document.querySelector('#models');select.value=arguments[0];
        select.dispatchEvent(new Event('change',{bubbles:true}));
        document.querySelector('#context').value='8192';
        const gpu=document.querySelector('#gpu');gpu.value=arguments[1];
        gpu.dispatchEvent(new Event('change',{bubbles:true}));
        document.querySelector('#kv').value=arguments[2];
        """, "args": [matches[0], profile, 'yes' if kv == 'q8_0' else 'no']})
    if not call("GET", element("#advancedSettings")+"/property/open"):
        click("#advancedSettings > summary")
    if profile == "gpu":
        fill("#layers", layers)
    fill("#max", 16)
    fill("#temp", 0)
    # Exercise the actual native filter without changing the admitted reference.
    fill("#modelSearch", "__mcf_no_match__")
    if not call("POST", "/execute/sync", {"script":
            "const s=document.querySelector('#models');return s.value===arguments[0] && s.selectedOptions[0]?.hidden===false && document.querySelector('#modelCount').textContent.startsWith('0 de');",
            "args": [matches[0]]}):
        raise RuntimeError("catalog filter changed admitted selection")
    call("POST", "/execute/sync", {"script":
        "const e=document.querySelector('#modelSearch');e.value='';e.dispatchEvent(new Event('input',{bubbles:true}));", "args": []})
    click("#load")
    wait(lambda: text("#engineState") == "Motor listo", "model ready")
    if not call("GET", element("#loadProgress")+"/property/hidden") or not call("GET", element("#contextMeter")+"/property/hidden"):
        raise RuntimeError("load progress or context evidence remained stale")
    if "8192 tokens" not in text("#active") or expected_sha not in call("GET", element("#active")+"/property/title"):
        raise RuntimeError("effective native context/model mismatch")
    click("#new")
    fill("#prompt", "Responde en una palabra: hola.")
    click("#send")
    wait(lambda: text("#status").startswith("Respuesta guardada"), "completed native generation")
    if not call("POST", "/execute/sync", {"script":
        "return document.querySelectorAll('.msg.assistant[data-raw]').length===1 && Boolean(document.querySelector('.msg.assistant[data-raw]')?.dataset.raw.trim());",
        "args": []}):
        raise RuntimeError("no complete native assistant response")
    if call("GET", element("#contextMeter")+"/property/hidden") or "entrada / 8192" not in text("#budget"):
        raise RuntimeError("native generation budget not represented")
    if ("GPU " if profile == "gpu" else "CPU") not in text("#active"):
        raise RuntimeError("native requested profile mismatch")
    return {"model_sha256": expected_sha, "context": 8192, "completed": True, "requested_profile": profile,
            "catalog_filter_preserved": True, "native_budget_visible": True,
            "scope": "real UI and native IPC; no fabricated token counts"}


def reject_missing_runtime(call, model):
    """Require the actual product runtime check, not merely a failed UI launch."""
    rejected = call("POST", "/execute/async", {"script": """
        const folder=arguments[0],path=arguments[1],done=arguments[arguments.length-1];
        const invoke=window.__TAURI__.core.invoke;
        (async()=>{
          let missing=false;
          try{await invoke('load_model',{operationId:crypto.randomUUID(),onProgress:new window.__TAURI__.core.Channel(),folder,path,
            profile:{context:8192,gpu:false,layers:0,quant_kv:false}});}
          catch(error){missing=String(error).includes('Falta runtime oficial');}
          const active=await invoke('current_model');
          done({runtime_rejected:missing,engine_unloaded:active===null});
        })().catch(()=>done({runtime_rejected:false,engine_unloaded:false}));
        """, "args": [str(model.parent), str(model)]})
    if rejected != {"runtime_rejected": True, "engine_unloaded": True}:
        raise RuntimeError("candidate did not explicitly reject its missing runtime")
    return rejected


def process_rows():
    raw = passive_command(
        "@(Get-CimInstance Win32_Process | Where-Object {$_.Name -in "
        "@('mini-chat-full.exe','llama-server.exe')} | Select-Object "
        "ProcessId,ParentProcessId,ExecutablePath,CreationDate) | ConvertTo-Json -Depth 4 -Compress")
    value = json.loads(raw or "[]")
    return value if isinstance(value, list) else [value]


def exact(rows, path):
    found = []
    for row in rows:
        p = row.get("ExecutablePath")
        if p:
            try:
                if pathlib.Path(p).samefile(path):
                    found.append(row)
            except OSError:
                continue
    if len(found) != 1:
        raise RuntimeError("expected one exact LAB process")
    return found[0]


@contextlib.contextmanager
def owned_handle(row, path, terminate=False):
    """Pin the process object, and validate its exact executable after opening."""
    k = ctypes.WinDLL("kernel32", use_last_error=True)
    k.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
    k.OpenProcess.restype = wintypes.HANDLE
    k.QueryFullProcessImageNameW.argtypes = [wintypes.HANDLE, wintypes.DWORD, wintypes.LPWSTR,
                                           ctypes.POINTER(wintypes.DWORD)]
    k.QueryFullProcessImageNameW.restype = wintypes.BOOL
    k.CloseHandle.argtypes = [wintypes.HANDLE]
    k.WaitForSingleObject.argtypes = [wintypes.HANDLE, wintypes.DWORD]
    k.WaitForSingleObject.restype = wintypes.DWORD
    k.TerminateProcess.argtypes = [wintypes.HANDLE, wintypes.UINT]
    k.TerminateProcess.restype = wintypes.BOOL
    handle = k.OpenProcess(0x1000 | 0x100000 | (1 if terminate else 0), False, row["ProcessId"])
    if not handle:
        raise OSError("cannot pin LAB process")
    try:
        buf = ctypes.create_unicode_buffer(32768)
        size = wintypes.DWORD(len(buf))
        if not k.QueryFullProcessImageNameW(handle, 0, buf, ctypes.byref(size)) or not pathlib.Path(buf.value).samefile(path):
            raise RuntimeError("process identity changed")
        current = exact(process_rows(), path)
        if current["ProcessId"] != row["ProcessId"] or current["CreationDate"] != row["CreationDate"]:
            raise RuntimeError("process generation changed")
        yield k, handle
    finally:
        k.CloseHandle(handle)


def lifecycle(exe, driver, native, model, sha, crash, engine_crash=False):
    engine = exe.parent/"runtime/cpu/llama-server.exe"
    # A new, unique staged version must have no already-running process.
    def ensure_absent(path):
        for row in process_rows():
            image = row.get("ExecutablePath")
            if image and pathlib.Path(image).exists() and pathlib.Path(image).samefile(path):
                raise RuntimeError("LAB process already exists")
    ensure_absent(exe)
    ensure_absent(engine)
    with session(exe, driver, native) as call:
        result = generation(call, model, sha)
        rows = process_rows()
        parent, child = exact(rows, exe), exact(rows, engine)
        if child["ParentProcessId"] != parent["ProcessId"]:
            raise RuntimeError("engine not a direct child of exact LAB app")
        with owned_handle(parent, exe, terminate=crash) as (k, ph):
            with owned_handle(child, engine, terminate=engine_crash) as (_, ch):
                started = time.monotonic()
                if engine_crash:
                    if not k.TerminateProcess(ch, 102) or k.WaitForSingleObject(ch, 20000) != 0:
                        raise RuntimeError("owned engine crash failed")
                    if k.WaitForSingleObject(ph, 0) != 258:  # WAIT_TIMEOUT: app still running
                        raise RuntimeError("app exited along with its engine")
                    state = call("POST", "/execute/async", {"script": """
                        const folder=arguments[0],path=arguments[1],done=arguments[arguments.length-1];
                        const invoke=window.__TAURI__.core.invoke;
                        (async()=>{
                          const empty=(await invoke('current_model'))===null;
                          const ready=await invoke('load_model',{operationId:crypto.randomUUID(),onProgress:new window.__TAURI__.core.Channel(),folder,path,
                            profile:{context:8192,gpu:false,layers:0,quant_kv:false}});
                          await invoke('unload');
                          done({empty,sha:ready.sha256,context:ready.context,unloaded:(await invoke('current_model'))===null});
                        })().catch(()=>done({empty:false}));
                        """, "args": [str(model.parent), str(model)]})
                    if state != {"empty": True, "sha": sha, "context": 8192, "unloaded": True}:
                        raise RuntimeError("native recovery/reload after engine crash was not confirmed")
                    result.update({"mode": "engine_crash", "owned_engine_exited": True,
                                   "native_reload_confirmed": True, "elapsed_seconds": time.monotonic()-started})
                    return result
                if crash:
                    # Deliberate crash only on the pinned handle of our disposable candidate.
                    if not k.TerminateProcess(ph, 101):
                        raise OSError("owned LAB crash failed")
                else:
                    # W3C close the last verified native window; no process-wide kill.
                    call("DELETE", "/window")
                if k.WaitForSingleObject(ph, 20000) != 0 or k.WaitForSingleObject(ch, 20000) != 0:
                    raise RuntimeError("owned application or sidecar remained alive")
                result.update({"mode": "crash" if crash else "clean",
                               "owned_app_exited": True, "owned_engine_exited": True,
                               "elapsed_seconds": time.monotonic()-started})
        return result


def snapshot_db(path):
    """Read-only consistent SQLite backup of synthetic LAB data, then structural hashes."""
    if not path.is_file() or path.is_symlink():
        raise RuntimeError("LAB database absent")
    with contextlib.closing(sqlite3.connect(path.resolve().as_uri()+"?mode=ro", uri=True, timeout=5)) as source:
        with contextlib.closing(sqlite3.connect(":memory:")) as copy:
            deadline = time.monotonic()+30
            def progress(_status, _remaining, _total):
                if time.monotonic() >= deadline:
                    raise TimeoutError("LAB SQLite backup timed out")
            source.backup(copy, pages=128, progress=progress)
            if copy.execute("PRAGMA integrity_check").fetchall() != [("ok",)]:
                raise RuntimeError("SQLite integrity check failed")
            if copy.execute("PRAGMA foreign_key_check").fetchall():
                raise RuntimeError("SQLite foreign key check failed")
            rows = copy.execute("SELECT id,title,body FROM chats ORDER BY id LIMIT 1001").fetchall()
            if len(rows) > 1000:
                raise RuntimeError("synthetic LAB history exceeds bounds")
            if not rows:
                raise RuntimeError("synthetic history missing")
            chats = {}
            for chat_id, title, body in rows:
                value = json.loads(body)
                # Current schema stores JSON messages in body.
                messages = value if isinstance(value, list) else value["messages"]
                chats[chat_id] = chat_digest({"id": chat_id, "title": title, "messages": messages})
            catalog = {}
            if copy.execute("SELECT count(*) FROM sqlite_master WHERE type='table' AND name='model_catalog_v1'").fetchone()[0] == 1:
                entries = copy.execute("SELECT id,path,sha256 FROM model_catalog_v1 ORDER BY id LIMIT 257").fetchall()
                if len(entries) > 256:
                    raise RuntimeError("LAB model catalog exceeds bounds")
                import hashlib
                for model_id, path, sha in entries:
                    # Last selected profile and updated timestamp may legitimately change on rollback.
                    catalog[model_id] = {"model_sha256": sha, "path_sha256": hashlib.sha256(path.encode()).hexdigest()}
            return {"integrity": True, "foreign_keys": True, "chats": chats,
                    "schema": copy.execute("PRAGMA user_version").fetchone()[0], "catalog": catalog}


def preserves(before, after):
    return (bool(before["chats"]) and before["schema"] == after["schema"]
            and all(after["chats"].get(k) == v for k, v in before["chats"].items())
            and all(after["catalog"].get(k) == v for k, v in before["catalog"].items()))
