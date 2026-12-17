//! Test-only parity of numerical inference for the supervised LAB model.
//! No runtime hook; the gate is not accepted. Feature extraction is Python-only.
use serde::Deserialize;
#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Model { indices:Vec<usize>, mean:Vec<f64>, scale:Vec<f64>, weights:Vec<f64>, bias:f64 }
fn score(m:&Model,x:&[f64])->Result<f64,&'static str>{
 let n=m.indices.len();
 if n==0||m.mean.len()!=n||m.scale.len()!=n||m.weights.len()!=n||!m.bias.is_finite()||x.iter().any(|a|!a.is_finite()){return Err("invalid dimensions or input")}
 let mut seen=std::collections::HashSet::new();let mut z=m.bias;
 for i in 0..n {
  let j=m.indices[i];
  if j>=x.len()||!seen.insert(j)||!m.mean[i].is_finite()||!m.scale[i].is_finite()||m.scale[i]<=0.||!m.weights[i].is_finite(){return Err("invalid model")}
  z+=m.weights[i]*(x[j]-m.mean[i])/m.scale[i];
 }
 if !z.is_finite(){return Err("overflow")}
 let y=if z>=0.{1./(1.+(-z).exp())}else{let e=z.exp();e/(1.+e)};
 Ok(y)
}
#[test]
fn fitted_python_weights_match_rust_numerical_predictions(){
 let v:serde_json::Value=serde_json::from_str(include_str!("../../tests/fixtures/memory_verifier_lab_golden.json")).unwrap();
 let rows=v["golden"].as_array().unwrap();assert_eq!(rows.len(),78);
 for r in rows{
  let m:Model=serde_json::from_value(v["model"]["variants"][r["variant"].as_str().unwrap()]["model"].clone()).unwrap();
  let x:Vec<f64>=serde_json::from_value(r["x"].clone()).unwrap();
  let expected=r["score"].as_f64().unwrap();
  assert!((score(&m,&x).unwrap()-expected).abs()<1e-12,"numeric parity mismatch");
 }
}
#[test]
fn malformed_models_fail_closed(){
 let mut m=Model{indices:vec![0],mean:vec![0.],scale:vec![1.],weights:vec![1.],bias:0.};
 assert!(score(&m,&[f64::NAN]).is_err());assert!(score(&m,&[]).is_err());
 m.scale[0]=0.;assert!(score(&m,&[0.]).is_err());m.scale[0]=1.;m.weights.clear();assert!(score(&m,&[0.]).is_err());
}
