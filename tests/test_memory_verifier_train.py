"""Safety contracts for the experimental learner, not a production quality claim."""
import math
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
import memory_verifier_train as m
import memory_nli_v4_lab as nli

class CandidateVerifier(unittest.TestCase):
    def test_positive_missing_from_candidates_is_never_relabelled_negative(self):
        rows=[{"expected":"missing","family":"exact","candidates":[("wrong",.9)]},
              {"expected":None,"family":"negative","candidates":[("wrong",.1)]}]
        got=m.metrics(rows,.5)
        self.assertEqual((got["positive"],got["negative"],got["hits"],got["negative_rejected"]),(1,1,0,1))
        self.assertEqual(got["ceiling"],0)
        self.assertEqual(got["false_abstention"],0)
    def test_candidate_specific_support_not_query_wide_admission(self):
        rows=[{"expected":"g","family":"exact","candidates":[("wrong",.9),("g",.2)]},
              {"expected":None,"family":"negative","candidates":[("other",.1)]}]
        self.assertEqual(m.metrics(rows,.5)["recall10"],0)
        self.assertEqual(m.metrics(rows,.15)["recall10"],1)
        self.assertEqual(m.metrics(rows,.15)["top1_supported"],0)
        self.assertEqual(m.metrics(rows,.15)["candidate_precision"],.5)
    def test_no_all_abstain_threshold(self):
        rows=[{"expected":"g","family":"exact","candidates":[("g",.1)]},
              {"expected":None,"family":"negative","candidates":[("other",.9)]}]
        self.assertEqual(m.choose(rows),(None,None))
    def test_singular_cues_not_invented_answer(self):
        x=m.features("¿Cuál es mi salario?","Trabajo como contador.",1,.8,.01,.2)
        self.assertEqual(len(x),len(m.FEATURES))
        self.assertTrue(all(math.isfinite(v) for v in x))
    def test_real_frozen_eval_source_not_training(self):
        self.assertFalse(set(m.TRAIN)&set(m.EVAL))
        d,_=m.fixture("memory_eval_holdout_v4.json")
        self.assertEqual((len(d["memories"]),len(d["cases"]),sum(c["expected"] is not None for c in d["cases"])),(50,200,100))
        self.assertEqual(len({c["group"] for c in d["cases"]}),25)
        from collections import defaultdict
        groups=defaultdict(list)
        for c in d["cases"]:groups[c["query"]].append(c)
        self.assertEqual(len(groups),198)
        self.assertEqual(sum(len(v)>1 for v in groups.values()),2)
        self.assertTrue(all(c["expected"] is None for v in groups.values() if len(v)>1 for c in v))
        with self.assertRaises(ValueError):m.fixture("memory_eval.json")
    def test_NLI_balanced(self):
        rows,_=nli.load()
        from collections import Counter
        self.assertEqual(Counter(r["label"] for r in rows),{"entailment":30,"neutral":30,"contradiction":30})
    def test_logistic_learns_simple_separation_not_zero(self):
        rows=[{"expected":"g","candidates":[{"id":"g","x":[1]*len(m.FEATURES)},{"id":"n","x":[-1]*len(m.FEATURES)}]},
              {"expected":None,"candidates":[{"id":"n","x":[-1]*len(m.FEATURES)}]}]
        model=m.fit(rows,[0])
        self.assertGreater(m.probability(model,[1]*len(m.FEATURES)),.8)
        self.assertLess(m.probability(model,[-1]*len(m.FEATURES)),.2)
if __name__=="__main__":unittest.main()
