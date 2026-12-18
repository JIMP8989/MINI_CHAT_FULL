//! Deterministic, bounded retrieval primitives. Scores rank evidence candidates;
//! they do not establish truth, approval or epistemic support. The caller must
//! supply a consistent, authenticated snapshot of admissible IDs from SQLite
//! before any fusion, traversal or vector scoring.
use std::collections::{BTreeMap, BTreeSet};

pub const MAX_IDS: usize = 8_192;
const MAX_CHANNELS: usize = 16;
const MAX_EDGES: usize = 65_536;
const MAX_ITERATIONS: usize = 256;
const MAX_DIM: usize = 4_096;

pub type Hits = Vec<(String, f64)>;

fn valid_id(s: &str) -> bool {
    !s.is_empty() && s.len() <= 256 && !s.chars().any(char::is_control)
}

fn check_snapshot(admissible: &BTreeSet<String>, limit: usize) -> Result<(), String> {
    if admissible.len() > MAX_IDS || limit > MAX_IDS {
        return Err("hybrid: candidate budget exceeded".into());
    }
    if admissible.iter().any(|id| !valid_id(id)) {
        return Err("hybrid: invalid admissible ID".into());
    }
    Ok(())
}

fn ranked(mut hits: Hits, limit: usize) -> Hits {
    // Stable by ID, even when multiple channels or graph paths give equal scores.
    hits.sort_by(|a, b| b.1.total_cmp(&a.1).then_with(|| a.0.cmp(&b.0)));
    hits.truncate(limit);
    hits
}

pub struct RankChannel<'a> {
    pub name: &'a str,
    pub weight: f64,
    pub ids: &'a [String],
}

