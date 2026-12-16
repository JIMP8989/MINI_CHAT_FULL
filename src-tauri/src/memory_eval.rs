//! Fixed labeled benchmark. Scores use actual rank, not success alone.
use serde::{Deserialize,Serialize};
use std::collections::BTreeMap;
#[derive(Deserialize)]
pub struct Corpus{pub memories:Vec<Example>,pub cases:Vec<Case>}
#[derive(Deserialize)]
pub struct Example{pub id:String,pub text:String}
#[derive(Deserialize)]
pub struct Case{pub family:String,pub query:String,pub expected:Option<String>}
#[derive(Clone,Default,Serialize)]
pub struct Metrics{pub n:usize,pub mrr10:f64,pub recall5:f64,pub recall10:f64,pub ndcg10:f64,pub rejected:usize}
impl Metrics{
 fn add(&mut self,expected:Option<&str>,hits:&[String]){
  self.n+=1;
  if let Some(id)=expected{
   if let Some(index)=hits.iter().take(10).position(|x|x==id){
    let rank=(index+1) as f64;self.mrr10+=1.0/rank;self.recall10+=1.0;if index<5{self.recall5+=1.0;}self.ndcg10+=1.0/(rank+1.0).log2();
   }
  }else if hits.is_empty(){self.rejected+=1}
 }
 fn finish(&mut self){if self.n>0{self.mrr10/=self.n as f64;self.recall10/=self.n as f64;self.recall5/=self.n as f64;self.ndcg10/=self.n as f64}}
}
#[derive(Serialize)]
pub struct Report{pub positive:Metrics,pub by_family:BTreeMap<String,Metrics>}
pub fn corpus()->Result<Corpus,String>{serde_json::from_str(include_str!("../../tests/fixtures/memory_eval.json")).map_err(|e|e.to_string())}
/// Separate frozen synthetic diagnostic (not used to tune the canonical gate).
pub fn holdout()->Result<Corpus,String>{
 let raw=include_str!("../../tests/fixtures/memory_eval_holdout_v1.json");
 use sha2::{Digest,Sha256};
 if format!("{:x}",Sha256::digest(raw.as_bytes()))!="eff871286d3ffa83fcabe7697841abef6d2bd01c00f1bf6e731c174781846c4b"{return Err("Hash del fixture independiente inválido".into())}
 let c:Corpus=serde_json::from_str(raw).map_err(|e|e.to_string())?;
 if c.memories.len()!=30||c.cases.len()!=160{return Err("Fixture independiente inválido".into())}
 Ok(c)
}
/// Prospective diagnostic: separate near-miss and distant negatives while
/// preserving the same aggregate abstention and original thresholds.
pub fn holdout_v2()->Result<Corpus,String>{
 let raw=include_str!("../../tests/fixtures/memory_eval_holdout_v2.json");
 use sha2::{Digest,Sha256};
 if format!("{:x}",Sha256::digest(raw.as_bytes()))!="225513b2151ab779fa01f534278cf9270901676eb844f2d47e735b5265e1423a"{return Err("Hash del segundo fixture independiente inválido".into())}
 let c:Corpus=serde_json::from_str(raw).map_err(|e|e.to_string())?;
 if c.memories.len()!=25||c.cases.len()!=200||c.cases.iter().filter(|q|q.family=="no_hit_near"&&q.expected.is_none()).count()!=75||c.cases.iter().filter(|q|q.family=="no_hit_distant"&&q.expected.is_none()).count()!=25||c.cases.iter().filter(|q|q.expected.is_some()).count()!=100{return Err("Segundo fixture independiente inválido".into())}
 Ok(c)
}
/// Fresh MEM-009 holdout, frozen before exploratory gate scoring. Distinct
/// topics plus 55 unqueried distractors. Original gates are unchanged.
pub fn holdout_v3()->Result<Corpus,String>{
 let raw=include_str!("../../tests/fixtures/memory_eval_holdout_v3.json");
 use sha2::{Digest,Sha256};
 if format!("{:x}",Sha256::digest(raw.as_bytes()))!="21481251fbc94805ccdc300bdb7750768fc97804508432e24fd022b527967a62"{return Err("Hash del tercer fixture independiente inválido".into())}
 let c:Corpus=serde_json::from_str(raw).map_err(|e|e.to_string())?;
 if c.memories.len()!=80||c.cases.len()!=175||c.cases.iter().filter(|q|q.expected.is_some()).count()!=100||c.cases.iter().filter(|q|q.family=="no_hit_near"&&q.expected.is_none()).count()!=50||c.cases.iter().filter(|q|q.family=="no_hit_distant"&&q.expected.is_none()).count()!=25{return Err("Tercer fixture independiente inválido".into())}
 Ok(c)
}
/// Separately count positives wholly rejected and negatives wrongly admitted.
#[derive(Serialize)]
pub struct GateMetrics{pub positive_total:usize,pub positive_rejected:usize,pub negative_total:usize,pub negative_accepted:usize,pub false_abstention_rate:f64,pub false_acceptance_rate:f64}
pub fn gate_metrics(cases:&[Case],ranks:&[Vec<String>])->Result<GateMetrics,String>{
 if cases.len()!=ranks.len(){return Err("Evaluación de abstención desalineada".into())}
 let mut pt=0;let mut pr=0;let mut nt=0;let mut na=0;
 for (c,h) in cases.iter().zip(ranks){if c.expected.is_some(){pt+=1;if h.is_empty(){pr+=1}}else{nt+=1;if !h.is_empty(){na+=1}}}
 if pt==0||nt==0{return Err("Evaluación de abstención sin positivos o negativos".into())}
 Ok(GateMetrics{positive_total:pt,positive_rejected:pr,negative_total:nt,negative_accepted:na,false_abstention_rate:pr as f64/pt as f64,false_acceptance_rate:na as f64/nt as f64})
}
pub fn evaluate(cases:&[Case],mut search:impl FnMut(&str)->Result<Vec<String>,String>)->Result<Report,String>{
 let mut positive=Metrics::default();let mut by_family:BTreeMap<String,Metrics>=BTreeMap::new();
 for c in cases{
  let hits=search(&c.query)?;
  if c.expected.is_some(){positive.add(c.expected.as_deref(),&hits)}
  by_family.entry(c.family.clone()).or_default().add(c.expected.as_deref(),&hits);
  // Additional negative strata never change the denominator of aggregate
  // abstention, and positive families retain their original definitions.
  if matches!(c.family.as_str(),"no_hit_near"|"no_hit_distant"){by_family.entry("no_hit".into()).or_default().add(c.expected.as_deref(),&hits);}
 }
 positive.finish();for m in by_family.values_mut(){m.finish()}
 Ok(Report{positive,by_family})
}
pub fn qualifies(report:&Report)->bool{
 report.positive.mrr10>=0.55&&report.positive.recall10>=0.75&&
 ["paraphrase","synonym","crosslang"].iter().all(|f|report.by_family.get(*f).is_some_and(|m|m.mrr10>=0.45))&&
 report.by_family.get("no_hit").is_some_and(|m|m.n>=40&&m.rejected*5>=m.n*4)
}
/// Gate requires meaningful recall gains, not just overall improvement.
pub fn improves(baseline:&Report,hybrid:&Report)->bool{
 if !qualifies(hybrid)||hybrid.positive.mrr10<=baseline.positive.mrr10{return false}
 let (Some(b),Some(h))=(baseline.by_family.get("exact"),hybrid.by_family.get("exact")) else{return false};
 if h.mrr10+1e-9<b.mrr10||h.recall5+1e-9<b.recall5{return false}
 for f in ["synonym","paraphrase"]{
  let (Some(b),Some(h))=(baseline.by_family.get(f),hybrid.by_family.get(f)) else{return false};
  if h.recall5+1e-9<b.recall5+0.10{return false}
 }
 let (Some(b),Some(h))=(baseline.by_family.get("no_hit"),hybrid.by_family.get("no_hit")) else{return false};
 h.n==b.n&&h.rejected>=b.rejected
}
#[derive(Serialize)]
pub struct Paired{pub wins:usize,pub losses:usize,pub ties:usize,pub two_sided_sign_p:f64}
/// Group paired reciprocal-rank differences by note, rather than treating
/// four paraphrases of one note as independent observations. Descriptive only.
pub fn paired(cases:&[Case],baseline:&[Vec<String>],hybrid:&[Vec<String>])->Result<Paired,String>{
 if cases.len()!=baseline.len()||cases.len()!=hybrid.len(){return Err("Evaluación desalineada".into())}
 let mut groups=BTreeMap::<String,f64>::new();
 let rr=|id:&str,hits:&[String]|hits.iter().take(10).position(|x|x==id).map_or(0.0,|i|1.0/(i+1) as f64);
 for ((case,b),h) in cases.iter().zip(baseline).zip(hybrid){if let Some(id)=&case.expected{*groups.entry(id.clone()).or_default()+=rr(id,h)-rr(id,b);}}
 let wins=groups.values().filter(|x|**x>1e-9).count();let losses=groups.values().filter(|x|**x< -1e-9).count();let ties=groups.len()-wins-losses;
 let n=wins+losses;let k=wins.min(losses);let mut term=0.5f64.powi(n as i32);let mut p=term;
 for i in 1..=k{term*=((n-i+1) as f64)/(i as f64);p+=term;}
 Ok(Paired{wins,losses,ties,two_sided_sign_p:(2.0*p).min(1.0)})
}
#[cfg(test)]
mod tests{
 use super::*;
 #[test]fn paired_comparison_and_gate_reject_exact_regression(){
  let cases=vec![Case{family:"exact".into(),query:"q".into(),expected:Some("a".into())},Case{family:"synonym".into(),query:"s".into(),expected:Some("a".into())}];
  let base=vec![vec!["a".into()],vec![]];let better=vec![vec!["a".into()],vec!["a".into()]];
  let p=paired(&cases,&base,&better).unwrap();assert_eq!(p.wins,1);assert_eq!(p.losses,0);assert_eq!(p.two_sided_sign_p,1.0);
  let corpus=corpus().unwrap();let perfect=evaluate(&corpus.cases,|q|Ok(corpus.cases.iter().find(|c|c.query==q).and_then(|c|c.expected.clone()).into_iter().collect())).unwrap();
  let poor=evaluate(&corpus.cases,|_|Ok(vec![])).unwrap();assert!(improves(&poor,&perfect));
  let mut degraded=evaluate(&corpus.cases,|q|Ok(corpus.cases.iter().find(|c|c.query==q&&c.family!="exact").and_then(|c|c.expected.clone()).into_iter().collect())).unwrap();
  degraded.positive.mrr10=1.0;assert!(!improves(&perfect,&degraded));
 }
 #[test]fn prospective_negative_strata_share_aggregate_gate(){
  let corpus=holdout_v2().unwrap();
  let report=evaluate(&corpus.cases,|_|Ok(vec![])).unwrap();
  assert_eq!(report.positive.n,100);assert_eq!(report.by_family["no_hit"].n,100);
  assert_eq!(report.by_family["no_hit_near"].rejected,75);assert_eq!(report.by_family["no_hit_distant"].rejected,25);
  assert!(!qualifies(&report));
 }
 #[test]fn gate_reports_false_abstention_and_false_acceptance_separately(){
  let corpus=holdout_v3().unwrap();let ranks=corpus.cases.iter().map(|c|if c.expected.is_none(){vec!["wrong".into()]}else{vec![]}).collect::<Vec<_>>();
  let m=gate_metrics(&corpus.cases,&ranks).unwrap();
  assert_eq!((m.positive_total,m.positive_rejected,m.negative_total,m.negative_accepted),(100,100,75,75));
  assert_eq!(m.false_abstention_rate,1.0);assert_eq!(m.false_acceptance_rate,1.0);
  assert!(gate_metrics(&corpus.cases,&ranks[..1]).is_err());
 }
 #[test]fn ranks_and_rejection_are_correct(){
  let cases=vec![Case{family:"paraphrase".into(),query:"q".into(),expected:Some("b".into())},Case{family:"no_hit".into(),query:"none".into(),expected:None}];
  let r=evaluate(&cases,|q|Ok(if q=="q"{vec!["a".into(),"b".into()]}else{vec![]})).unwrap();
  assert_eq!(r.positive.mrr10,0.5);assert_eq!(r.positive.recall10,1.0);assert!((r.positive.ndcg10-1.0/3f64.log2()).abs()<1e-12);
  assert_eq!(r.by_family["no_hit"].rejected,1);
 }
}
