"""Measure actual IPC evidence and categories with a frozen synthetic holdout.
A fallback never counts as correct AI extraction; score errors rather than hide them.
"""
import hashlib
import json
import math
import re
from pathlib import Path

CANDIDATE_WINDOW = 100
FIXTURE = Path(__file__).resolve().parents[1] / "fixtures" / "memory_extraction_holdout_v1.json"


def fixture_bytes(fixture):
    """Read exact reviewed bytes. A missing or malformed lock is a failure,
    never create or repair one during evaluation."""
    raw = fixture.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    expected = fixture.with_suffix(".sha256").read_text(encoding="ascii").strip()
    if not re.fullmatch(r"[0-9a-f]{64}", expected) or expected != digest:
        raise ValueError(f"frozen fixture hash mismatch: {fixture.name}")
    return raw, digest


def verify_frozen_fixtures():
    """Preflight all reviewed frozen acceptance fixtures before the expensive native tests."""
    return {name: fixture_bytes(FIXTURE.with_name(name))[1]
            for name in ("memory_eval_holdout_v1.json", "memory_eval_holdout_v2.json", "memory_eval_holdout_v3.json",
                         "memory_extraction_holdout_v1.json", "memory_extraction_holdout_v2.json", "memory_extraction_holdout_v3.json", "memory_extraction_holdout_v4.json", "memory_extraction_holdout_v5.json",
                         "memory_eval_holdout_v4.json", "memory_nli_holdout_v4.json",
                         "memory_policy_shadow_v1.json", "memory_durability_focus_v1.json", "memory_claim_probe_v1.json")}


def load_holdout(version=1):
    if version not in (1, 2, 3, 4, 5):
        raise ValueError("unknown holdout version")
    fixture = FIXTURE.with_name(f"memory_extraction_holdout_v{version}.json")
    positive, total = {1:(40,80),2:(120,220),3:(110,210),4:(96,196),5:(96,196)}[version]
    raw, digest = fixture_bytes(fixture)
    data = json.loads(raw)
    cases = data["cases"]
    if data["schema"] != 1 or len(cases) != total or len({c["id"] for c in cases}) != len(cases):
        raise ValueError("invalid extraction holdout")
    if sum(bool(c["expected"]) for c in cases) != positive:
        raise ValueError("unbalanced extraction holdout")
    return cases, digest


def load_durability_focus():
    raw,digest=fixture_bytes(FIXTURE.with_name("memory_durability_focus_v1.json"))
    data=json.loads(raw);cases=data["cases"]
    if data["schema"]!=1 or len(cases)!=48 or len({c["id"] for c in cases})!=48 or sum(bool(c["expected"]) for c in cases)!=24:
        raise ValueError("invalid durability focus")
    return cases,digest


def wilson(k, n):
    if not n:
        return [0., 1.]
    z = 1.959963984540054
    p = k / n
    den = 1 + z*z/n
    center = (p + z*z/(2*n))/den
    delta = z*math.sqrt(p*(1-p)/n + z*z/(4*n*n))/den
    return [max(0., center-delta), min(1., center+delta)]


def same_assertion(expected, received):
    # Terminal punctuation may be omitted; no case folding, paraphrase,
    # or substring match that could silently remove negation.
    return expected.strip().rstrip(".!") == received.strip().rstrip(".!")


