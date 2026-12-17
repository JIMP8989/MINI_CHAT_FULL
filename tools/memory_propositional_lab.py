"""MCF MEM-018R: offline research only; never reads a personal memory database.
Observed-corpus replay, not blind generalization or a production admission gate.
"""
import argparse
import hashlib
import json
import math
import unittest
from pathlib import Path

BASE = '2c9bae5c9fb7dae15214daec59acfea53304563193d9afa7568a57bee21f08fa'
FIXTURE_SHA = '21481251fbc94805ccdc300bdb7750768fc97804508432e24fd022b527967a62'
ROOT = Path(__file__).resolve().parents[1]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_json(path):
    return json.loads(path.read_bytes())


def metrics(cases, ranks):
    require(len(cases) == len(ranks), 'missing/extra rankings')
    p = n = hit = reject = wrong = abstain = 0
    mrr = 0.0
    for case, ids in zip(cases, ranks):
        require(isinstance(ids, list) and len(ids) == len(set(ids)), 'invalid ranking')
        gold = case['expected']
        if gold is None:
            n += 1
            reject += not ids
        else:
            p += 1
            if gold in ids[:10]:
                hit += 1
                mrr += 1 / (ids.index(gold) + 1)
            elif ids:
                wrong += 1
            else:
                abstain += 1
    require(p > 0 and n > 0, 'both classes required')
    return dict(p=p, n=n, hit=hit, rej=reject, mrr=mrr/p, wrong=wrong, pa=abstain)


def oracle(facts, obligations, pool):
    """Exact manually assigned keys; no gold ID or retrieval score at decision time.
    A conflict/unknown key yields no selected evidence. Fixed snapshot, singular
    slots only; no inference of temporal validity or support for open questions.
    """
    if not obligations or '?' in obligations:
        return []
    chosen = []
    for key in obligations:
        candidates = [(mid, f['value']) for mid in pool for f in facts[mid] if f['key'] == key]
        if not candidates or len({value for _, value in candidates}) != 1:
            return []
        mid = candidates[0][0]
        if mid not in chosen:
            chosen.append(mid)
    return chosen


def replay(fixture, receipt):
    raw = fixture.read_bytes()
    require(hashlib.sha256(raw).hexdigest() == FIXTURE_SHA, 'fixture hash mismatch')
    data = json.loads(raw)
    a = read_json(receipt)
    require(a['base_commit'] == BASE and a['fixture_sha256'] == FIXTURE_SHA and
            a['source_job'] == 154476167280 and a['source_run'] == 50102107618, 'receipt provenance')
    cases, memories = data['cases'], data['memories']
    ids = [m['id'] for m in memories]
    require(len(ids) == len(set(ids)) == 80 and len(cases) == 175, 'corpus dimensions')
    require(sum(c['expected'] is not None for c in cases) == 100, 'positive denominator')
    require(all(c['expected'] is None or c['expected'] in ids for c in cases), 'unknown gold ID')
    facts, obs, ranks = a['facts'], a['obligations'], a['rankings']
    require(set(facts) == set(ids) and len(obs) == len(cases), 'annotation completeness')
    for m in memories:
        fs = facts[m['id']]
        require(isinstance(fs, list) and fs, 'missing propositions')
        for f in fs:
            require(set(f) == {'key', 'value'} and isinstance(f['key'], str) and f['key'] and
                    f['key'] != '?' and isinstance(f['value'], str) and f['value'].strip() and
                    f['value'] in m['text'], 'invalid literal annotation')
    for i, (c, o) in enumerate(zip(cases, obs)):
        require(o['index'] == i and o['query'] == c['query'] and isinstance(o['key'], str) and o['key'],
                'obligation alignment')
    require(set(ranks) == {'baseline', 'dense_candidates', 'hybrid', 'lexical_candidates'}, 'ranking channels')
    for rr in ranks.values():
        require(len(rr) == len(cases), 'ranking completeness')
        for row in rr:
            require(isinstance(row, list) and len(row) == len(set(row)) and set(row) <= set(ids), 'ranking IDs')
    report = {name: metrics(cases, ranks[name]) for name in ('baseline', 'hybrid')}
    for name in ('baseline', 'hybrid'):
        reported = a['reported'][name]
        m = report[name]
        require(m['p'] == reported['positive']['n'] and
                math.isclose(m['hit']/m['p'], reported['positive']['recall10']) and
                math.isclose(m['mrr'], reported['positive']['mrr10']) and
                m['rej'] == reported['by_family']['no_hit']['rejected'], 'native metric parity')
    pools = {'admitted_only': ranks['hybrid'],
             'hybrid_lexical_union': [list(dict.fromkeys(x+y)) for x,y in zip(ranks['hybrid'], ranks['baseline'])],
             'full_pool': [ids for _ in cases]}
    for name, pool in pools.items():
        selected = [oracle(facts, [o['key']], row) for o, row in zip(obs, pool)]
        report[name] = metrics(cases, selected)
    report['unresolved'] = [o['index'] for o in obs if o['key'] == '?']
    require(report.keys() == a['exploratory_replay'].keys(), 'receipt metrics missing')
    for name, actual in report.items():
        expected = a['exploratory_replay'][name]
        if isinstance(actual, dict):
            require(actual.keys() == expected.keys() and all(math.isclose(actual[k], expected[k]) for k in actual), 'replay drift')
        else:
            require(actual == expected, 'annotation drift')
    return {'scope': 'OBSERVED_SINGLE_ANNOTATOR_ORACLE_NOT_BLIND', 'reader': 'NOT_RUN',
            'automatic_extraction': 'NOT_RUN', 'query_parser': 'NOT_RUN', 'metrics': report}