/// Weighted reciprocal rank fusion; O(C*N*log(N)) bounded by explicit budgets.
/// Filter and deduplicate before assigning ranks. Different channels may
/// legitimately mention the same candidate: that is the intended fusion.
pub fn rrf(
    channels: &[RankChannel<'_>],
    admissible: &BTreeSet<String>,
    k: f64,
    limit: usize,
) -> Result<Hits, String> {
    check_snapshot(admissible, limit)?;
    if channels.is_empty() || channels.len() > MAX_CHANNELS {
        return Err("rrf: invalid number of channels".into());
    }
    if !k.is_finite() || k <= 0.0 || k > 1e6 {
        return Err("rrf: invalid k".into());
    }
    let mut ordered: Vec<_> = channels.iter().collect();
    ordered.sort_by(|a, b| a.name.cmp(b.name));
    let mut channel_names = BTreeSet::new();
    let mut totals: BTreeMap<String, f64> = BTreeMap::new();
    for channel in ordered {
        if !valid_id(channel.name)
            || !channel_names.insert(channel.name)
            || !channel.weight.is_finite()
            || channel.weight <= 0.0
            || channel.ids.len() > MAX_IDS
        {
            return Err("rrf: invalid or duplicate channel, weight or budget".into());
        }
        let mut seen = BTreeSet::new();
        let mut rank = 0;
        for id in channel.ids {
            if !valid_id(id) {
                return Err("rrf: invalid candidate ID".into());
            }
            if !admissible.contains(id) || !seen.insert(id) {
                continue;
            }
            rank += 1;
            let score = totals.entry(id.clone()).or_insert(0.0);
            // Keep the existing MCF denominator operation order for
            // fractional k in diagnostic/ablation configurations.
            let contribution = channel.weight / (k + (rank - 1) as f64 + 1.0);
            if contribution <= 0.0 || !contribution.is_finite() {
                return Err("rrf: contribution overflow or underflow".into());
            }
            *score += contribution;
            if !score.is_finite() {
                return Err("rrf: score overflow".into());
            }
        }
    }
    Ok(ranked(totals.into_iter().collect(), limit))
}

#[derive(Debug, Clone, PartialEq)]
pub struct Edge {
    pub from: String,
    pub to: String,
    pub weight: f64,
}

#[derive(Debug, Clone, PartialEq)]
pub struct GraphRanking {
    pub hits: Hits,
    pub iterations: usize,
    pub residual: f64,
    /// False means the iteration budget was exhausted; callers must not treat
    /// such scores as a converged ranking or silently fuse them.
    pub converged: bool,
}

/// Personalized PageRank with directed weighted edges and multiple weighted
/// seeds. The admissible subgraph is induced *before* traversal: hidden or
/// revoked vertices cannot appear or connect visible records. Unknown and
/// unauthorized endpoints are indistinguishable under this input contract.
/// Each iteration is O(V+E), with deterministic graph construction and sums.
/// Dangling-node mass is returned to the personalization distribution.
pub fn personalized_pagerank(
    admissible: &BTreeSet<String>,
    edges: &[Edge],
    seeds: &[(String, f64)],
    damping: f64,
    tolerance: f64,
    max_iterations: usize,
    limit: usize,
) -> Result<GraphRanking, String> {
    check_snapshot(admissible, limit)?;
    if edges.len() > MAX_EDGES
        || seeds.is_empty()
        || seeds.len() > MAX_IDS
        || max_iterations == 0
        || max_iterations > MAX_ITERATIONS
        || !damping.is_finite()
        || damping <= 0.0
        || damping >= 1.0
        || !tolerance.is_finite()
        || !(1e-12..=1e-2).contains(&tolerance)
    {
        return Err("pagerank: invalid parameter or computation budget".into());
    }

    let ids: Vec<_> = admissible.iter().collect();
    let indices: BTreeMap<&str, usize> = ids
        .iter()
        .enumerate()
        .map(|(i, id)| (id.as_str(), i))
        .collect();
    let n = ids.len();
    let mut personalization = vec![0.0; n];
    for (id, weight) in seeds {
        let index = *indices
            .get(id.as_str())
            .ok_or("pagerank: seed not admissible")?;
        if !weight.is_finite() || *weight <= 0.0 || personalization[index] != 0.0 {
            return Err("pagerank: invalid or duplicate seed".into());
        }
        personalization[index] = *weight;
    }
    let seed_total: f64 = personalization.iter().sum();
    if !seed_total.is_finite() || seed_total <= 0.0 {
        return Err("pagerank: invalid total seed weight".into());
    }
    for weight in &mut personalization {
        let normalized = *weight / seed_total;
        if *weight > 0.0 && normalized == 0.0 {
            return Err("pagerank: seed underflow".into());
        }
        *weight = normalized;
    }

    let mut ordered_edges = BTreeMap::new();
    for edge in edges {
        if !valid_id(&edge.from) || !valid_id(&edge.to) {
            return Err("pagerank: invalid endpoint ID".into());
        }
        if let (Some(&from), Some(&to)) =
            (indices.get(edge.from.as_str()), indices.get(edge.to.as_str()))
        {
            if !edge.weight.is_finite() || edge.weight <= 0.0 {
                return Err("pagerank: invalid admissible edge weight".into());
            }
            if ordered_edges.insert((from, to), edge.weight).is_some() {
                return Err("pagerank: duplicate admissible edge".into());
            }
        }
    }
    let mut adjacency = vec![Vec::<(usize, f64)>::new(); n];
    let mut outgoing = vec![0.0_f64; n];
    for ((from, to), weight) in ordered_edges {
        outgoing[from] += weight;
        if !outgoing[from].is_finite() {
            return Err("pagerank: outgoing weight overflow".into());
        }
        adjacency[from].push((to, weight));
    }
    for (from, links) in adjacency.iter_mut().enumerate() {
        for (_, weight) in links {
            *weight /= outgoing[from];
            if *weight <= 0.0 {
                return Err("pagerank: transition underflow".into());
            }
        }
    }

    let mut probability = personalization.clone();
    let mut residual = 0.0;
    let mut iterations = 0;
    for iteration in 1..=max_iterations {
        let dangling: f64 = probability
            .iter()
            .zip(&outgoing)
            .filter(|(_, sum)| **sum == 0.0)
            .map(|(p, _)| *p)
            .sum();
        let restart = 1.0 - damping + damping * dangling;
        let mut next: Vec<f64> = personalization.iter().map(|s| s * restart).collect();
        for (from, links) in adjacency.iter().enumerate() {
            for &(to, transition) in links {
                next[to] += damping * probability[from] * transition;
            }
        }
        if next.iter().any(|p| !p.is_finite() || *p < 0.0) {
            return Err("pagerank: invalid probability".into());
        }
        let mass: f64 = next.iter().sum();
        if !mass.is_finite() || (mass - 1.0).abs() > 1e-8 {
            return Err("pagerank: probability mass not conserved".into());
        }
        residual = next
            .iter()
            .zip(&probability)
            .map(|(a, b)| (a - b).abs())
            .sum();
        probability = next;
        iterations = iteration;
        if residual <= tolerance {
            break;
        }
    }
    // Do not promote unreachable candidates on account of a zero-score tie.
    let hits: Hits = ids.into_iter()
        .zip(probability)
        .filter(|(_, p)| *p > 0.0)
        .map(|(id, p)| (id.clone(), p))
        .collect();
    Ok(GraphRanking {
        hits: ranked(hits, limit),
        iterations,
        residual,
        converged: residual <= tolerance,
    })
}

/// The fingerprint includes runtime, weights, tokenizer, pooling, L2
/// normalization and the extraction/query instruction contract. The hash of
/// the instruction contract must cover both supported document and query
/// formats. It is not a substitute for verifying actual model artifacts.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct VectorSpace {
    pub model_sha256: String,
    pub tokenizer_sha256: String,
    pub runtime_sha256: String,
    pub instructions_sha256: String,
    pub pooling: String,
    pub normalization: String,
    pub dimension: usize,
}