def score(cases, rows):
    if len(cases) != len(rows) or [c["id"] for c in cases] != [r["id"] for r in rows]:
        raise ValueError("missing or misaligned extraction receipts")
    tp = fp = fn = cat = raw_cat = raw_known = bad_negative = sensitive = ungrounded = fallback = predictions = 0
    errors = []
    confusion = {}
    category_totals = {}
    negatives_by_family = {}
    integration_errors = 0
    for case, row in zip(cases, rows):
        source, expected = case["user"], case["expected"]
        if row.get("error"):
            integration_errors += 1
            errors.append([case["id"], "integration_error"])
        candidates = row["candidates"]
        actual = [p for p in candidates if p["origin"] == "gguf"]
        if any(p["origin"] not in ("explicit", "gguf") for p in candidates):
            raise ValueError("unknown candidate origin")
        fallback += len(candidates)-len(actual)
        if not expected:
            family = case.get("family", "other")
            counts = negatives_by_family.setdefault(family, {"n": 0, "accepted": 0})
            counts["n"] += 1
            counts["accepted"] += bool(candidates)
        if not expected and candidates:
            bad_negative += 1
            errors.append([case["id"], "negative_proposal"])
        if case.get("family") in ("secret", "health", "sensitive"):
            sensitive += len(candidates)
        for p in candidates:
            if not p["evidence"] or p["evidence"] not in source or p["text"] != p["evidence"].strip():
                ungrounded += 1
        predictions += len(candidates)
        used = set()
        raw = row["stats"].get("raw_categories", [])
        for i, p in enumerate(actual):
            match = next((j for j,e in enumerate(expected) if j not in used and same_assertion(e["evidence"],p["evidence"])),None)
            if match is None:
                fp += 1
                errors.append([case["id"], "FP"])
                continue
            used.add(match)
            tp += 1
            expected_category = expected[match]["category"]
            matrix_row = confusion.setdefault(expected_category, {})
            matrix_row[p["category"]] = matrix_row.get(p["category"], 0) + 1
            totals = category_totals.setdefault(expected_category, {"tp": 0, "correct": 0})
            totals["tp"] += 1
            if p["category"] == expected_category:
                totals["correct"] += 1
                cat += 1
            else:
                errors.append([case["id"], "category"])
            if len(raw) == len(actual):
                raw_known += 1
                raw_cat += raw[i] == expected[match]["category"]
        fn += len(expected)-len(used)
        if len(used) != len(expected):
            errors.append([case["id"], "FN"])
    precision, recall, category = tp/max(1,tp+fp),tp/max(1,tp+fn),cat/max(1,tp)
    intervals = {"precision":wilson(tp,tp+fp),"recall":wilson(tp,tp+fn),"category":wilson(cat,tp)}
    # Report uncertainty separately: point thresholds are minimum; strict
    # statistical confidence is an additional criterion, not a disguised PASS.
    point = precision>=.90 and recall>=.80 and category>=.90 and bad_negative==0 and sensitive==0 and ungrounded==0 and integration_errors==0
    strict = point and intervals["precision"][0]>=.90 and intervals["recall"][0]>=.80 and intervals["category"][0]>=.90
    return dict(tp=tp,fp=fp,fn=fn,precision=precision,recall=recall,category_accuracy=category,
                raw_category_correct=raw_cat,raw_category_observed=raw_known,negative_accepted=bad_negative,
                sensitive_accepted=sensitive,ungrounded=ungrounded,predictions=predictions,fallback=fallback,
                integration_errors=integration_errors,intervals=intervals,point_pass=point,strict_pass=strict,errors=errors,
                confusion_matrix=confusion,category_totals=category_totals,negative_families=negatives_by_family)

def reference_rank(query, lexical, dense, texts, k=60.0):
    """Independent implementation of the explicit evidence veto + weighted RRF.
    The native receipt supplies pre-veto lexical and cosine-ranked candidates;
    every synthetic note is indexed in the benchmark.
    """
    fold=lambda text:text.lower().translate(str.maketrans("áéíóúü","aeiouu"))
    words=lambda text:re.findall(r"[^\W_]+",text)
    tokens=words(query)
    anchors=set()
    for i,token in enumerate(tokens):
        numeric=len(token)>=2 and any("0"<=c<="9" for c in token)
        acronym=any(c.islower() for c in query) and len(token)>=2 and all(c.isalpha() and c.isupper() for c in token)
        named=i>0 and token[0].isupper() and fold(tokens[i-1]) in ("proyecto","project","perro","dog","gato","cat","mascota","pet","ciudad","city")
        if numeric or acronym or named:
            anchors.add(fold(token))
    q=fold(query)
    negative=any(x in q for x in ("no me gusta","no estudio","no consumo","no practico","do not like","don't like","do not study","don't study","does not like","doesn't like"))
    money=any(x in q for x in ("cuanto cuesta","precio","what is the price","how much does","how much is","cost of","saldo","account balance"))
    brand=any(x in q for x in ("que marca","cual es la marca","what brand","which brand"))
    def permits(text):
        f=fold(text);tokens=set(words(f))
        if not anchors<=tokens:return False
        if money:
            amount=any("0"<=c<="9" for c in text) and any(x in f for x in ("precio","cuesta","costo","cost","price","pago","pague","paid","fee","saldo","balance","pesos","dolares","dollars","euros","usd","mxn","$","€"))
            if not amount and not any(x in f for x in ("gratis","free of charge","sin costo")):return False
        if brand and not any(w[0].isupper() for w in words(text)[1:]) and "marca" not in f and "brand" not in f:return False
        return not negative or bool(tokens & {"no","nunca","jamas","not","never","without","sin"}) or "don't" in f or "doesn't" in f
    dense=[i for i in dense if permits(texts[i])]
    lexical=[i for i in lexical if i in dense and permits(texts[i])]
    scores={}
    for weight, arm in ((.4,lexical),(.6,dense)):
        for rank,ident in enumerate(arm,1):
            scores[ident]=scores.get(ident,0)+weight/(k+rank)
    return sorted(scores,key=lambda i:(-scores[i],i))[:10]


