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
pub fn evaluate(cases:&[Case],mut search:impl FnMut(&str)->Result<Vec<String>,String>)->Result<Report,String>{
 let mut positive=Metrics::default();let mut by_family:BTreeMap<String,Metrics>=BTreeMap::new();
 for c in cases{
  let hits=search(&c.query)?;
  if c.expected.is_some(){positive.add(c.expected.as_deref(),&hits)}
  by_family.entry(c.family.clone()).or_default().add(c.expected.as_deref(),&hits);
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
 #[test]fn ranks_and_rejection_are_correct(){
  let cases=vec![Case{family:"paraphrase".into(),query:"q".into(),expected:Some("b".into())},Case{family:"no_hit".into(),query:"none".into(),expected:None}];
  let r=evaluate(&cases,|q|Ok(if q=="q"{vec!["a".into(),"b".into()]}else{vec![]})).unwrap();
  assert_eq!(r.positive.mrr10,0.5);assert_eq!(r.positive.recall10,1.0);assert!((r.positive.ndcg10-1.0/3f64.log2()).abs()<1e-12);
  assert_eq!(r.by_family["no_hit"].rejected,1);
 }
}