impl VectorSpace {
    pub fn validate(&self) -> Result<(), String> {
        fn sha(s: &str) -> bool {
            s.len() == 64 && s.bytes().all(|b| b.is_ascii_digit() || (b'a'..=b'f').contains(&b))
        }
        if !sha(&self.model_sha256)
            || !sha(&self.tokenizer_sha256)
            || !sha(&self.runtime_sha256)
            || !sha(&self.instructions_sha256)
            || !matches!(self.pooling.as_str(), "mean" | "last" | "cls")
            || self.normalization != "l2"
            || !(1..=MAX_DIM).contains(&self.dimension)
        {
            return Err("dense: invalid vector-space identity".into());
        }
        Ok(())
    }
}

#[derive(Debug, Clone, PartialEq)]
pub struct Embedding {
    pub space: VectorSpace,
    pub values: Vec<f32>,
}

impl Embedding {
    fn norm(&self) -> Result<f64, String> {
        self.space.validate()?;
        if self.values.len() != self.space.dimension || self.values.iter().any(|x| !x.is_finite()) {
            return Err("dense: invalid vector dimensions or values".into());
        }
        let norm = self.values.iter().map(|&x| f64::from(x).powi(2)).sum::<f64>().sqrt();
        // These are declared L2-normalized vectors; reject bad output instead
        // of silently rewriting a malformed or incompatible model artifact.
        if !norm.is_finite() || (norm - 1.0).abs() > 1e-3 {
            return Err("dense: invalid L2 normalization".into());
        }
        Ok(norm)
    }
}

/// Exact cosine ranking of a bounded, authorized candidate snapshot. It does
/// not posit a relevance threshold; existing calibrated acceptance thresholds
/// remain a separate policy. Complexity is O(N*D + N*log(N)).
pub fn dense_cosine(
    query: &Embedding,
    rows: &[(String, Embedding)],
    admissible: &BTreeSet<String>,
    limit: usize,
) -> Result<Hits, String> {
    check_snapshot(admissible, limit)?;
    if rows.len() > MAX_IDS {
        return Err("dense: row budget exceeded".into());
    }
    let query_norm = query.norm()?;
    let mut seen = BTreeSet::new();
    let mut hits = Vec::new();
    for (id, row) in rows {
        if !valid_id(id) {
            return Err("dense: invalid candidate ID".into());
        }
        if !admissible.contains(id) {
            continue;
        }
        if !seen.insert(id) {
            return Err("dense: duplicate admissible vector".into());
        }
        if row.space != query.space {
            return Err("dense: incompatible vector space".into());
        }
        let row_norm = row.norm()?;
        let dot: f64 = query.values.iter().zip(&row.values)
            .map(|(&a, &b)| f64::from(a) * f64::from(b)).sum();
        let cosine = dot / (query_norm * row_norm);
        if !cosine.is_finite() || cosine.abs() > 1.0 + 1e-9 {
            return Err("dense: invalid cosine".into());
        }
        // Canonical zero permits a lexical tie even for a negative-zero
        // result; total_cmp intentionally distinguishes signed zero.
        let score = if cosine == 0.0 { 0.0 } else { cosine.clamp(-1.0, 1.0) };
        hits.push((id.clone(), score));
    }
    Ok(ranked(hits, limit))
}

#[cfg(test)]
mod tests {
    use super::*;

    fn ids(values: &[&str]) -> BTreeSet<String> {
        values.iter().map(|s| s.to_string()).collect()
    }
    fn list(values: &[&str]) -> Vec<String> {
        values.iter().map(|s| s.to_string()).collect()
    }
    fn channel<'a>(name: &'a str, weight: f64, ids: &'a [String]) -> RankChannel<'a> {
        RankChannel { name, weight, ids }
    }
    fn edge(from: &str, to: &str, weight: f64) -> Edge {
        Edge { from: from.into(), to: to.into(), weight }
    }
    fn seed(id: &str, weight: f64) -> (String, f64) {
        (id.into(), weight)
    }
    fn graph(nodes: &[&str], edges: &[Edge], seeds: &[(String, f64)]) -> GraphRanking {
        personalized_pagerank(&ids(nodes), edges, seeds, 0.85, 1e-10, 256, MAX_IDS).unwrap()
    }
    fn space() -> VectorSpace {
        VectorSpace { model_sha256: "a".repeat(64), tokenizer_sha256: "b".repeat(64),
            runtime_sha256: "c".repeat(64), instructions_sha256: "d".repeat(64),
            pooling: "last".into(), normalization: "l2".into(), dimension: 2 }
    }
    fn vec2(a: f32, b: f32) -> Embedding {
        Embedding { space: space(), values: vec![a, b] }
    }
    fn near(a: f64, b: f64) { assert!((a - b).abs() < 1e-8, "{a} != {b}"); }

