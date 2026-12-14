"""Measured benchmark for an explicitly started trusted localhost llama-server.
Shares the real contract and SSE parser. No downloads, launch or external connections.
"""
import argparse
import getpass
import json
import time

from probe_contract import probe, stream_evidence


def _summary(evidence):
    usage=evidence.get("usage")
    return {
        "ttft_seconds":evidence["ttft_seconds"],
        "total_seconds":evidence["elapsed_seconds"],
        "prompt_tokens":usage["prompt_tokens"] if usage else None,
        "completion_tokens":usage["completion_tokens"] if usage else None,
        "end_to_end_tokens_per_second":evidence["end_to_end_tokens_per_second"],
        "finish_reason":evidence["finish_reason"],
        "decode_tokens_per_second":evidence["server_decode_tokens_per_second"],
        "note":"Real server token usage; no chunk-based estimates or hardware measurements.",
    }


def parse_stream(response,started,max_tokens=128,clock=time.monotonic):
    try:
        return _summary(stream_evidence(response,started,max_tokens,clock))
    except ValueError as exc:
        if str(exc)=="incomplete stream":
            raise RuntimeError("incomplete stream") from exc
        raise


def run(port,key,max_tokens=128,context=8192):
    if type(max_tokens) is not int or not 1<=max_tokens<=256:
        raise ValueError("max_tokens outside benchmark limit")
    # Verify real context, one slot, rendered prompt/tokenizer and correlated usage.
    # The trusted caller supplies the key securely; no process starts here.
    result=probe(port,key,context,uncached=True,max_tokens=max_tokens)
    return {**_summary(result),"context":result["context"],"slots":result["slots"],
            "output_limit":result["output_limit"],"contract":result["contract"],
            "cache_prompt":False}


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--port",type=int,required=True)
    p.add_argument("--max-tokens",type=int,default=128)
    p.add_argument("--context",type=int,choices=(8192,16384,32768),default=8192)
    a=p.parse_args()
    print(json.dumps(run(a.port,getpass.getpass("Local server key: "),a.max_tokens,a.context),indent=2))
