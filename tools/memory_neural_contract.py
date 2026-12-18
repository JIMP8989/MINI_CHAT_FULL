"""Offline diagnostic of the actual MCF neural model contracts.

No download, mock inference, promotion, or edit of production locks. CPU-only
Windows llama.cpp runtime is verified with the existing MCF runtime inventory.
An independent NLI export can be exercised using optional local ONNX Runtime
and tokenizers. A PASS is only an inference-contract smoke test on synthetic
Spanish examples, not an accepted model, autonomous memory or hardware gate.
"""
import argparse
import hashlib
import http.client
import json
import math
import os
from pathlib import Path
import re
import secrets
import socket
import subprocess
import sys
import threading
import time

EMBEDDING_SHA256 = "a0e820fb3f8f448d3582862f9161bfaf58a63f89b46353f061e017597655821c"
EMBEDDING_SOURCE = ("https://huggingface.co/Qwen/Qwen3-Embedding-0.6B-GGUF/blob/"
                    "71a379860247873620c83349673f4bcbdbc24922/Qwen3-Embedding-0.6B-Q8_0.gguf")
EMBEDDING_SOURCES = {
    EMBEDDING_SHA256: EMBEDDING_SOURCE,
    "06507c7b42688469c4e7298b0a1e16deff06caf291cf0a5b278c308249c3e439":
        "https://huggingface.co/Qwen/Qwen3-Embedding-0.6B-GGUF/blob/"
        "370f27d7550e0def9b39c1f16d3fbaa13aa67728/Qwen3-Embedding-0.6B-Q8_0.gguf",
}
GGML_RERANKER_SHA256 = "22c9979ce4fbcdc5acdc310c6641c32797eff1aa980b8f7a2db8a8ea23429a48"
GGML_RERANKER_SOURCE = ("https://huggingface.co/ggml-org/Qwen3-Reranker-0.6B-Q8_0-GGUF/blob/"
                        "a02f48bb4f057028298c21fa033da2b30d7742d5/qwen3-reranker-0.6b-q8_0.gguf")
RERANKER_SOURCE = "https://huggingface.co/Qwen/Qwen3-Reranker-0.6B"
NLI_SOURCE = "https://huggingface.co/MoritzLaurer/mDeBERTa-v3-base-mnli-xnli"
# The author repo includes a 339 MB quantized ONNX export and tokenizer.
NLI_REVISION = "8adb042d524ecd5c26d3e3ba0e3fbcf7e2d0864c"
NLI_MODEL_SHA256 = "27c39e884c14b03cf46cfc5485971b6db70ff330220d93dfe729c63fde43af0e"
NLI_TOKENIZER_SHA256 = "3aca3ce69a0a35aeb144a52c4f1d41c4246b8785f8f398315cc8fb6b24057810"
NLI_LABELS = {"0":"entailment","1":"neutral","2":"contradiction"}
INSTRUCTION = "Instruct: Given a query, retrieve relevant passages that answer the query\nQuery:"
DIMENSION = 1024
MAX_RESPONSE = 512 * 1024
QUERY = "¿Cuánta memoria RAM tiene mi portátil?"
DOCUMENTS = ["Mi laptop tiene dieciséis gigabytes de memoria RAM.",
             "La memoria de la tarjeta gráfica es de 4 GB de VRAM.",
             "Ayer compré dos kilogramos de manzanas."]
NLI_CASES = [
    ("Mi portátil tiene 16 GB de RAM.", "Mi portátil tiene 16 GB de RAM.", "entailment"),
    ("Mi portátil tiene 16 GB de RAM.", "Mi portátil no tiene 16 GB de RAM.", "contradiction"),
    ("Mi portátil tiene 16 GB de RAM.", "Mi teléfono tiene una pantalla OLED.", "neutral"),
]


class ContractError(ValueError):
    """Internal contract failure; intentionally contains no local text/path."""


class Blocked(RuntimeError):
    """Missing prerequisites are never scored as a rejection or a PASS."""


def strict_json(raw):
    def unique(pairs):
        value = {}
        for key, item in pairs:
            if key in value:
                raise ContractError("duplicate JSON key")
            value[key] = item
        return value

    def nonfinite(_):
        raise ContractError("nonfinite JSON constant")

    return json.loads(raw, object_pairs_hook=unique, parse_constant=nonfinite)