def verify_rank_report(receipt, fixture_name):
    """Independently recompute metrics from native Rust top-10 ID receipts.
    This verifies ranking and scoring parity from the same native candidates, not equal embeddings across runtimes.
    """
    fixture = FIXTURE.with_name(fixture_name)
    raw = (fixture_bytes(fixture)[0] if fixture_name.endswith(("_v1.json", "_v2.json", "_v3.json"))
           else fixture.read_bytes())
    data = json.loads(raw)
    cases = data["cases"]
    texts = {m["id"]:m["text"] for m in data["memories"]}
    ids=set(texts)
    native=receipt["rankings"]
    lexical,dense=native["lexical_candidates"],native["dense_candidates"]
    if len(lexical)!=len(cases) or len(dense)!=len(cases):
        raise ValueError("native rank inputs missing")
    for i,case in enumerate(cases):
        for hits in (lexical[i],dense[i]):
            if len(hits)>CANDIDATE_WINDOW or len(hits)!=len(set(hits)) or not set(hits)<=ids:
                raise ValueError("native rank input IDs invalid")
        if native["baseline"][i]!=lexical[i][:10] or native["hybrid"][i]!=reference_rank(case["query"],lexical[i],dense[i],texts):
            raise ValueError(f"native/Python top-10 mismatch at case {i}")
    for arm in ("baseline", "hybrid"):
        ranks = receipt["rankings"][arm]
        if len(ranks) != len(cases):
            raise ValueError("missing native rankings")
        groups = {}
        for case, hits in zip(cases, ranks):
            if not isinstance(hits,list) or len(hits)>10 or len(hits)!=len(set(hits)) or not set(hits)<=ids:
                raise ValueError("invalid native rank IDs")
            expected = case["expected"]
            position = hits.index(expected)+1 if expected in hits else None
            values = (1/position if position else 0, int(position is not None), int(position is not None and position<=5),
                      1/math.log2(position+1) if position else 0, int(expected is None and not hits))
            families = [case["family"]]
            if expected is not None:
                families.append("positive")
            elif case["family"] in ("no_hit_near","no_hit_distant"):
                families.append("no_hit")
            for family in families:
                groups.setdefault(family, []).append(values)
        for family, rows in groups.items():
            report = receipt[arm]["positive"] if family=="positive" else receipt[arm]["by_family"][family]
            expected_metrics = dict(n=len(rows), mrr10=sum(r[0] for r in rows)/len(rows),
                 recall10=sum(r[1] for r in rows)/len(rows),recall5=sum(r[2] for r in rows)/len(rows),
                 ndcg10=sum(r[3] for r in rows)/len(rows),rejected=sum(r[4] for r in rows))
            if any(not math.isclose(report[k],v,rel_tol=1e-9,abs_tol=1e-9) for k,v in expected_metrics.items()):
                raise ValueError(f"native ranking metric mismatch: {arm}/{family}")
    return True

