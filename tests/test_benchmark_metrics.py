import io,json,pathlib,sys,unittest
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/"tools"))
from benchmark import parse_stream,run
from unittest.mock import patch
def event(x):return b"data: "+json.dumps(x).encode()+b"\n\n"
TEXT=event({"choices":[{"delta":{"content":"á"},"finish_reason":None}]})
END=event({"choices":[{"delta":{},"finish_reason":"stop"}]})
DONE=b"data: [DONE]\n\n"
class BenchTests(unittest.TestCase):
    def parse(self,b):return parse_stream(io.BytesIO(b),0,clock=lambda:2.0)
    def test_usage(self):
        r=self.parse(TEXT+END+event({"choices":[],"usage":{"prompt_tokens":41,"completion_tokens":6}})+DONE)
        self.assertEqual(r["end_to_end_tokens_per_second"],3)
        self.assertEqual(r["ttft_seconds"],2)
    def test_unknown_not_chunks(self):self.assertIsNone(self.parse(TEXT+END+DONE)["completion_tokens"])
    def test_reject_conflicting_usage_and_total(self):
        valid=event({"choices":[],"usage":{"prompt_tokens":41,"completion_tokens":6,"total_tokens":47}})
        for bad in (
            event({"choices":[],"usage":{"prompt_tokens":41,"completion_tokens":7}}),
            event({"choices":[],"usage":{"prompt_tokens":41,"completion_tokens":6,"total_tokens":99}}),
        ):
            with self.subTest(bad=bad),self.assertRaises(ValueError):
                self.parse(TEXT+END+valid+bad+DONE)
    def test_no_duplicate_finish_or_post_finish_content(self):
        for bad in (TEXT+END+END+DONE,TEXT+END+TEXT+DONE):
            with self.subTest(bad=bad),self.assertRaises(ValueError):self.parse(bad)
    def test_run_delegates_verified_contract(self):
        evidence={"context":8192,"slots":1,"output_limit":128,"contract":"PASS","ttft_seconds":1,
                  "elapsed_seconds":2,"usage":{"prompt_tokens":41,"completion_tokens":6},
                  "end_to_end_tokens_per_second":3,"finish_reason":"stop","server_decode_tokens_per_second":5}
        with patch("benchmark.probe",return_value=evidence) as checked:
            result=run(5000,"local-test")
        checked.assert_called_once_with(5000,"local-test",8192,uncached=True,max_tokens=128)
        self.assertEqual(result["prompt_tokens"],41)
        self.assertFalse(result["cache_prompt"])
    def test_no_done(self):
        with self.assertRaises(RuntimeError):self.parse(TEXT+END)
    def test_no_finish(self):
        with self.assertRaises(RuntimeError):self.parse(TEXT+DONE)
    def test_invalid_usage(self):
        with self.assertRaises(ValueError):self.parse(TEXT+END+event({"usage":{"prompt_tokens":41,"completion_tokens":129}})+DONE)
    def test_oversize(self):
        with self.assertRaises(ValueError):self.parse(b"x"*(1024*1024+1))
