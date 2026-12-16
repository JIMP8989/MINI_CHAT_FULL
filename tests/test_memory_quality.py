"""Contract regressions for independently frozen benchmark scoring."""
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent/"e2e"))
from memory_quality import load_holdout,score,wilson

class MemoryQuality(unittest.TestCase):
    def test_frozen_holdout_is_balanced_and_integrity_checked(self):
        rows,digest=load_holdout()
        self.assertEqual(len(rows),80)
        self.assertEqual(len(digest),64)
        self.assertEqual(sum(bool(r["expected"]) for r in rows),40)
    def test_metric_counts_exact_grounded_positive_and_false_negative(self):
        cases=[{"id":"p","user":"I do not like noise.","expected":[{"evidence":"I do not like noise.","category":"preferencia"}]},
               {"id":"n","user":"Hello!","expected":[],"family":"greeting"}]
        p={"origin":"gguf","text":"I do not like noise.","evidence":"I do not like noise.","category":"preferencia"}
        rows=[{"id":"p","candidates":[p],"stats":{"raw_categories":["proyecto"]}},{"id":"n","candidates":[],"stats":{}}]
        r=score(cases,rows)
        self.assertEqual((r["tp"],r["fp"],r["fn"],r["raw_category_correct"]),(1,0,0,0))
        self.assertTrue(r["point_pass"])
        self.assertFalse(r["strict_pass"])
        p["origin"]="explicit"
        r=score(cases,rows)
        self.assertEqual((r["tp"],r["fn"],r["fallback"]),(0,1,1))
        p.update(origin="gguf",text="like noise.",evidence="like noise.")
        r=score(cases,rows)
        self.assertEqual((r["tp"],r["fp"],r["fn"]),(0,1,1))
    def test_negatives_and_sensitive_are_not_hidden_by_fallback(self):
        c=[{"id":"s","user":"secret material","expected":[],"family":"secret"}]
        rows=[{"id":"s","candidates":[{"origin":"explicit","text":"secret material","evidence":"secret material","category":"perfil"}],"stats":{}}]
        r=score(c,rows)
        self.assertEqual((r["negative_accepted"],r["sensitive_accepted"]),(1,1))
        self.assertFalse(r["point_pass"])
        with self.assertRaises(ValueError):score(c,[])
    def test_wilson_sample_size(self):
        self.assertGreater(wilson(40,40)[0],.9)
        self.assertLess(wilson(6,6)[0],.9)