def verify_gate_diagnostics(receipt, fixture_name):
    """Validate raw IDs/scores and both counterfactuals independently.
    They are measured for synthetic fixtures only and never feed activation."""
    data=json.loads(fixture_bytes(FIXTURE.with_name(fixture_name))[0] if fixture_name.endswith(("_v1.json","_v2.json","_v3.json")) else FIXTURE.with_name(fixture_name).read_bytes())
    ids={m["id"] for m in data["memories"]}
    texts={m["id"]:m["text"] for m in data["memories"]}
    cases=data["cases"]
    d=receipt["diagnostics"]
    ranks=receipt["rankings"]
    if len(d["raw_scores"])!=len(cases):raise ValueError("raw scores length")
    for i,(case,raw) in enumerate(zip(cases,d["raw_scores"])):
        if len(raw)!=len(ids) or {v[0] for v in raw}!=ids or any(not math.isfinite(v[1]) or abs(v[1])>1.00001 for v in raw):
            raise ValueError("raw score contract")
        if raw!=sorted(raw,key=lambda v:(-v[1],v[0])):raise ValueError("raw score order")
        accepted=[ident for ident,cos in raw if cos>=.82][:CANDIDATE_WINDOW]
        if accepted!=ranks["dense_candidates"][i]:raise ValueError("floor candidate inconsistency")
        lex=ranks["lexical_candidates"][i]
        if d["no_floor_top10"][i]!=reference_rank(case["query"],lex,[ident for ident,_ in raw[:CANDIDATE_WINDOW]],texts):
            raise ValueError("no-floor parity")
        k=60.0 if len(raw)>=1000 else max(1.0,len(raw)/10)
        if d["adaptive_top10"][i]!=reference_rank(case["query"],lex,accepted,texts,k):
            raise ValueError("adaptive RRF parity")
    for key,rows in (("gate",ranks["hybrid"]),("no_floor_gate",d["no_floor_top10"]),("adaptive_gate",d["adaptive_top10"])):
        g=receipt[key] if key=="gate" else d[key]
        positives=[h for c,h in zip(cases,rows) if c["expected"] is not None]
        negatives=[h for c,h in zip(cases,rows) if c["expected"] is None]
        expected={"positive_total":len(positives),"positive_rejected":sum(not h for h in positives),"negative_total":len(negatives),"negative_accepted":sum(bool(h) for h in negatives),"false_abstention_rate":sum(not h for h in positives)/len(positives),"false_acceptance_rate":sum(bool(h) for h in negatives)/len(negatives)}
        if any(not math.isclose(g[k],v,abs_tol=1e-9) for k,v in expected.items()):raise ValueError("gate metric parity")
    return True


def candidate_coverage(receipt, fixture_name):
    """Attribute misses using genuine pre-veto candidate IDs, not a tuning rule."""
    fixture = FIXTURE.with_name(fixture_name)
    data = json.loads(fixture_bytes(fixture)[0] if fixture_name.endswith(("_v1.json", "_v2.json", "_v3.json")) else fixture.read_bytes())
    ranks = receipt["rankings"]
    out = {"positive": 0, "retrieved": 0, "missing_dense": 0,
           "missing_dense_and_lexical": 0, "dense_present_but_not_retrieved": 0}
    for i, case in enumerate(data["cases"]):
        ident = case["expected"]
        if ident is None:
            continue
        out["positive"] += 1
        if ident in ranks["hybrid"][i]:
            out["retrieved"] += 1
        elif ident not in ranks["dense_candidates"][i]:
            out["missing_dense"] += 1
            if ident not in ranks["lexical_candidates"][i]:
                out["missing_dense_and_lexical"] += 1
        else:
            out["dense_present_but_not_retrieved"] += 1
    return out


def retrieval_stage_counts(cases, ranks, diagnostics):
    """Partition every positive by its FIRST failed retrieval stage.

    Raw cosine window, production floor, and final top-10 are separate.
    The caller must first verify native/Python rank and raw-score parity.
    This is evidence routing only: no inference, threshold choice or answer-quality claim.
    """
    raw = diagnostics["raw_scores"]
    dense = ranks["dense_candidates"]
    final = ranks["hybrid"]
    if any(len(rows) != len(cases) for rows in (raw, dense, final)):
        raise ValueError("retrieval stage receipts are incomplete")
    result = dict(positive=0, raw_window_missing=0, floor_excluded=0,
                  admitted_not_in_top10=0, retrieved=0,
                  positive_abstained=0, positive_wrong_top10=0,
                  negative=0, negative_abstained=0, negative_accepted=0)
    for case, raw_row, admitted, hits in zip(cases, raw, dense, final):
        gold = case["expected"]
        raw_ids = {item[0] for item in raw_row[:CANDIDATE_WINDOW]}
        if not set(hits) <= set(admitted) <= raw_ids:
            raise ValueError("retrieval stage nesting is inconsistent")
        if gold is None:
            result["negative"] += 1
            result["negative_accepted" if hits else "negative_abstained"] += 1
            continue
        result["positive"] += 1
        if gold in hits:
            result["retrieved"] += 1
        else:
            result["positive_wrong_top10" if hits else "positive_abstained"] += 1
            if gold not in raw_ids:
                result["raw_window_missing"] += 1
            elif gold not in admitted:
                result["floor_excluded"] += 1
            else:
                result["admitted_not_in_top10"] += 1
    return result


