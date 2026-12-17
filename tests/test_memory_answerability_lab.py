import importlib.util
import math
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

spec = importlib.util.spec_from_file_location("answerability_lab", Path(__file__).resolve().parents[1]/"tools"/"memory_answerability_lab.py")
lab=importlib.util.module_from_spec(spec)
spec.loader.exec_module(lab)
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
import memory_nli_lab as nli

class DistributionTest(unittest.TestCase):
    def test_distribution_exact(self):
        f=lab.features([1.,3.,2.],3)
        self.assertEqual(f["gap"],2.)
        self.assertAlmostEqual(f["lsmv"],3*math.sqrt(2/3))
        self.assertAlmostEqual(f["nqc"],math.sqrt(2/3)/2)
    def test_larger_gap_is_not_margin(self):
        self.assertAlmostEqual(lab.features([.9,.899,.5],3)["gap"],.4)
        self.assertAlmostEqual(lab.features([.9,.899,.5],2)["gap"],.001)
    def test_empty_nonfinite_and_short(self):
        for a in ([],[1.],[1.,float("nan")]):
            with self.assertRaises(ValueError):lab.features(a,2)
    def test_zero_distribution(self):
        self.assertEqual(lab.features([0,0],2),{"max":0,"gap":0,"lsmv":0,"nqc":0})
    def test_recall_checks_identity_not_just_acceptance(self):
        d=[({"expected":"gold","ids":["other"]},True),({"expected":None,"ids":["wrong"]},False)]
        self.assertEqual(lab.metrics(d)["recall10"],0)
        self.assertEqual(lab.metrics(d)["false_abstention"],0)
        self.assertEqual(lab.metrics(d)["abstention"],1)
    def test_rerank_duplicate_index_fails(self):
        with patch.object(lab,"post",return_value={"results":[{"index":0,"relevance_score":1},{"index":0,"relevance_score":2}]}):
            with self.assertRaises(ValueError):lab.rerank(12345,"q",["a","b"])
    def test_rerank_alignment(self):
        with patch.object(lab,"post",return_value={"results":[{"index":1,"relevance_score":2},{"index":0,"relevance_score":1}]}):
            self.assertEqual(lab.rerank(12345,"q",["a","b"]),[1.,2.])
    def test_judge_rejects_invented_evidence_and_truncation(self):
        for content,reason in [('{"id":1,"evidence":"invented"}',"stop"),('{"id":1,"evidence":"red"}',"length"),('{"id":2,"evidence":"red"}',"stop"),('{"id":true,"evidence":"red"}',"stop")]:
            with patch.object(lab,"post",return_value={"choices":[{"message":{"content":content},"finish_reason":reason}]}):
                self.assertEqual(lab.judge(12345,"color?",["red bicycle"])["status"],"invalid")
    def test_judge_literal_is_not_semantic_entailment(self):
        with patch.object(lab,"post",return_value={"choices":[{"message":{"content":'{"id":1,"evidence":"red"}'},"finish_reason":"stop"}]}):
            self.assertEqual(lab.judge(12345,"weight?",["red bicycle"])["status"],"literal")
    def test_candidate_gate_does_not_count_wrong_high_scoring_note(self):
        rows=[{"expected":"gold","ids":["wrong","gold"],"rerank_scores":[.9,.2]},
              {"expected":None,"ids":["near"],"rerank_scores":[.1]}]
        m=lab.candidate_point(rows,.5)
        self.assertEqual(m["recall10"],0)
        self.assertEqual(m["abstention"],1)
        self.assertEqual(m["false_abstention"],0)
    def test_distribution_conjunction_veto(self):
        p=(.04,.01,.90)
        row={"features":{"gap_10":.05,"lsmv_10":.02,"max_10":.95}}
        self.assertFalse(lab.distribution_accept(row,p))
        row["features"]["gap_10"]=.07
        self.assertTrue(lab.distribution_accept(row,p))
        row["features"]["lsmv_10"]=.001
        self.assertFalse(lab.distribution_accept(row,p))
    def test_cannot_calibrate_on_holdout(self):
        with self.assertRaises(ValueError):lab.diagnose({"fixture":"memory_eval_holdout_v3.json"})
    def test_nli_unknown_never_becomes_neutral(self):
        self.assertEqual(nli.label("A implies B. LABEL: NEUTRAL","stop"),"invalid")
        self.assertEqual(nli.label("Comparison.\nLABEL: CONTRADICTION","stop"),"contradiction")
        self.assertEqual(nli.structured_label('{"label":"NEUTRAL","reason":"incomplete"}',"length"),"invalid")
        self.assertEqual(nli.structured_label('{"label":"OTHER","reason":"unknown"}',"stop"),"invalid")
    def test_slots_reject_hallucinated_span_and_different_preferences(self):
        self.assertIsNone(nli.valid_slot("I like tea.",'{"slot":"preference","value":"coffee","polarity":"affirm"}',"stop"))
        a={"slot":"preference","value":"tea","polarity":"affirm"}
        self.assertEqual(nli.compare_slots(a,{"slot":"preference","value":"coffee","polarity":"affirm"}),"uncertain")
        self.assertEqual(nli.compare_slots(a,{"slot":"preference","value":"tea","polarity":"deny"}),"contradiction")
    def test_fixture_hash_verifies(self):
        for name in ("memory_eval_dev_v9.json","memory_eval_holdout_v3.json"):
            data,digest=lab.read_fixture(lab.FIXTURES/name)
            self.assertTrue(data["cases"]);self.assertEqual(len(digest),64)

if __name__=="__main__":unittest.main()
