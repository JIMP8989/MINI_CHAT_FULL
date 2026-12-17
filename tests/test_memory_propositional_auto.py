import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import memory_propositional_auto as a


class ValidationTests(unittest.TestCase):
    def test_literal_and_key(self):
        note = "Mi bicicleta tiene un cuadro de aluminio."
        self.assertEqual(a.extract_facts('{"facts":[{"key":"bicycle.frame.material","value":"aluminio"}]}', note)[0]["value"], "aluminio")
        for bad in [
            '{"facts":[{"key":"bicycle.frame.material","value":"acero"}]}',
            '{"facts":[{"key":"?","value":"aluminio"}]}',
            '{"facts":[{"key":"bicycle.frame.material","value":" " }]}',
            '{"facts":[{"key":"bicycle.frame.material","value":"aluminio","extra":1}]}',
            '{"facts":[{"key":"bicycle.frame.material","value":"aluminio"},{"key":"bicycle.frame.material","value":"cuadro"}]}',
            '{"facts":[],"facts":[]}', '{"facts":null}', '[]', 'not JSON',
        ]:
            with self.subTest(bad=bad), self.assertRaises(a.Invalid):
                a.extract_facts(bad, note)

    def test_obligations(self):
        cat = ["bicycle.frame.material", "bicycle.color"]
        self.assertEqual(a.query_keys('{"keys":[]}', cat), [])
        self.assertEqual(a.query_keys('{"keys":["bicycle.color"]}', cat), ["bicycle.color"])
        for raw in ['{"keys":["bicycle.brand"]}', '{"keys":["bicycle.color","bicycle.color"]}', '{"keys":[1]}',
                    '{"keys":null}', '{"keys":["bicycle.color"],"extra":0}']:
            with self.subTest(raw=raw), self.assertRaises(a.Invalid):
                a.query_keys(raw, cat)

    def test_conflict_and_joint(self):
        f = {"a":[{"key":"bike.color","value":"red"},{"key":"bike.material","value":"steel"}],
             "b":[{"key":"bike.weight","value":"3 kg"}]}
        self.assertEqual(a.select(f,["bike.color","bike.material"]), ["a"])
        self.assertEqual(a.select(f,["bike.color","bike.weight"]), [])
        self.assertEqual(a.select(f,["bike.brand"]), [])
        self.assertEqual(a.select(f,[]), [])
        f["b"].append({"key":"bike.color","value":"blue"})
        self.assertEqual(a.select(f,["bike.color"]), [])

    def test_verify(self):
        self.assertEqual(a.verify_response('{"supported":true,"evidence":"red"}',"red bike"), "red")
        self.assertIsNone(a.verify_response('{"supported":false,"evidence":""}',"red bike"))
        for raw in ['{"supported":true,"evidence":"blue"}','{"supported":false,"evidence":"red"}',
                    '{"supported":1,"evidence":"red"}','{"supported":true,"evidence":""}']:
            with self.subTest(raw=raw), self.assertRaises(a.Invalid):
                a.verify_response(raw, "red bike")

    def test_http_contract_simulated(self):
        model = a.LocalModel(12345,"key")
        seen = []
        def post(path, body):
            seen.append((path,body))
            return {"/apply-template":{"prompt":"prompt"},"/tokenize":{"tokens":[1,2]},
                    "/v1/chat/completions":{"choices":[{"finish_reason":"stop","message":{"content":"{}"}}]}}[path]
        model.post = post
        self.assertEqual(model("system",{"note":"data"},a.EXTRACT_SCHEMA,256),"{}")
        self.assertEqual([p for p,_ in seen],["/apply-template","/tokenize","/v1/chat/completions"])
        self.assertEqual(seen[-1][1]["response_format"]["json_schema"]["schema"],a.EXTRACT_SCHEMA)
        model.post = lambda path, payload: {"prompt":"p","tokens":list(range(8192))}
        with self.assertRaises(a.Invalid):
            model("s",{},a.EXTRACT_SCHEMA,256)

    def test_full_denominators_and_no_gold_in_inference(self):
        calls = []
        def fake(system,data,schema,limit):
            calls.append(system)
            if system == a.EXTRACT:
                self.assertEqual(set(data),{"note"})
                return '{"facts":[]}'
            self.assertEqual(set(data),{"question","catalog"})
            return '{"keys":["invented.key"]}'  # invalid, not rewarded as correct abstention
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)/"report.json"
            r = a.run(fake,ROOT/"tests/fixtures/memory_eval_holdout_v3.json",out,{},simulated=True)
            self.assertEqual(r["scope"],"SIMULATED")
            self.assertEqual(len(calls),255)
            self.assertEqual(r["metrics"]["p"],100)
            self.assertEqual(r["metrics"]["n"],75)
            self.assertEqual(r["metrics"]["hit"],0)
            self.assertEqual(r["metrics"]["invalid_queries"],175)
            self.assertEqual(r["metrics"]["valid_negative_abstentions"],0)
            self.assertEqual(json.loads(out.read_text(encoding="utf-8")),r)
            with self.assertRaises(FileExistsError):
                a.run(fake,ROOT/"tests/fixtures/memory_eval_holdout_v3.json",out,{},simulated=True)

    def test_partial_report_preserved(self):
        calls = 0
        def broken(*args):
            nonlocal calls
            calls += 1
            if calls == 2:
                raise TimeoutError("model stopped")
            return '{"facts":[]}'
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)/"partial.json"
            with self.assertRaises(TimeoutError):
                a.run(broken,ROOT/"tests/fixtures/memory_eval_holdout_v3.json",out,{},simulated=True)
            r = json.loads(out.read_text())
            self.assertEqual(r["status"],"INCOMPLETE")
            self.assertEqual(len(r["extraction"]),1)
            self.assertNotIn("metrics",r)

if __name__ == "__main__":
    unittest.main()
