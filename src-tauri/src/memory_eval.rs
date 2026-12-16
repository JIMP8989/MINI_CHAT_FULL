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
pub struct Metrics{pub n:usize,pub mrr10:f64,pub recall10:f64,pub ndcg10:f64,pub rejected:usize}
impl Metrics{
 fn add(&mut self,expected:Option<&str>,hits:&[String]){
  self.n+=1;
  if let Some(id)=expected{
   if let Some(index)=hits.iter().take(10).position(|x|x==id){
    let rank=(index+1) as f64;self.mrr10+=1.0/rank;self.recall10+=1.0;self.ndcg10+=1.0/(rank+1.0).log2();
   }
  }else if hits.is_empty(){self.rejected+=1}
 }
 fn finish(&mut self){if self.n>0{self.mrr10/=self.n as f64;self.recall10/=self.n as f64;self.ndcg10/=self.n as f64}}
}
#[derive(Serialize)]
pub struct Report{pub positive:Metrics,pub by_family:BTreeMap<String,Metrics>}
pub fn corpus()->Result<Corpus,String>{serde_json::from_str(include_str!("../../tests/fixtures/memory_eval.json")).map_err(|e|e.to_string())}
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
 report.by_family.get("no_hit").is_some_and(|m|m.n>=10&&m.rejected>=8)
}
#[cfg(test)]
mod tests{
 use super::*;
 #[test]fn ranks_and_rejection_are_correct(){
  let cases=vec![Case{family:"paraphrase".into(),query:"q".into(),expected:Some("b".into())},Case{family:"no_hit".into(),query:"none".into(),expected:None}];
  let r=evaluate(&cases,|q|Ok(if q=="q"{vec!["a".into(),"b".into()]}else{vec![]})).unwrap();
  assert_eq!(r.positive.mrr10,0.5);assert_eq!(r.positive.recall10,1.0);assert!((r.positive.ndcg10-1.0/3f64.log2()).abs()<1e-12);
  assert_eq!(r.by_family["no_hit"].rejected,1);
 }
}