def finite_number(value):
    if type(value) not in (int, float):
        raise ContractError("numeric value required")
    try:
        number = float(value)
    except OverflowError as exc:
        raise ContractError("numeric overflow") from exc
    if not math.isfinite(number):
        raise ContractError("nonfinite number")
    return number


def checked_sha(value):
    if not isinstance(value, str) or not re.fullmatch(r"[0-9a-f]{64}", value):
        raise ContractError("explicit lowercase SHA-256 required")
    return value


def check_file(path, expected):
    checked_sha(expected)
    p = Path(path)
    if not p.is_file():
        raise Blocked("required model/reference file missing")
    if p.is_symlink() or getattr(p.lstat(), "st_file_attributes", 0) & 0x400:
        raise ContractError("model/reference link not permitted")
    with p.open("rb") as stream:
        observed = hashlib.file_digest(stream, "sha256").hexdigest()
    if not secrets.compare_digest(observed, expected):
        raise ContractError("model/reference checksum mismatch")
    return p.resolve(strict=True)


def indexed_items(rows, count):
    if not isinstance(rows, list) or len(rows) != count:
        raise ContractError("wrong result count")
    by_index = {}
    for row in rows:
        if not isinstance(row, dict) or type(row.get("index")) is not int:
            raise ContractError("invalid result index")
        index = row["index"]
        if not 0 <= index < count or index in by_index:
            raise ContractError("duplicate/out-of-range index")
        by_index[index] = row
    return [by_index[i] for i in range(count)]


def validate_embedding(payload, count, alias):
    if not isinstance(payload, dict) or payload.get("model") != alias:
        raise ContractError("wrong embedding model")
    vectors = []
    for row in indexed_items(payload.get("data"), count):
        raw = row.get("embedding")
        if not isinstance(raw, list) or len(raw) != DIMENSION:
            raise ContractError("wrong embedding dimension")
        vector = [finite_number(item) for item in raw]
        if any(abs(x) > 1.0001 for x in vector):
            raise ContractError("embedding magnitude outside normalized bounds")
        norm = math.sqrt(math.fsum(x*x for x in vector))
        if not 0.999 <= norm <= 1.001:
            raise ContractError("embedding is not L2 normalized")
        vectors.append(vector)
    return vectors


def validate_reranking(payload, count, alias):
    if not isinstance(payload, dict) or payload.get("model") != alias:
        raise ContractError("wrong reranker identity")
    # b13171 Qwen3 rank pooling applies softmax to [yes, no], then emits
    # probability of yes (first row). This is relevance, not factuality.
    scores = [finite_number(row.get("relevance_score"))
              for row in indexed_items(payload.get("results"), count)]
    if any(not 0 <= x <= 1 for x in scores):
        raise ContractError("Qwen3 relevance score outside [0,1]")
    return scores


def validate_nli(logits, id2label):
    labels = ("entailment", "neutral", "contradiction")
    if not isinstance(id2label, dict) or set(id2label) != {"0", "1", "2"}:
        raise ContractError("NLI requires a verified explicit 3-class map")
    if set(id2label.values()) != set(labels) or len(logits) != 3:
        raise ContractError("invalid NLI labels or logits count")
    values = [finite_number(x) for x in logits]
    # Stable softmax; no NaN/inf, label order is metadata rather than a guess.
    maximum = max(values)
    exps = [math.exp(x-maximum) for x in values]
    denominator = math.fsum(exps)
    probabilities = {id2label[str(i)]: exps[i]/denominator for i in range(3)}
    if not math.isclose(math.fsum(probabilities.values()), 1, abs_tol=1e-12):
        raise ContractError("invalid NLI normalization")
    return probabilities


def query_text(text):
    return INSTRUCTION + text


def cosine(a, b):
    return math.fsum(x*y for x,y in zip(a,b,strict=True))


def require_order(scores):
    if len(scores) != 3 or not scores[0] > max(scores[1:]) + 1e-6:
        raise ContractError("positive example did not outrank both Spanish negatives")


def remaining(deadline):
    left = deadline-time.monotonic()
    if left <= 0:
        raise TimeoutError("monotonic deadline exceeded")
    return left