def calibrate(rows, thresholds, alpha=.10, delta=.05, min_coverage=.5):
    """Exact binomial CDF in log-space; thresholds fixed outside calibration.
    Labels must measure final correctness, observations must be independent.
    This is a research utility, never a replacement for canonical gates.
    """
    rows, thresholds = list(rows), tuple(thresholds)
    require(rows and thresholds and len(set(thresholds)) == len(thresholds), 'empty/duplicate protocol')
    require(0 < alpha < 1 and 0 < delta < 1 and 0 < min_coverage <= 1, 'invalid risk protocol')
    require(all(math.isfinite(t) for t in thresholds), 'invalid thresholds')
    require(all(math.isfinite(s) and type(ok) is bool for s,ok in rows), 'invalid labels or scores')
    out = []
    for t in thresholds:
        accepted = [ok for s,ok in rows if s >= t]
        n = len(accepted)
        if n == 0 or n/len(rows) < min_coverage:
            continue
        errors = accepted.count(False)
        terms = [math.lgamma(n+1)-math.lgamma(k+1)-math.lgamma(n-k+1)+
                 k*math.log(alpha)+(n-k)*math.log1p(-alpha) for k in range(errors+1)]
        high = max(terms)
        logp = high + math.log(sum(math.exp(z-high) for z in terms))
        if logp <= math.log(delta/len(thresholds)):
            out.append(dict(threshold=t, accepted=n, errors=errors, coverage=n/len(rows),
                            p_value=math.exp(logp), corrected_alpha=delta/len(thresholds)))
    return min(out, key=lambda x:x['threshold'], default=None)


class LabTests(unittest.TestCase):
    def test_oracle(self):
        f = {'a':[{'key':'user.home.city','value':'X'}], 'b':[{'key':'user.home.city','value':'Y'}],
             'c':[{'key':'other.home.city','value':'X'}], 'd':[{'key':'user.editor','value':'Z'}]}
        for keys,pool,expected in [(['user.home.city'],['c'],[]),(['user.home.colony'],['a'],[]),
             (['user.home.city'],['a','b'],[]),(['user.home.city','user.editor'],['a'],[]),
             (['user.home.city','user.editor'],['a','d'],['a','d']),(['?'],['a'],[]),([],['a'],[])]:
            with self.subTest(keys=keys,pool=pool):
                self.assertEqual(oracle(f,keys,pool),expected)

    def test_metrics(self):
        c=[{'expected':'a'},{'expected':'b'},{'expected':None}]
        self.assertEqual(metrics(c,[['a'],[],['x']]),dict(p=2,n=1,hit=1,rej=0,mrr=.5,wrong=0,pa=1))
        with self.assertRaises(ValueError): metrics(c,[['a']])
        with self.assertRaises(ValueError): metrics(c,[['a','a'],[],[]])

    def test_calibrate(self):
        self.assertIsNone(calibrate([(1,True)]*28,[.5]))
        self.assertIsNotNone(calibrate([(1,True)]*29,[.5]))
        self.assertIsNone(calibrate([(1,True)]*50,list(range(-9,1))))
        self.assertIsNotNone(calibrate([(1,True)]*51,list(range(-9,1))))
        self.assertIsNone(calibrate([(1,True)]*100,[2]))
        self.assertIsNone(calibrate([(1,True)]*100+[(0,False)]*500,[.5]))
        with self.assertRaises(ValueError): calibrate([(1,'false')],[.5])
        with self.assertRaises(ValueError): calibrate([(float('nan'),True)],[.5])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--self-test', action='store_true')
    parser.add_argument('--fixture', type=Path, default=ROOT/'tests/fixtures/memory_eval_holdout_v3.json')
    parser.add_argument('--receipt', type=Path, default=ROOT/'tests/fixtures/memory_propositional_lab_v3.json')
    args = parser.parse_args()
    if args.self_test:
        unittest.main(argv=[__file__])
    else:
        print(json.dumps(replay(args.fixture,args.receipt),indent=2,ensure_ascii=False))