    #[test]
    fn rrf_preserves_historical_weights_and_filtered_ranks() {
        let a = list(&["hidden", "a", "a", "b"]);
        let b = list(&["b", "a"]);
        let hit = rrf(&[channel("lex", 0.4, &a), channel("dense", 0.6, &b)],
            &ids(&["a", "b"]), 60.0, 2).unwrap();
        assert_eq!((&hit[0].0[..], &hit[1].0[..]), ("b", "a"));
        near(hit[0].1, 0.4/62.0 + 0.6/61.0);
        near(hit[1].1, 0.4/61.0 + 0.6/62.0);
        let clean = list(&["a","b"]);
        let reversed = rrf(&[channel("dense",0.6,&b),channel("lex",0.4,&clean)],
            &ids(&["a","b"]),60.0,2).unwrap();
        assert_eq!(hit,reversed);
    }

    #[test]
    fn rrf_empty_candidates_and_lexical_ties() {
        let a = list(&["b", "a"]);
        let b = list(&["a", "b"]);
        let ch = [channel("a", 1.0, &a), channel("b", 1.0, &b)];
        let hit = rrf(&ch, &ids(&["a","b"]), 10.0, 1).unwrap();
        assert_eq!(hit[0].0,"a");
        assert!(rrf(&ch, &ids(&[]), 10.0, 0).unwrap().is_empty());
    }

    #[test]
    fn rrf_rejects_invalid_configuration() {
        let a = list(&["a"]);
        let good = channel("lex",1.0,&a);
        for k in [f64::NAN, f64::INFINITY, 0.0, -1.0, 1e9] {
            assert!(rrf(std::slice::from_ref(&good),&ids(&["a"]),k,1).is_err());
        }
        for w in [f64::NAN,f64::INFINITY,0.0,-1.0] {
            assert!(rrf(&[channel("lex",w,&a)],&ids(&["a"]),10.0,1).is_err());
        }
        assert!(rrf(&[channel("x",1.0,&a),channel("x",2.0,&a)],&ids(&["a"]),10.0,1).is_err());
        assert!(rrf(&[channel("x",1.0,&a)],&ids(&["a"]),10.0,MAX_IDS+1).is_err());
        assert!(rrf(&[channel("x",1.0,&list(&["\n"]))],&ids(&["a"]),10.0,1).is_err());
    }

    #[test]
    fn pagerank_two_cycle_matches_closed_form() {
        let res = graph(&["a","b","z"], &[edge("a","b",1.0),edge("b","a",1.0)], &[seed("a",1.0)]);
        assert!(res.converged);
        assert_eq!(res.hits.len(),2);
        assert_eq!(res.hits[0].0,"a");
        near(res.hits[0].1,1.0/1.85);
        near(res.hits[1].1,0.85/1.85);
    }

    #[test]
    fn pagerank_dangling_and_multiseed() {
        let res = graph(&["a","b","z"],&[],&[seed("b",3.0),seed("a",1.0)]);
        assert!(res.converged);
        assert_eq!(res.hits.len(),2);
        assert_eq!(res.hits[0].0,"b");
        near(res.hits[0].1,0.75);
        near(res.hits[1].1,0.25);
    }

    #[test]
    fn pagerank_authorization_breaks_hidden_bridge() {
        let nodes = &["a","b","c"];
        let e = [edge("a","hidden",1.0),edge("hidden","c",1.0),edge("a","b",1.0)];
        let res = graph(nodes,&e,&[seed("a",1.0)]);
        let clean = graph(nodes,&[edge("a","b",1.0)],&[seed("a",1.0)]);
        assert_eq!(res,clean);
        assert_eq!(res.hits.len(),2);
        assert!(!res.hits.iter().any(|(id,_)| id=="c" || id=="hidden"));
    }