def local_json(port, path, key, deadline, body=None, expected=200):
    if type(port) is not int or not 1 <= port <= 65535:
        raise ContractError("invalid loopback port")
    if path not in ("/health", "/props", "/v1/embeddings", "/v1/rerank"):
        raise ContractError("endpoint not allowlisted")
    # No proxy, redirects, or user-supplied host. The owned child is the only
    # intended peer. A fresh key prevents accidental use of another service.
    headers = {"Accept": "application/json", "Connection": "close"}
    if key:
        headers["Authorization"] = "Bearer " + key
    data = None if body is None else json.dumps(body, allow_nan=False).encode("utf-8")
    if data is not None:
        if len(data) > 64*1024:
            raise ContractError("oversized synthetic request")
        headers["Content-Type"] = "application/json"
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=min(5, remaining(deadline)))
    watchdog = None
    try:
        conn.connect()
        # Preserve the socket object even when response Connection: close
        # causes HTTPConnection to release its own reference.
        peer = conn.sock
        if peer is None:
            raise OSError("loopback socket unavailable")
        # A slow-drip HTTP header must not extend the total deadline.
        def interrupt():
            try:
                peer.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass
        watchdog = threading.Timer(remaining(deadline), interrupt)
        watchdog.daemon = True
        watchdog.start()
        peer.settimeout(min(5, remaining(deadline)))
        conn.request("POST" if body is not None else "GET", path, body=data, headers=headers)
        # Inference runs before response headers. Keep the absolute watchdog
        # active without imposing the connection timeout on model computation.
        peer.settimeout(remaining(deadline) if body is not None else min(5, remaining(deadline)))
        response = conn.getresponse()
        with response:
            if response.status != expected:
                raise ContractError("unexpected HTTP status " + str(response.status))
            if expected != 200:
                return None
            if response.getheader("Content-Type", "").split(";", 1)[0].lower() != "application/json":
                raise ContractError("unexpected HTTP content type")
            if response.length is not None and not 0 <= response.length <= MAX_RESPONSE:
                raise ContractError("oversized declared response")
            chunks = bytearray()
            while True:
                # http.client handles chunk framing, unlike raw TCP JSON reads.
                try:
                    peer.settimeout(min(5, remaining(deadline)))
                except OSError:
                    # The HTTP response may already own an independently
                    # buffered file descriptor; its existing timeout is bounded.
                    remaining(deadline)
                chunk = response.read1(min(16384, MAX_RESPONSE+1-len(chunks)))
                if not chunk:
                    break
                chunks.extend(chunk)
                if len(chunks) > MAX_RESPONSE:
                    raise ContractError("oversized actual response")
            remaining(deadline)
            if response.length not in (None, 0):
                raise ContractError("incomplete response body")
            return strict_json(bytes(chunks))
    finally:
        if watchdog is not None:
            watchdog.cancel()
        conn.close()


def validate_gguf_metadata(metadata, mode):
    if not isinstance(metadata, dict) or metadata.get("general.architecture") != "qwen3":
        raise ContractError("not Qwen3 GGUF architecture")
    if metadata.get("qwen3.embedding_length") != DIMENSION:
        raise ContractError("not Qwen3 0.6B embedding width")
    if metadata.get("qwen3.block_count") != 28 or metadata.get("qwen3.pooling_type") != (3 if mode=="embedding" else 4):
        raise ContractError("wrong GGUF layer count or mandatory pooling mode")


def gguf_reference(mode, requested):
    if mode == "embedding":
        sha = EMBEDDING_SHA256 if requested is None else checked_sha(requested)
        if sha not in EMBEDDING_SOURCES:
            raise ContractError("unreviewed embedding revision")
        return sha, EMBEDDING_SOURCES[sha], "publisher file SHA"
    if mode != "reranker" or not requested:
        raise Blocked("reranker requires independently reviewed conversion SHA-256")
    sha = checked_sha(requested)
    if sha == GGML_RERANKER_SHA256:
        return sha, GGML_RERANKER_SOURCE, "ggml-org conversion file SHA"
    return sha, RERANKER_SOURCE, "caller-reviewed candidate conversion SHA; upstream lineage not proven"


