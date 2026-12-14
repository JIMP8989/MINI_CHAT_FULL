"""Synthetic protocol regressions; no network or GGUF required."""
import io
import pathlib
import sys
import unittest

sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/"tools"))
from probe_contract import stream_result, stream_evidence, near_limit_messages, MAX_LINE

TEXT=b'data: {"choices":[{"index":0,"delta":{"content":"hola"},"finish_reason":null}]}\n\n'
FINISH=b'data: {"choices":[{"index":0,"delta":{},"finish_reason":"stop"}]}\n\n'
DONE=b'data: [DONE]\n\n'
USAGE=b'data: {"choices":[],"usage":{"prompt_tokens":8100,"completion_tokens":1}}\n\n'

class TestContractStream(unittest.TestCase):
    def test_real_usage_parser(self):
        result=stream_evidence(io.BytesIO(TEXT+FINISH+USAGE+DONE))
        self.assertEqual(result["usage"],{"prompt_tokens":8100,"completion_tokens":1})
        self.assertEqual(result["finish_reason"],"stop")

    def test_invalid_usage(self):
        for bad in (USAGE.replace(b"8100",b"-1"),USAGE.replace(b"8100",b"true")):
            with self.subTest(bad=bad),self.assertRaises(ValueError):
                stream_evidence(io.BytesIO(TEXT+FINISH+bad+DONE))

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
