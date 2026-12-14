"""Synthetic protocol regressions; no network or GGUF required."""
import io
import pathlib
import sys
import unittest

sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/"tools"))
from probe_contract import stream_result, MAX_LINE

TEXT=b'data: {"choices":[{"index":0,"delta":{"content":"hola"},"finish_reason":null}]}\n\n'
FINISH=b'data: {"choices":[{"index":0,"delta":{},"finish_reason":"stop"}]}\n\n'
DONE=b'data: [DONE]\n\n'

class TestContractStream(unittest.TestCase):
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
