//! Optional generation parameters. Omitted values leave the upstream defaults intact.
use serde::{Deserialize,Serialize};
#[derive(Clone,Default,Deserialize,Serialize)]
#[serde(default,deny_unknown_fields)]
pub struct Sampling{
 #[serde(skip_serializing_if="Option::is_none")]pub top_p:Option<f32>,
 #[serde(skip_serializing_if="Option::is_none")]pub top_k:Option<u32>,
 #[serde(skip_serializing_if="Option::is_none")]pub min_p:Option<f32>,
 #[serde(skip_serializing_if="Option::is_none")]pub repeat_penalty:Option<f32>,
 #[serde(skip_serializing_if="Option::is_none")]pub seed:Option<u32>,
}
impl Sampling{
 pub fn validate(&self)->Result<(),String>{
  if self.top_p.is_some_and(|n|!n.is_finite()||n<=0.0||n>1.0)||self.min_p.is_some_and(|n|!n.is_finite()||!(0.0..=1.0).contains(&n))||self.top_k.is_some_and(|n|n>1000)||self.repeat_penalty.is_some_and(|n|!n.is_finite()||!(0.5..=2.0).contains(&n)){return Err("Parámetros de muestreo fuera de límites".into())}
  Ok(())
 }
 pub fn merge(&self,body:&mut serde_json::Value)->Result<(),String>{
  self.validate()?;
  let v=serde_json::to_value(self).map_err(|e|e.to_string())?;
  let obj=body.as_object_mut().ok_or("Petición inválida")?;
  for(k,v)in v.as_object().ok_or("Muestreo inválido")?{obj.insert(k.clone(),v.clone());}Ok(())
 }
}
#[cfg(test)]mod tests{use super::*;
 #[test]fn defaults_omitted(){let mut v=serde_json::json!({"stream":true});Sampling::default().merge(&mut v).unwrap();assert_eq!(v,serde_json::json!({"stream":true}));}
 #[test]fn valid_and_invalid(){let mut v=serde_json::json!({});Sampling{top_p:Some(0.9),seed:Some(42),..Default::default()}.merge(&mut v).unwrap();assert_eq!(v["seed"],42);assert!(Sampling{top_p:Some(1.2),..Default::default()}.validate().is_err());assert!(Sampling{min_p:Some(f32::NAN),..Default::default()}.validate().is_err());}
}
