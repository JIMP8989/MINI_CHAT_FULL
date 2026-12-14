"""Synthetic protocol regressions; no network or GGUF required."""
import io
import json
import pathlib
import sys
import unittest

sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/"tools"))
from probe_contract import stream_result, stream_evidence, near_limit_messages, MAX_LINE, server_decode_rate, repeat_probe

TEXT=b'data: {"choices":[{"index":0,"delta":{"content":"hola"},"finish_reason":null}]}\n\n'
FINISH=b'data: {"choices":[{"index":0,"delta":{},"finish_reason":"stop"}]}\n\n'
DONE=b'data: [DONE]\n\n'
USAGE=b'data: {"choices":[],"usage":{"prompt_tokens":8100,"completion_tokens":1}}\n\n'

class TestContractStream(unittest.TestCase):
    def test_real_usage_parser(self):
        result=stream_evidence(io.BytesIO(TEXT+FINISH+USAGE+DONE))
        self.assertEqual(result["usage"],{"prompt_tokens":8100,"completion_tokens":1})
        self.assertEqual(result["finish_reason"],"stop")

    def test_decode_reported_by_server(self):
        stats={"timings":{"predicted_n":4,"predicted_ms":200,"predicted_per_second":20}}
        self.assertEqual(server_decode_rate(stats,16),20)
        for bad in ({"timings":{"predicted_n":4,"predicted_ms":0,"predicted_per_second":20}},
                    {"timings":{"predicted_n":4,"predicted_ms":200,"predicted_per_second":1000}},{}):
            self.assertIsNone(server_decode_rate(bad,16))
        timing=b"data: "+json.dumps({"choices":[],**stats}).encode()+b"\n\n"
        self.assertEqual(stream_evidence(io.BytesIO(TEXT+FINISH+USAGE+timing+DONE),maximum=16)["server_decode_tokens_per_second"],20)

    def test_repeat_profile_uses_uncached_sequential_samples_and_median(self):
        calls=[]
        def sample(port,key,ctx,near_limit,uncached):
            calls.append(uncached)
            return {"ttft_seconds":len(calls),"elapsed_seconds":10,"end_to_end_tokens_per_second":2,
                    "server_decode_tokens_per_second":None}
        result=repeat_probe(5000,"test",8192,True,3,True,sample)
        self.assertEqual(calls,[True]*4)
        self.assertEqual(result["medians"]["ttft_seconds"],3)
        self.assertIsNone(result["medians"]["server_decode_tokens_per_second"])
        with self.assertRaises(ValueError):repeat_probe(5000,"test",8192,samples=6,probe_fn=sample)

    def test_invalid_usage(self):
        for bad in (USAGE.replace(b"8100",b"-1"),USAGE.replace(b"8100",b"true")):
            with self.subTest(bad=bad),self.assertRaises(ValueError):
                stream_evidence(io.BytesIO(TEXT+FINISH+bad+DONE))

    def test_reject_over_limit_and_inconsistent_total(self):
        for bad in (
            {"prompt_tokens":8100,"completion_tokens":17},
            {"prompt_tokens":8100,"completion_tokens":1,"total_tokens":999},
        ):
            data=b"data: "+json.dumps({"choices":[],"usage":bad}).encode()+b"\n\n"
            with self.subTest(bad=bad),self.assertRaises(ValueError):
                stream_evidence(io.BytesIO(TEXT+FINISH+data+DONE),maximum=16)
    def test_reasoning_ttft_and_visible_response(self):
        reasoning=b'data: {"choices":[{"delta":{"reasoning_content":"paso"}}]}\n\n'
        times=iter((0.0,0.1,0.2,0.3,0.4,0.5,0.6,0.7,0.8,0.9,1.0,1.1,1.2,1.3,1.4,1.5,1.6))
        r=stream_evidence(io.BytesIO(reasoning+TEXT+FINISH+USAGE+DONE),started=0,clock=lambda:next(times))
        self.assertAlmostEqual(r["ttft_seconds"],0.2)
        with self.assertRaises(ValueError):stream_evidence(io.BytesIO(reasoning+FINISH+USAGE+DONE))
    def test_conflicting_usage(self):
        with self.assertRaises(ValueError):
            stream_evidence(io.BytesIO(TEXT+FINISH+USAGE+USAGE.replace(b"8100",b"8101")+DONE))

    def test_near_limit_search(self):
        def counter(messages):return len(messages[0]["content"].split())+8
        messages,n=near_limit_messages(counter,8192)
        self.assertEqual(n,counter(messages))
        self.assertLessEqual(n+32+16,8192)
        self.assertGreaterEqual(n,8192-32-16-128)

    def test_near_limit_unreachable(self):
        with self.assertRaises(ValueError):near_limit_messages(lambda _:3,8192)

    def test_valid(self):
        self.assertEqual(stream_result(io.BytesIO(TEXT+FINISH+DONE)),"stop")
    def test_no_done(self):
        with self.assertRaises(ValueError):stream_result(io.BytesIO(TEXT+FINISH))
    def test_no_content(self):
        with self.assertRaises(ValueError):stream_result(io.BytesIO(FINISH+DONE))
    def test_no_finish(self):
        with self.assertRaises(ValueError):stream_result(io.BytesIO(TEXT+DONE))
    def test_invalid_content(self):
        with self.assertRaises(ValueError):stream_result(io.BytesIO(TEXT.replace(b'"hola"',b'7')+FINISH+DONE))
    def test_long_line(self):
        with self.assertRaises(ValueError):stream_result(io.BytesIO(b'x'*(MAX_LINE+1)))
    def test_duplicate_finish(self):
        with self.assertRaises(ValueError):stream_result(io.BytesIO(TEXT+FINISH+FINISH+DONE))
    def test_missing_event_boundary(self):
        with self.assertRaises(ValueError):stream_result(io.BytesIO(TEXT+FINISH+DONE.rstrip(b'\n')))
    def test_server_error(self):
        with self.assertRaises(ValueError):stream_result(io.BytesIO(b'data: {"error":"failure"}\n\n'+DONE))

if __name__=="__main__":unittest.main()
