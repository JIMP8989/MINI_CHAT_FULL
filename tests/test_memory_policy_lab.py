import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from memory_policy_frontier import audit,auc_point_lower_bound
from memory_policy_lab import frozen,metrics
from memory_policy_reader_probe import selected

class PolicyLabTests(unittest.TestCase):
    def test_roc_necessary_bound_not_trapezoid(self):
        self.assertAlmostEqual(auc_point_lower_bound(.75,.20),.60)
        self.assertAlmostEqual(auc_point_lower_bound(.95,.20),.76)
        with self.assertRaises(ValueError):auc_point_lower_bound(2,.2)
    def test_auc_above_0775_does_not_guarantee_joint_gate(self):
        pos=[{"expected":"g","family":"positive","candidates":[("g",1 if i<74 else .7)]} for i in range(100)]
        neg=[{"expected":None,"family":"negative","candidates":[("n",.8 if i<21 else .2)]} for i in range(100)]
        r=audit(pos+neg)
        self.assertGreater(r["auroc"],.94)
        self.assertEqual(r["points_recall_abstention"],0)
        self.assertEqual(r["points_all_three"],0)
    def test_empty_or_nonfinite_refused(self):
        for s in [float("nan"),float("inf"),-1]:
            with self.assertRaises(ValueError):audit([{"expected":"g","candidates":[("g",s)]}])
        with self.assertRaises(ValueError):audit([])
    def test_ties_do_not_allow_partial_acceptance(self):
        rows=[{"expected":"g","family":"positive","candidates":[("g",.8)]},{"expected":None,"family":"negative","candidates":[("n",.8)]}]
        self.assertEqual(audit(rows)["points_all_three"],0)
    def test_positive_unsupported_remains_positive(self):
        rows=[{"expected":["g"],"proof":[]},{"expected":[],"proof":[]}]
        self.assertEqual((metrics(rows,"proof")["recall"],metrics(rows,"proof")["abstention"]),(0,1))
    def test_candidate_specific_metric(self):
        rows=[{"expected":["g","alias"],"proof":["alias","wrong"]},{"expected":[],"proof":["bad"]}]
        r=metrics(rows,"proof")
        self.assertEqual((r["hits"],r["unsupported_ids"],r["rejected"]),(1,2,0))
    def test_reader_probe_is_fixed_and_balanced(self):
        fixture,_=frozen("memory_eval_holdout_v4.json")
        a=selected(fixture);self.assertEqual(a,selected(fixture))
        self.assertEqual((len(a),len(set(a)),sum(fixture["cases"][i]["expected"] is not None for i in a)),(24,24,12))
    def test_frozen_shadow_coverage_and_scope(self):
        f,h=frozen("memory_policy_shadow_v1.json")
        cases=[c for g in f["groups"] for c in g["cases"]]
        self.assertEqual((len(cases),sum(bool(c["expected"]) for c in cases),len(h)),(60,30,64))
        self.assertEqual(len({c["id"] for c in cases}),60)
        for g in f["groups"]:
            ids={x["id"] for x in g["notes"]}
            self.assertTrue(all(set(c["expected"])<=ids for c in g["cases"]))
if __name__=="__main__":unittest.main()
