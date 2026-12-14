import io,json,pathlib,sys,unittest
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/"tools"))
from benchmark import parse_stream
def event(x):return b"data: "+json.dumps(x).encode()+b"\n\n"
TEXT=event({"choices":[{"delta":{"content":"á"},"finish_reason":None}]})
END=event({"choices":[{"delta":{},"finish_reason":"stop"}]})
DONE=b"data: [DONE]\n\n"
class BenchTests(unittest.TestCase):
    def parse(self,b):return parse_stream(io.BytesIO(b),0,clock=lambda:2.0)
    def test_usage(self):
        r=self.parse(TEXT+END+event({"choices":[],"usage":{"completion_tokens":6}})+DONE)
        self.assertEqual(r["end_to_end_tokens_per_second"],3)
        self.assertEqual(r["ttft_seconds"],2)
    def test_unknown_not_chunks(self):self.assertIsNone(self.parse(TEXT+END+DONE)["completion_tokens"])
    def test_no_done(self):
        with self.assertRaises(RuntimeError):self.parse(TEXT+END)
    def test_no_finish(self):
        with self.assertRaises(RuntimeError):self.parse(TEXT+DONE)
    def test_invalid_usage(self):
        with self.assertRaises(ValueError):self.parse(TEXT+END+event({"usage":{"completion_tokens":129}})+DONE)
    def test_oversize(self):
        with self.assertRaises(ValueError):self.parse(b"x"*(1024*1024+1))
