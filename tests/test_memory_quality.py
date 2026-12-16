"""Contract regressions for independently frozen benchmark scoring."""
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent/"e2e"))
from memory_quality import load_holdout,score,wilson,verify_rank_report,reference_rank

class MemoryQuality(unittest.TestCase):
    def test_frozen_holdout_is_balanced_and_integrity_checked(self):
        rows,digest=load_holdout()
        self.assertEqual(len(rows),80)
        self.assertEqual(len(digest),64)
        self.assertEqual(sum(bool(r["expected"]) for r in rows),40)
    def test_prospective_holdout_balanced_and_stratified(self):
        rows,digest=load_holdout(2)
        self.assertEqual(len(rows),220)
        self.assertEqual(len(digest),64)
        from collections import Counter
        self.assertEqual(Counter(e["category"] for r in rows for e in r["expected"]),
                         {"perfil":30,"preferencia":30,"proyecto":30,"decision":30})
        with self.assertRaises(ValueError):load_holdout(3)
    def test_metric_counts_exact_grounded_positive_and_false_negative(self):
        cases=[{"id":"p","user":"I do not like noise.","expected":[{"evidence":"I do not like noise.","category":"preferencia"}]},
               {"id":"n","user":"Hello!","expected":[],"family":"greeting"}]
        p={"origin":"gguf","text":"I do not like noise.","evidence":"I do not like noise.","category":"preferencia"}
        rows=[{"id":"p","candidates":[p],"stats":{"raw_categories":["proyecto"]}},{"id":"n","candidates":[],"stats":{}}]
        r=score(cases,rows)
        self.assertEqual((r["tp"],r["fp"],r["fn"],r["raw_category_correct"]),(1,0,0,0))
        self.assertEqual(r["confusion_matrix"],{"preferencia":{"preferencia":1}})
        self.assertEqual(r["negative_families"],{"greeting":{"n":1,"accepted":0}})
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
    def test_rank_receipt_parity_rejects_inconsistent_metrics(self):
        import json
        from memory_quality import FIXTURE
        data=json.loads(FIXTURE.with_name("memory_eval.json").read_text(encoding="utf-8"))
        ranks=[[] for c in data["cases"]]
        metric=lambda n,positive:{"n":n,"mrr10":0.,"recall10":0.,"recall5":0.,
            "ndcg10":0.,"rejected":0 if positive else n}
        arm={"positive":metric(160,True),"by_family":{f:metric(40,f!="no_hit") for f in ("exact","paraphrase","synonym","crosslang","no_hit")}}
        receipt={"rankings":{"baseline":ranks,"hybrid":ranks,"lexical_candidates":ranks,"dense_candidates":ranks},"baseline":arm,"hybrid":arm}
        self.assertTrue(verify_rank_report(receipt,"memory_eval.json"))
        self.assertEqual(reference_rank("¿Uso Canon EOS 90D?",["a","b"],["b","a"],{"a":"Mi cámara Canon EOS 80D.","b":"Mi cámara Canon EOS 90D."}),["b"])
        arm["positive"]["recall10"]=.99
        with self.assertRaises(ValueError):verify_rank_report(receipt,"memory_eval.json")
    def test_wilson_sample_size(self):
        self.assertGreater(wilson(40,40)[0],.9)
        self.assertLess(wilson(6,6)[0],.9)