    #[test]
    fn pagerank_order_invariance_and_edge_weights() {
        let a = [edge("a","b",1.0),edge("a","c",3.0),edge("c","a",2.0)];
        let b = [a[2].clone(),a[1].clone(),a[0].clone()];
        let first = graph(&["a","b","c"],&a,&[seed("a",1.0),seed("b",2.0)]);
        let second = graph(&["a","b","c"],&b,&[seed("b",2.0),seed("a",1.0)]);
        assert_eq!(first,second);
        let one = graph(&["a","b","c"],&a,&[seed("a",1.0)]);
        assert!(one.hits.iter().find(|x|x.0=="c").unwrap().1 >
            one.hits.iter().find(|x|x.0=="b").unwrap().1);
    }

    #[test]
    fn pagerank_bad_seeds_and_edges_are_explicit() {
        let nodes = ids(&["a","b"]);
        let call = |e: &[Edge], s: &[(String,f64)]| personalized_pagerank(&nodes,e,s,0.85,1e-10,256,2);
        for w in [0.0,-1.0,f64::NAN,f64::INFINITY] {
            assert!(call(&[],&[seed("a",w)]).is_err());
            assert!(call(&[edge("a","b",w)],&[seed("a",1.0)]).is_err());
        }
        assert!(call(&[],&[]).is_err());
        assert!(call(&[],&[seed("absent",1.0)]).is_err());
        assert!(call(&[],&[seed("a",1.0),seed("a",1.0)]).is_err());
        assert!(call(&[edge("a","b",1.0),edge("a","b",1.0)],&[seed("a",1.0)]).is_err());
        assert!(call(&[],&[seed("a",f64::MAX),seed("b",f64::MAX)]).is_err());
        assert!(call(&[edge("a","b",f64::MAX),edge("a","a",f64::MAX)],&[seed("a",1.0)]).is_err());
    }

    #[test]
    fn pagerank_iteration_budget_not_convergence() {
        let res = personalized_pagerank(&ids(&["a","b"]),
            &[edge("a","b",1.0),edge("b","a",1.0)],&[seed("a",1.0)],0.85,1e-10,1,2).unwrap();
        assert!(!res.converged);
        assert_eq!(res.iterations,1);
        assert!(res.residual > 1.0);
        for damping in [0.0,1.0,f64::NAN] {
            assert!(personalized_pagerank(&ids(&["a"]),&[],&[seed("a",1.0)],
                damping,1e-10,10,1).is_err());
        }
        assert!(personalized_pagerank(&ids(&["a"]),&[],&[seed("a",1.0)],
            0.85,f64::NAN,10,1).is_err());
    }

    #[test]
    fn dense_exact_ranks_filter_and_tie() {
        let rows = vec![("a".into(),vec2(0.0,1.0)),("z".into(),vec2(1.0,0.0)),
            ("b".into(),vec2(0.0,-1.0)),("c".into(),vec2(-1.0,0.0)),
            ("hidden".into(),vec2(f32::NAN,0.0))];
        let hit = dense_cosine(&vec2(1.0,0.0),&rows,&ids(&["a","b","c","z"]),4).unwrap();
        assert_eq!(hit,vec![("z".into(),1.0),("a".into(),0.0),("b".into(),0.0),("c".into(),-1.0)]);
        assert!(dense_cosine(&vec2(1.0,0.0),&rows,&ids(&[]),0).unwrap().is_empty());
    }

    #[test]
    fn dense_rejects_dim_norm_nan_infinity_duplicate_and_space() {
        let allowed = ids(&["a"]);
        let query = vec2(1.0,0.0);
        let call = |row: Embedding| dense_cosine(&query,&[("a".to_owned(),row)],&allowed,1);
        for row in [vec2(0.0,0.0),vec2(f32::NAN,0.0),vec2(f32::INFINITY,0.0),
            vec2(f32::MAX,0.0),vec2(2.0,0.0)] {
            assert!(call(row).is_err());
        }
        let mut bad = vec2(1.0,0.0);
        bad.values.pop();
        assert!(call(bad).is_err());
        for i in 0..4 {
            let mut bad = vec2(1.0,0.0);
            match i {
                0 => bad.space.model_sha256 = "e".repeat(64),
                1 => bad.space.tokenizer_sha256 = "e".repeat(64),
                2 => bad.space.runtime_sha256 = "e".repeat(64),
                _ => bad.space.instructions_sha256 = "e".repeat(64)
            }
            assert!(call(bad).is_err());
        }
        let mut bad = query.clone();
        bad.space.model_sha256 = "not-a-sha".into();
        assert!(dense_cosine(&bad,&[],&allowed,1).is_err());
        assert!(dense_cosine(&query,&[("a".into(),query.clone()),("a".into(),query.clone())],
            &allowed,1).is_err());
    }
}
