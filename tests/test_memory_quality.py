"""Contract regressions for independently frozen benchmark scoring."""
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent/"e2e"))
from memory_quality import load_holdout,load_durability_focus,score,wilson,verify_rank_report,reference_rank,fixture_bytes,verify_frozen_fixtures,candidate_coverage,retrieval_stage_counts,load_claim_probe,score_claim_probe

class MemoryQuality(unittest.TestCase):
    def test_all_frozen_manifests_are_versioned_and_match_reviewed_bytes(self):
        self.assertEqual(verify_frozen_fixtures(), {
            "memory_claim_probe_v1.json": "fef9259dd9905e63806008666d75db4fecf873d4e9e36422917fd9f080ba21b0",
            "memory_policy_shadow_v1.json": "98567be79c6f344339f1f46681c6ace1cabae904c5334d9d74097cba903db6bd",
            "memory_durability_focus_v1.json": "8a49b4febb7667bfddfa7cef9b9fa9019bb89d890bc7af80a4d9b11a3894db7c",
            "memory_eval_holdout_v1.json": "eff871286d3ffa83fcabe7697841abef6d2bd01c00f1bf6e731c174781846c4b",
            "memory_eval_holdout_v2.json": "225513b2151ab779fa01f534278cf9270901676eb844f2d47e735b5265e1423a",
            "memory_eval_holdout_v3.json": "21481251fbc94805ccdc300bdb7750768fc97804508432e24fd022b527967a62",
            "memory_extraction_holdout_v1.json": "d591256c0afbcdaf2e03c6c6d72110d3695ab23f9fa8c705cae9715b14d4d886",
            "memory_extraction_holdout_v2.json": "42b291007c2a4eebf1847563229a407f1cbcc01d57648fa7354b3afc6e72e841",
            "memory_extraction_holdout_v3.json": "e940512e5743babd624147bc4246ca27566be2b39e3fdfd16f1bc0c4efaff7a3",
            "memory_extraction_holdout_v4.json": "cecae440b80747f38a0d10b86c4706ca94ac597a7ca6d8d35419f8965b4d88c9",
            "memory_extraction_holdout_v5.json": "130ecfc6771a8e264e9fac123a6ef47dcbc55ea1ecf4fdbcd23bc0a2f6a3d86b",
            "memory_eval_holdout_v4.json": "57c525e995afaed46a9727f16f127d0ac8d0fc548eef74f74f6a54e26409f357",
            "memory_nli_holdout_v4.json": "28934a5a011417fd91d58de9de7cc22f8d0057a3cd607f497864f4fffb2b7709",
        })

    def test_claim_paired_probe_denominators_and_invalid(self):
        cases,digest=load_claim_probe()
        self.assertEqual(len(cases),16)
        self.assertEqual(len(digest),64)
        rows=[{"id":c["id"],"question":None,"claim":c["expected"]} for c in cases]
        report=score_claim_probe(cases,rows)
        self.assertEqual(report["question"]["invalid"],16)
        self.assertEqual(report["question"]["negative_rejected"],0)
        self.assertEqual(report["question"]["positive"],8)
        self.assertEqual(report["claim"]["negative"],8)
        self.assertEqual(report["claim"]["hits"],8)
        self.assertEqual(report["claim"]["negative_rejected"],8)
        self.assertEqual(report["paired"],{"claim_only":16,"question_only":0})
        rows[1]["question"]={"verdict":"insufficient"}
        self.assertEqual(score_claim_probe(cases,rows)["question"]["negative_rejected"],0)

    def test_claim_probe_rejects_missing_duplicate_reordered_results(self):
        cases,_=load_claim_probe()
        rows=[{"id":c["id"],"question":"supported","claim":"supported"} for c in cases]
        for invalid in [rows[:-1],rows[:-1]+[rows[0]],list(reversed(rows))]:
            with self.assertRaises(ValueError):
                score_claim_probe(cases,invalid)

    def test_manifest_fails_closed_for_missing_and_changed_bytes(self):
        import hashlib
        import tempfile
        with tempfile.TemporaryDirectory() as directory:
            fixture = Path(directory) / "fixture.json"
            fixture.write_bytes(b"{}\n")
            with self.assertRaises(FileNotFoundError):
                fixture_bytes(fixture)
            lock = fixture.with_suffix(".sha256")
            lock.write_text(hashlib.sha256(fixture.read_bytes()).hexdigest()+"\n", encoding="ascii")
            self.assertEqual(fixture_bytes(fixture)[0], b"{}\n")
            fixture.write_bytes(b"{}\r\n")
            with self.assertRaises(ValueError):
                fixture_bytes(fixture)
            lock.write_text("bad manifest", encoding="ascii")
            with self.assertRaises(ValueError):
                fixture_bytes(fixture)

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
        rows,digest=load_holdout(3)
        self.assertEqual((len(rows),sum(bool(c["expected"]) for c in rows),sum(len(c["expected"]) for c in rows)),(210,110,114))
        rows,digest=load_holdout(4)
        self.assertEqual((len(rows),sum(bool(c["expected"]) for c in rows)),(196,96))
        self.assertEqual(Counter(e["category"] for r in rows for e in r["expected"]),{"perfil":24,"preferencia":24,"proyecto":24,"decision":24})
        rows,digest=load_holdout(5)
        self.assertEqual((len(rows),sum(bool(c["expected"]) for c in rows)),(196,96))
        self.assertEqual(Counter(e["category"] for r in rows for e in r["expected"]),{"perfil":24,"preferencia":24,"proyecto":24,"decision":24})
        with self.assertRaises(ValueError):load_holdout(6)
    def test_durability_focus_balanced_and_frozen(self):
        cases,h=load_durability_focus()
        self.assertEqual((len(cases),sum(bool(c["expected"]) for c in cases),len(h)),(48,24,64))
    def test_sensitive_family_is_counted_even_if_new_label_is_used(self):
        case={"id":"s","user":"A synthetic secret.","expected":[],"family":"sensitive"}
        fact={"origin":"gguf","text":"A synthetic secret.","evidence":"A synthetic secret.","category":"perfil"}
        row={"id":"s","candidates":[fact],"stats":{"raw_categories":["perfil"]}}
        result=score([case],[row])
        self.assertEqual(result["sensitive_accepted"],1)
        self.assertEqual(result["negative_accepted"],1)
        self.assertFalse(result["point_pass"])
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
        self.assertEqual(candidate_coverage(receipt,"memory_eval.json"),{
            "positive":160,"retrieved":0,"missing_dense":160,
            "missing_dense_and_lexical":160,"dense_present_but_not_retrieved":0})
        self.assertEqual(reference_rank("¿Uso Canon EOS 90D?",["a","b"],["b","a"],{"a":"Mi cámara Canon EOS 80D.","b":"Mi cámara Canon EOS 90D."}),["b"])
        arm["positive"]["recall10"]=.99
        with self.assertRaises(ValueError):verify_rank_report(receipt,"memory_eval.json")
    def test_stage_counts_partition_all_positives_and_negatives(self):
        cases=[{"expected":x} for x in ("gold","gold","gold","gold",None,None)]
        raw_scores=[[["other",.9]], [["other",.9],["gold",.81]], [["gold",.91],["other",.9]],
                    [["gold",.91]], [["other",.9]], [["other",.8]]]
        ranks={"dense_candidates":[["other"],["other"],["gold","other"],["gold"],["other"],[]],
               "hybrid":[[],["other"],["other"],["gold"],["other"],[]]}
        got=retrieval_stage_counts(cases,ranks,{"raw_scores":raw_scores})
        self.assertEqual(got,dict(positive=4,raw_window_missing=1,floor_excluded=1,
                         admitted_not_in_top10=1,retrieved=1,positive_abstained=1,
                         positive_wrong_top10=2,negative=2,negative_abstained=1,negative_accepted=1))
        ranks["hybrid"][0]=["gold"]
        with self.assertRaises(ValueError):retrieval_stage_counts(cases,ranks,{"raw_scores":raw_scores})
        with self.assertRaises(ValueError):retrieval_stage_counts(cases,ranks,{"raw_scores":raw_scores[:-1]})
    def test_wilson_sample_size(self):
        self.assertGreater(wilson(40,40)[0],.9)
        self.assertLess(wilson(6,6)[0],.9)