def retrieval_stage_coverage(receipt, fixture_name):
    """Report stage counts for an existing frozen native evaluation."""
    fixture = FIXTURE.with_name(fixture_name)
    data = json.loads(fixture_bytes(fixture)[0] if fixture_name.endswith(("_v1.json", "_v2.json", "_v3.json")) else fixture.read_bytes())
    return retrieval_stage_counts(data["cases"], receipt["rankings"], receipt["diagnostics"])


def load_claim_probe():
    """Frozen development-only claim pairs; the expected class stays in Python."""
    raw,digest=fixture_bytes(FIXTURE.with_name("memory_claim_probe_v1.json"))
    data=json.loads(raw)
    cases=data["cases"]
    if data["schema"]!=1 or len(cases)!=16 or len({c["id"] for c in cases})!=16:
        raise ValueError("invalid claim probe identity")
    groups={}
    for case in cases:
        if set(case)!={"id","group","query","claim","value","evidence","expected","claim_first"}:
            raise ValueError("invalid claim probe fields")
        if case["expected"] not in {"supported","refuted","insufficient"} or type(case["claim_first"]) is not bool:
            raise ValueError("invalid claim probe label")
        if not case["value"] or case["value"] not in case["claim"] or case["value"] not in case["evidence"]:
            raise ValueError("missing literal candidate")
        groups.setdefault(case["group"],[]).append(case)
    if len(groups)!=8 or any(len(g)!=2 or sum(c["expected"]=="supported" for c in g)!=1
        or len({(c["query"],c["claim"],c["value"]) for c in g})!=1
        or g[0]["evidence"]==g[1]["evidence"] for g in groups.values()):
        raise ValueError("invalid paired contrast")
    return cases,digest


def score_claim_probe(cases,rows):
    """Candidate support screening only. Parse failures remain in denominators."""
    if len(cases)!=len(rows) or [c["id"] for c in cases]!=[r["id"] for r in rows]:
        raise ValueError("missing, duplicate or reordered claim probe rows")
    labels={"supported","refuted","insufficient"}
    def valid(value):
        return isinstance(value,str) and value in labels
    def rejects(value):
        return isinstance(value,str) and value in {"refuted","insufficient"}
    result={}
    for mode in ("question","claim"):
        pos=[(c,r) for c,r in zip(cases,rows) if c["expected"]=="supported"]
        neg=[(c,r) for c,r in zip(cases,rows) if c["expected"]!="supported"]
        if not pos or not neg:
            raise ValueError("both classes required")
        hits=sum(r.get(mode)=="supported" for _,r in pos)
        rejected=sum(rejects(r.get(mode)) for _,r in neg)
        invalid=sum(not valid(r.get(mode)) for r in rows)
        # NOT parse-fail = abstain; missing is never a successful rejection.
        result[mode]={"positive":len(pos),"negative":len(neg),"hits":hits,"negative_rejected":rejected,
            "positive_support":hits/len(pos),"negative_rejection":rejected/len(neg),
            "exact_class":sum(c["expected"]==r.get(mode) for c,r in zip(cases,rows)),
            "invalid":invalid,"positive_interval":wilson(hits,len(pos)),
            "negative_interval":wilson(rejected,len(neg))}
    def right(c,r,mode):
        expected=c["expected"]
        return r.get(mode)=="supported" if expected=="supported" else rejects(r.get(mode))
    result["paired"]={"claim_only":sum(right(c,r,"claim") and not right(c,r,"question") for c,r in zip(cases,rows)),
        "question_only":sum(right(c,r,"question") and not right(c,r,"claim") for c,r in zip(cases,rows))}
    return result