def run_gguf(args):
    if os.name != "nt":
        raise Blocked("this MCF pinned-runtime probe requires Windows CPU LAB")
    from check_model import inspect_layout
    from stage_runtime import load_reference
    from verify_runtime import verify

    if not Path(args.runtime_dir).is_dir():
        raise Blocked("reviewed CPU runtime directory missing")
    runtime = Path(args.runtime_dir).resolve(strict=True)
    if runtime.name != "cpu":
        raise ContractError("reviewed Windows CPU profile required")
    ref = runtime.parent/"trusted"/"cpu.json"
    manifest = runtime/"runtime-manifest.json"
    if not ref.is_file() or not manifest.is_file():
        raise Blocked("reviewed MCF runtime reference missing")
    if ref.read_bytes() != manifest.read_bytes():
        raise ContractError("runtime manifest/reference disagreement")
    verify(runtime, load_reference(ref))
    runtime_sha = hashlib.sha256(ref.read_bytes()).hexdigest()
    sha, source, provenance = gguf_reference(args.mode, args.model_sha256)
    model = check_file(args.model, sha)
    layout = inspect_layout(model, include_metadata=True)
    validate_gguf_metadata(layout.get("metadata"), args.mode)
    with socket.socket() as reserve:
        reserve.bind(("127.0.0.1", 0))
        port = reserve.getsockname()[1]
    key = secrets.token_hex(32)
    alias = "mcf-neural-"+args.mode+"-"+sha[:16]
    env = {k: os.environ[k] for k in ("SystemRoot","WINDIR","SystemDrive","TEMP","TMP",
                                      "USERPROFILE","LOCALAPPDATA") if k in os.environ}
    system = Path(env["SystemRoot"])
    env["PATH"] = os.pathsep.join(map(str, (runtime, system/"System32", system)))
    env["LLAMA_API_KEY"] = key
    mode_options = ["--embedding","--pooling","last"] if args.mode == "embedding" else ["--reranking","--pooling","rank"]
    command = [str(runtime/"llama-server.exe"), "--host","127.0.0.1","--port",str(port),
               "-m",str(model),"--alias",alias,"-c","4096","-np","1","-t","4",
               "-b","256","-ub","128","--fit","off","--no-context-shift","--no-ui",
               "--no-agent","--no-slots","--cache-ram","0","-ngl","0","--device","none",
               "--no-kv-offload"] + mode_options
    started = time.monotonic()
    deadline = started + args.timeout
    child = subprocess.Popen(command, cwd=runtime, env=env, stdin=subprocess.DEVNULL,
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        while True:
            if child.poll() is not None:
                raise ContractError("llama-server exited with code "+str(child.returncode))
            remaining(deadline)
            try:
                status = local_json(port, "/health", None, min(deadline,time.monotonic()+2))
                if status.get("status") == "ok":
                    break
            except (OSError, ValueError, TimeoutError):
                pass
            time.sleep(min(.25, remaining(deadline)))
        loaded = time.monotonic()
        local_json(port, "/props", None, deadline, expected=401)
        props = local_json(port, "/props", key, deadline)
        remote_model = props.get("model_path")
        if not isinstance(remote_model, str) or Path(remote_model).resolve() != model:
            raise ContractError("running model path does not match reviewed GGUF")
        if args.mode == "embedding":
            payload = local_json(port, "/v1/embeddings", key, deadline,
                                 {"input":[query_text(QUERY), *DOCUMENTS],"model":alias,"encoding_format":"float"})
            vectors = validate_embedding(payload, 4, alias)
            scores = [cosine(vectors[0], v) for v in vectors[1:]]
        else:
            payload = local_json(port, "/v1/rerank", key, deadline,
                                 {"query":QUERY,"documents":DOCUMENTS,"model":alias,"top_n":3})
            scores = validate_reranking(payload, 3, alias)
        require_order(scores)
        # Detect obvious mutable model replacement during diagnostic.
        check_file(model, sha)
        return {"status":"PASS","scope":"synthetic neural contract smoke test only",
                "mode":args.mode,"model_sha256":sha,"runtime_reference_sha256":runtime_sha,
                "candidate_upstream_source":source,
                "weight_provenance":provenance,
                "publisher_authentication":False,"runtime_profile":"CPU","load_seconds":loaded-started,
                "total_seconds":time.monotonic()-started,"scores":scores,
                "dimension":DIMENSION if args.mode=="embedding" else None}
    finally:
        if child.poll() is None:
            child.terminate()
            try:
                child.wait(timeout=5)
            except subprocess.TimeoutExpired:
                child.kill()
                child.wait(timeout=5)


def evaluate_nli_v4(predict):
    """Observed bilingual regression only. No gold label or ID reaches the predictor."""
    from memory_nli_v4_lab import load
    cases, digest = load()
    labels = tuple(NLI_LABELS.values())
    matrix = {gold: dict.fromkeys(labels, 0) for gold in labels}
    records = []
    for case in cases:
        actual, _ = predict(case["a"], case["b"])
        gold = case["label"]
        if actual not in labels or gold not in labels:
            raise ContractError("invalid NLI regression class")
        matrix[gold][actual] += 1
        records.append({"id": case["id"], "expected": gold, "actual": actual})
    if len(records) != 90 or any(sum(row.values()) != 30 for row in matrix.values()):
        raise ContractError("invalid NLI regression denominators")
    return {"scope": "observed v4 regression only, no acceptance decision",
            "fixture_sha256": digest, "matrix": matrix, "total": len(records),
            "correct": sum(matrix[label][label] for label in labels),
            "false_conflicts": matrix["neutral"]["contradiction"] + matrix["entailment"]["contradiction"],
            "records": records}


def run_nli(args):
    """Real independent paired classification; only reviewed local bytes."""
    try:
        import numpy as np
        import onnxruntime as ort
        import tokenizers
        from tokenizers import Tokenizer
    except ImportError as exc:
        raise Blocked("optional local ONNX Runtime/tokenizers/numpy not installed") from exc
    root = Path(args.nli_dir)
    if not args.config_sha256:
        raise Blocked("NLI requires independently reviewed config SHA-256")
    if args.model_sha256 not in (None,NLI_MODEL_SHA256) or args.tokenizer_sha256 not in (None,NLI_TOKENIZER_SHA256):
        raise ContractError("NLI requires the publisher repository model/tokenizer SHA")
    model = check_file(root/"onnx"/"model_quantized.onnx", NLI_MODEL_SHA256)
    tokenizer_path = check_file(root/"tokenizer.json", NLI_TOKENIZER_SHA256)
    config_path = check_file(root/"config.json", args.config_sha256)
    if config_path.stat().st_size > 64*1024:
        raise ContractError("NLI config exceeds diagnostic bounds")
    config = strict_json(config_path.read_bytes())
    if (config.get("model_type") != "deberta-v2" or config.get("architectures") != ["DebertaV2ForSequenceClassification"]
            or config.get("hidden_size") != 768 or config.get("num_hidden_layers") != 12
            or config.get("max_position_embeddings") != 512 or config.get("id2label") != NLI_LABELS):
        raise ContractError("expected official mDeBERTa-v3 architecture/label metadata")
    labels = NLI_LABELS
    if model.stat().st_size > 2*1024**3 or tokenizer_path.stat().st_size > 32*1024**2:
        raise ContractError("NLI local model/tokenizer exceeds diagnostic bounds")
    started = time.monotonic()
    opts = ort.SessionOptions()
    opts.intra_op_num_threads = 4
    opts.inter_op_num_threads = 1
    opts.execution_mode = ort.ExecutionMode.ORT_SEQUENTIAL
    # Bytes rather than path: do not silently load unverified relative ONNX
    # external tensors. Such an export is unavailable to this diagnostic.
    session = ort.InferenceSession(model.read_bytes(), sess_options=opts,
                                   providers=["CPUExecutionProvider"])
    if session.get_providers() != ["CPUExecutionProvider"]:
        raise ContractError("unexpected NLI execution provider")
    tokenizer = Tokenizer.from_file(str(tokenizer_path))
    if not all(callable(getattr(tokenizer, name, None)) for name in ("encode","no_padding","no_truncation")):
        raise Blocked("incompatible tokenizer API; LAB verified with tokenizers 0.22.2")
    tokenizer.no_truncation()
    tokenizer.no_padding()
    names = {x.name for x in session.get_inputs()}
    if names not in ({"input_ids","attention_mask"},{"input_ids","attention_mask","token_type_ids"}):
        raise ContractError("unsupported NLI ONNX input contract")
    if "logits" not in {x.name for x in session.get_outputs()}:
        raise ContractError("NLI logits output missing")
    def predict(premise, hypothesis):
        encoded = tokenizer.encode(premise, hypothesis)
        if not 1 <= len(encoded.ids) <= 512:
            raise ContractError("NLI paired sequence outside token budget")
        feeds = {"input_ids":np.array([encoded.ids],dtype=np.int64),
                 "attention_mask":np.array([encoded.attention_mask],dtype=np.int64)}
        if "token_type_ids" in names:
            feeds["token_type_ids"] = np.array([encoded.type_ids],dtype=np.int64)
        logits = session.run(["logits"],feeds)[0]
        if logits.shape != (1,3):
            raise ContractError("unexpected NLI output shape")
        probabilities = validate_nli(logits[0].tolist(), labels)
        selected = max(probabilities, key=probabilities.get)
        return selected, probabilities

    rows = []
    for premise, hypothesis, expected in NLI_CASES:
        selected, probabilities = predict(premise, hypothesis)
        if selected != expected:
            raise ContractError("NLI synthetic class expectation failed: "+expected)
        rows.append({"expected":expected,"classification":selected,"probabilities":probabilities})
    regression = evaluate_nli_v4(predict) if args.nli_regression else None
    return {"status":"PASS","scope":"synthetic neural contract smoke test only","mode":"nli",
            "tokenizers":tokenizers.__version__, "regression":regression,
            "candidate_upstream_source":NLI_SOURCE,"model_revision":NLI_REVISION,
            "weight_provenance":"publisher repository quantized ONNX file SHA","model_sha256":NLI_MODEL_SHA256,
            "tokenizer_sha256":NLI_TOKENIZER_SHA256,"config_sha256":args.config_sha256,
            "publisher_authentication":False,"provider":"CPUExecutionProvider","onnxruntime":ort.__version__,
            "records":rows,"elapsed_seconds":time.monotonic()-started}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode",choices=("embedding","reranker","nli"))
    parser.add_argument("--runtime-dir")
    parser.add_argument("--model")
    parser.add_argument("--model-sha256")
    parser.add_argument("--tokenizer-sha256")
    parser.add_argument("--config-sha256")
    parser.add_argument("--nli-dir")
    parser.add_argument("--timeout",type=int,default=300)
    parser.add_argument("--isolated-lab",action="store_true")
    parser.add_argument("--nli-regression",action="store_true",help="Measure frozen v4 pairs separately from smoke status")
    parser.add_argument("--nli-worker",action="store_true",help=argparse.SUPPRESS)
    args = parser.parse_args(argv)
    if args.nli_regression and args.mode != "nli":
        parser.error("--nli-regression requires nli mode")
    if not args.isolated_lab or not 1 <= args.timeout <= 900:
        parser.error("explicit disposable LAB and timeout 1..900 seconds required")
    try:
        if args.mode == "nli":
            if not args.nli_dir:
                raise Blocked("NLI export directory required")
            if args.nli_worker:
                result = run_nli(args)
            else:
                # Kill native ORT computation on timeout without pretending
                # that an in-process elapsed-time check cancels inference.
                command = [sys.executable,str(Path(__file__).resolve()),"nli","--isolated-lab",
                           "--nli-worker","--nli-dir",args.nli_dir]
                if args.nli_regression:
                    command.append("--nli-regression")
                for flag in ("model_sha256","tokenizer_sha256","config_sha256"):
                    if getattr(args,flag):
                        command.extend(["--"+flag.replace("_","-"),getattr(args,flag)])
                proc = subprocess.run(command,timeout=args.timeout,capture_output=True,check=False)
                result = strict_json(proc.stdout)
                if (proc.returncode,result.get("status")) not in ((0,"PASS"),(2,"BLOCKED"),(1,"FAIL")):
                    raise ContractError("inconsistent independent NLI subprocess result")
        else:
            if not args.runtime_dir or not args.model:
                raise Blocked("reviewed CPU runtime and GGUF path required")
            result = run_gguf(args)
    except Blocked as exc:
        result = {"status":"BLOCKED","mode":args.mode,"reason":str(exc)}
    except (TimeoutError, subprocess.TimeoutExpired):
        result = {"status":"FAIL","mode":args.mode,"reason":"inference deadline exceeded"}
    except ContractError as exc:
        result = {"status":"FAIL","mode":args.mode,"reason":str(exc)}
    except Exception as exc:
        # Do not print potentially sensitive local paths or nested runtime logs.
        result = {"status":"FAIL","mode":args.mode,"reason":type(exc).__name__}
        if isinstance(exc, ValueError) and not isinstance(exc, json.JSONDecodeError):
            result["diagnostic"] = "contract validation failed"
    print(json.dumps(result,allow_nan=False,ensure_ascii=False,indent=2))
    return {"PASS":0,"BLOCKED":2,"FAIL":1}[result["status"]]


if __name__ == "__main__":
    sys.exit(main())
