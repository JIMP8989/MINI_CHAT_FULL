//! CPU-only E5 memory and optional sequential Qwen3 source ordering using the installed, attested llama.cpp runtime.
//! No network, ONNX binaries, model downloads, or untrusted SQLite extension loading.
use crate::{engine::{self,Profile},process::ManagedChild};
use std::{fs,net::TcpListener,path::Path,sync::atomic::{AtomicBool,Ordering},time::Duration,collections::HashMap};
use serde_json::{json,Value};
use tokio::time::{sleep,Instant};
use futures_util::StreamExt;
type R<T>=Result<T,String>;
pub const DIM:usize=384;
pub const CANDIDATE_WINDOW:usize=100;
const MIN_COS:f64=0.82;
fn e5_input(text:&str,query:bool)->String{format!("{}: {text}",if query{"query"}else{"passage"})}
pub struct Embedder{child:ManagedChild,http:reqwest::Client,base:String,key:String,port:u16,pub sha:String,pub name:String,_lease:fs::File}
async fn cancellation(flag:&AtomicBool){while !flag.load(Ordering::SeqCst){sleep(Duration::from_millis(100)).await}}
fn err(e:impl std::fmt::Display)->String{e.to_string()}
async fn bounded(response:reqwest::Response)->R<Value>{
 let mut data=vec![];let mut stream=response.bytes_stream();
 while let Some(chunk)=stream.next().await{let b=chunk.map_err(err)?;if data.len()+b.len()>2*1024*1024{return Err("Respuesta de embeddings excesiva".into())}data.extend_from_slice(&b)}
 serde_json::from_slice(&data).map_err(err)
}
/// Metadata admission is independent of the 200-query quality gate.
fn admit_encoder(bytes:u64,dimension:Option<u64>,context:Option<u64>,architecture:Option<&str>)->R<()> {
 if bytes>512*1024*1024{return Err(format!("Encoder GGUF demasiado grande: {bytes} bytes; máximo 512 MiB"))}
 if dimension!=Some(DIM as u64){return Err(format!("Dimensión del encoder no admitida: {dimension:?}; se exige 384"))}
 match context {
  Some(n) if n>=512=>{},
  Some(n)=>return Err(format!("Contexto nativo del encoder {n} menor que 512; no se extrapola")),
  None=>return Err("Contexto nativo del encoder no verificado; se exige 512".into()),
 }
 if !matches!(architecture,Some("bert"|"xlm-roberta"|"nomic-bert")){return Err(format!("Arquitectura del encoder no admitida: {architecture:?}"))}
 Ok(())
}
#[path="source_ranking.rs"]
pub mod sources;

#[derive(Clone,Copy,PartialEq)]
enum Mode { E5, Passage, Rank }

impl Embedder{
 pub async fn start(path:String,flag:&AtomicBool)->R<Self>{
  Self::start_mode(path,flag,Mode::E5).await
 }
 async fn start_mode(path:String,flag:&AtomicBool,mode:Mode)->R<Self>{
  let reading=crate::resources::capture()?;
  if reading.physical_available_bytes<2*1024*1024*1024||reading.commit_available_bytes<2*1024*1024*1024{return Err("Se requieren 2 GiB libres de RAM y commit para habilitar embeddings CPU".into())}
  let folder=Path::new(&path).parent().and_then(Path::to_str).ok_or("Ruta de GGUF de embeddings inválida")?;
  let (model,lease)=engine::selected_locked(folder,&path)?;
  if mode==Mode::E5 {
   admit_encoder(model.bytes,model.embedding_length,model.native_context,model.architecture.as_deref())?;
  } else if model.bytes!=sources::identity(mode)?.0 {
   return Err("Tamaño de modelo Qwen3 distinto al revisado".into())
  }
  let sha=engine::fingerprint(Path::new(&model.path),model.bytes,flag,|_|{})?;
  if mode!=Mode::E5 && sha!=sources::identity(mode)?.1 {
   return Err("SHA-256 de modelo Qwen3 distinto al revisado".into())
  }
  let dir=engine::Engine::prepare_runtime(&Profile{context:8192,gpu:false,layers:0,quant_kv:false},flag).await?;
  let listener=TcpListener::bind(("127.0.0.1",0)).map_err(err)?;let port=listener.local_addr().map_err(err)?.port();drop(listener);
  let key=uuid::Uuid::new_v4().simple().to_string();
  let (context,threads,batch,micro,task,pooling)=match mode {
   Mode::E5=>("512","2","512","512","--embedding","mean"),
   Mode::Passage=>("4096","4","256","128","--embedding","last"),
   Mode::Rank=>("4096","4","256","128","--reranking","rank"),
  };
  let mut args=["--host","127.0.0.1","--port",&port.to_string(),"-m",&model.path,"-c",context,"-np","1","-t",threads,"-b",batch,"-ub",micro,"--fit","off","--no-context-shift","--no-ui","--no-agent","--no-slots","--cache-ram","0","-ngl","0","--device","none","--no-kv-offload",task,"--pooling",pooling].into_iter().map(str::to_owned).collect::<Vec<_>>();
  if mode!=Mode::E5 {args.extend(["--alias".into(),sha.clone()]);}
  let child=ManagedChild::spawn(&dir.join("llama-server.exe"),&dir,&args,&key)?;
  let http=reqwest::Client::builder().no_proxy().redirect(reqwest::redirect::Policy::none()).connect_timeout(Duration::from_secs(2)).timeout(Duration::from_secs(30)).build().map_err(err)?;
  let s=Self{child,http,base:format!("http://127.0.0.1:{port}"),key,port,sha,name:model.name,_lease:lease};
  let deadline=Instant::now()+Duration::from_secs(90);
  loop{
   if flag.load(Ordering::SeqCst){return Err("Carga semántica cancelada".into())}
   if s.child.exited()?||Instant::now()>=deadline{return Err("El encoder no inició".into())}
   if s.child.owns_listener(port)?{
    if let Ok(r)=s.http.get(format!("{}/health",s.base)).timeout(Duration::from_secs(2)).send().await{if r.status().is_success(){
     let denied=s.http.get(format!("{}/props",s.base)).timeout(Duration::from_secs(2)).send().await.map_err(err)?;
     if !matches!(denied.status().as_u16(),401|403){return Err("Encoder sin autenticación confirmada".into())}
     if mode==Mode::E5 {s.embed(&["prueba de codificación".into()],true,flag).await?;}
     return Ok(s)
    }}
   }
   sleep(Duration::from_millis(250)).await;
  }
 }
 pub fn live(&self)->bool{self.child.owns_listener(self.port).unwrap_or(false)}
 pub async fn stop(&self)->R<()>{self.child.stop().await}
 pub async fn embed(&self,texts:&[String],query:bool,flag:&AtomicBool)->R<Vec<Vec<f32>>>{
  if texts.is_empty()||texts.len()>8||texts.iter().any(|s|s.is_empty()||s.len()>2048){return Err("Lote de embeddings inválido".into())}
  if !self.child.owns_listener(self.port)?{return Err("Listener del encoder no confirmado".into())}
  let input:Vec<_>=texts.iter().map(|s|e5_input(s,query)).collect();
  let req=self.http.post(format!("{}/v1/embeddings",self.base)).bearer_auth(&self.key).json(&json!({"input":input,"encoding_format":"float"}));
  let response=tokio::select!{_ = cancellation(flag)=>return Err("Embeddings cancelados".into()),r=req.send()=>r.map_err(err)?.error_for_status().map_err(err)?};
  let value=tokio::select!{_ = cancellation(flag)=>return Err("Embeddings cancelados".into()),r=bounded(response)=>r?};
  parse_vectors(&value,texts.len())
 }
}
fn parse_vectors(v:&Value,n:usize)->R<Vec<Vec<f32>>>{
 let data=v["data"].as_array().ok_or("Respuesta de embeddings inválida")?;
 if data.len()!=n{return Err("Cantidad de embeddings inesperada".into())}
 let mut out=vec![None;n];
 for item in data{
  let i=item["index"].as_u64().filter(|x|*x<n as u64).ok_or("Índice inválido")? as usize;
  if out[i].is_some(){return Err("Índice de embedding repetido".into())}
  let arr=item["embedding"].as_array().ok_or("Vector inválido")?;
  if arr.len()!=DIM{return Err("Dimensión de embedding inválida".into())}
  let vector=arr.iter().map(|x|x.as_f64().filter(|v|v.is_finite()).map(|v|v as f32).ok_or("Componente inválido")).collect::<Result<Vec<_>,_>>()?;
  out[i]=Some(normalize(vector)?);
 }
 out.into_iter().map(|x|x.ok_or("Embedding ausente".into())).collect()
}
fn normalize(v:Vec<f32>)->R<Vec<f32>>{
 if v.len()!=DIM||v.iter().any(|x|!x.is_finite()){return Err("Vector inválido".into())}
 let n=v.iter().map(|x|(*x as f64).powi(2)).sum::<f64>().sqrt();
 if !n.is_finite()||n<1e-9{return Err("Vector nulo".into())}
 Ok(v.into_iter().map(|x|(x as f64/n) as f32).collect())
}
pub fn bytes(v:&[f32])->R<Vec<u8>>{Ok(normalize(v.to_vec())?.iter().flat_map(|x|x.to_le_bytes()).collect())}
pub fn from_bytes(b:&[u8])->R<Vec<f32>>{if b.len()!=DIM*4{return Err("Vector persistido inválido".into())}normalize(b.chunks_exact(4).map(|c|f32::from_le_bytes(c.try_into().unwrap())).collect())}
/// Exact normalized cosine scores before admission. Only synthetic benchmark
/// calls export these scores; production never persists scores or note text.
pub fn raw_dense(query:&[f32],rows:&[(String,Vec<f32>)])->R<Vec<(String,f64)>>{
 let q=normalize(query.to_vec())?;
 let mut out=Vec::with_capacity(rows.len());
 for (id,v) in rows{let v=normalize(v.clone())?;let cos=q.iter().zip(v).map(|(a,b)|*a as f64*b as f64).sum::<f64>();out.push((id.clone(),cos));}
 out.sort_by(|a,b|b.1.total_cmp(&a.1).then_with(||a.0.cmp(&b.0)));Ok(out)
}
fn floor_candidates(raw:&[(String,f64)])->Vec<String>{
 raw.iter().filter(|(_,cos)|*cos>=MIN_COS).take(CANDIDATE_WINDOW).map(|(id,_)|id.clone()).collect()
}
#[cfg(test)]
pub fn dense(query:&[f32],rows:&[(String,Vec<f32>)])->R<Vec<String>>{Ok(floor_candidates(&raw_dense(query,rows)?))}
/// Guard explicitly mentioned identifiers and negative predicates before
/// fusion. Cosine is a similarity signal, not an entailment test. Do not
/// require lexical overlap for ordinary paraphrases or cross-language queries.
fn folded(s:&str)->String{s.to_lowercase().chars().map(|c|match c{'á'=>'a','é'=>'e','í'=>'i','ó'=>'o','ú'|'ü'=>'u',_=>c}).collect()}
fn words(s:&str)->Vec<&str>{s.split(|c:char|!c.is_alphanumeric()).filter(|w|!w.is_empty()).collect()}
struct EvidenceGate{anchors:Vec<String>,negative:bool,money:bool,brand:bool}
impl EvidenceGate{
 fn from_query(query:&str)->Self{
  let tokens=words(query);
  let mut anchors=Vec::new();
  for (i,w) in tokens.iter().enumerate(){
   let numeric=w.chars().count()>=2&&w.chars().any(|c|c.is_ascii_digit());
   let acronym=query.chars().any(char::is_lowercase)&&w.chars().count()>=2&&w.chars().all(|c|c.is_alphabetic()&&c.is_uppercase());
   let named=i>0&&w.chars().next().is_some_and(char::is_uppercase)&&matches!(folded(tokens[i-1]).as_str(),"proyecto"|"project"|"perro"|"dog"|"gato"|"cat"|"mascota"|"pet"|"ciudad"|"city");
   if numeric||acronym||named{anchors.push(folded(w))}
  }
  let q=folded(query);
  let negative=["no me gusta","no estudio","no consumo","no practico","do not like","don't like","do not study","don't study","does not like","doesn't like"].iter().any(|v|q.contains(v));
  let money=["cuanto cuesta","precio","what is the price","how much does","how much is","cost of","saldo","account balance"].iter().any(|v|q.contains(v));
  let brand=["que marca","cual es la marca","what brand","which brand"].iter().any(|v|q.contains(v));
  Self{anchors,negative,money,brand}
 }
 fn permits(&self,text:&str)->bool{
  let f=folded(text);let t=words(&f);
  if self.anchors.iter().any(|a|!t.contains(&a.as_str())){return false}
  // Price/balance queries need an actual monetary cue, not merely an item
  // that happens to be on topic. Brand queries need a name or explicit brand.
  if self.money{
   let amount=text.chars().any(|c|c.is_ascii_digit())&&["precio","cuesta","costo","cost","price","pago","pague","paid","fee","saldo","balance","pesos","dolares","dollars","euros","usd","mxn","$","€"].iter().any(|v|f.contains(v));
   if !amount&&!["gratis","free of charge","sin costo"].iter().any(|v|f.contains(v)){return false}
  }
  if self.brand&&!words(text).iter().skip(1).any(|w|w.chars().next().is_some_and(char::is_uppercase))&&!f.contains("marca")&&!f.contains("brand"){return false}
  !self.negative||t.iter().any(|w|matches!(*w,"no"|"nunca"|"jamas"|"not"|"never"|"without"|"sin"))||f.contains("don't")||f.contains("doesn't")
 }
}
/// Single ranking contract used by production and the native benchmark.
/// Apply evidence vetoes to both arms (including an unindexed FTS result).
/// Keep the original cosine floor and RRF unchanged.
pub struct VerifiedRanking{pub hits:Vec<String>,pub dense_candidates:Vec<String>}
fn rank_from_raw(query:&str,raw:&[(String,f64)],lex:&[String],texts:&HashMap<String,String>,floor:bool,k:f64)->R<VerifiedRanking>{
 let gate=EvidenceGate::from_query(query);
 let permitted=|id:&String|texts.get(id).is_some_and(|text|gate.permits(text));
 let lex=lex.iter().filter(|id|permitted(id)).cloned().collect::<Vec<_>>();
 let dense_candidates=if floor{floor_candidates(raw)}else{raw.iter().take(CANDIDATE_WINDOW).map(|(id,_)|id.clone()).collect()};
 let accepted=dense_candidates.iter().filter(|id|permitted(id)).cloned().collect::<Vec<_>>();
 // Indexed notes absent from the accepted dense arm must not bypass admission
 // through FTS5. Unindexed notes keep the existing lexical fallback.
 let lex=lex.into_iter().filter(|id|!raw.iter().any(|(key,_)|key==id)||accepted.contains(id)).collect::<Vec<_>>();
 Ok(VerifiedRanking{hits:fuse_with_k(&lex,&accepted,k)?,dense_candidates})
}
pub fn rank_verified(query:&str,vector:&[f32],lex:&[String],indexed:&[(String,Vec<f32>)],texts:&HashMap<String,String>)->R<VerifiedRanking>{
 rank_from_raw(query,&raw_dense(vector,indexed)?,lex,texts,true,60.0)
}
/// Counterfactual ablations using the same scores and evidence veto. No raw
/// rankings can enter the conversational prompt or influence qualification.
pub struct RankDiagnostic{pub production:VerifiedRanking,pub raw_scores:Vec<(String,f64)>,pub no_floor:Vec<String>,pub adaptive:Vec<String>}
pub fn rank_diagnostic(query:&str,vector:&[f32],lex:&[String],indexed:&[(String,Vec<f32>)],texts:&HashMap<String,String>)->R<RankDiagnostic>{
 let raw=raw_dense(vector,indexed)?;
 let k=if raw.len()>=1000{60.0}else{(raw.len() as f64/10.0).max(1.0)};
 let production=rank_from_raw(query,&raw,lex,texts,true,60.0)?;
 let no_floor=rank_from_raw(query,&raw,lex,texts,false,60.0)?.hits;
 let adaptive=rank_from_raw(query,&raw,lex,texts,true,k)?.hits;
 Ok(RankDiagnostic{production,raw_scores:raw,no_floor,adaptive})
}
/// RRF ranks only accepted candidates; rank alone cannot establish relevance.
#[cfg(test)]
pub fn fuse(lex:&[String],dense:&[String])->Vec<String>{fuse_with_k(lex,dense,60.0).expect("valid fixture")}
fn fuse_with_k(lex:&[String],dense:&[String],k:f64)->R<Vec<String>>{
 // This set contains only the candidates that passed the existing evidence gate.
 // Preserve weights and k; deduplicate before assigning ranks to prevent inflation.
 use crate::memory_hybrid::{rrf,RankChannel};
 let admissible=lex.iter().chain(dense).cloned().collect::<std::collections::BTreeSet<_>>();
 Ok(rrf(&[RankChannel{name:"fts5",weight:0.4,ids:lex},RankChannel{name:"dense",weight:0.6,ids:dense}],&admissible,k,admissible.len())?.into_iter().map(|(id,_)|id).collect())
}
#[cfg(test)]
mod tests{
 use super::*;
 #[test]fn prefix_wire_contract_and_raw_counterfactual_never_admit_below_floor(){
  assert_eq!(e5_input("texto",true),"query: texto");
  assert_eq!(e5_input("texto",false),"passage: texto");
  let mut q=vec![0.;DIM];q[0]=1.;
  let mut v=vec![0.;DIM];v[0]=0.8;v[1]=0.6;
  let rows=vec![("note".into(),v)];
  let texts=HashMap::from([("note".into(),"Una nota literal.".into())]);
  let r=rank_diagnostic("nota",&q,&["note".into()],&rows,&texts).unwrap();
  assert!(r.production.hits.is_empty());assert!(r.adaptive.is_empty());
  assert_eq!(r.no_floor,vec!["note"]);assert_eq!(r.raw_scores.len(),1);
  assert!(r.raw_scores[0].1<MIN_COS);
 }
 #[test]fn encoder_admission_keeps_native_context_and_dimension_strict(){
  assert!(admit_encoder(132_439_008,Some(384),Some(511),Some("bert")).unwrap_err().contains("511 menor que 512"));
  assert!(admit_encoder(131_624_960,Some(384),Some(512),Some("bert")).is_ok());
  assert!(admit_encoder(1,Some(384),None,Some("bert")).is_err());
  assert!(admit_encoder(1,Some(768),Some(512),Some("bert")).is_err());
  assert!(admit_encoder(1,Some(384),Some(512),Some("llama")).is_err());
  assert!(admit_encoder(512*1024*1024+1,Some(384),Some(512),Some("bert")).is_err());
 }
 #[test]fn evidence_gate_vetoes_explicit_wrong_identifiers_without_requiring_lexical_overlap(){
  let gate=EvidenceGate::from_query("¿Uso Canon EOS 90D?");
  assert!(gate.permits("Mi cámara Canon EOS 90D es negra."));
  assert!(!gate.permits("Mi cámara Canon EOS 80D es negra."));
  assert!(!EvidenceGate::from_query("¿Qué caché usa el proyecto Borealis?").permits("El proyecto Boreal usa Redis."));
  assert!(!EvidenceGate::from_query("¿Qué deporte no me gusta practicar?").permits("Me gusta jugar al tenis."));
  assert!(EvidenceGate::from_query("¿Qué deporte no me gusta practicar?").permits("No me gusta jugar al tenis."));
  assert!(EvidenceGate::from_query("¿Qué bebida sin cafeína tomo?").permits("Tomo café descafeinado."));
  assert!(!EvidenceGate::from_query("¿Cuánto cuesta mi cámara Canon?").permits("Mi cámara Canon EOS 80D."));
  assert!(EvidenceGate::from_query("How much is my monthly workshop fee?").permits("El precio mensual de mi taller es de 350 pesos."));
  assert!(!EvidenceGate::from_query("¿De qué marca es mi escritorio?").permits("Mi escritorio es de madera de roble."));
  assert!(EvidenceGate::from_query("¿De qué marca son mis zapatos?").permits("Mis zapatos son de marca Merrell."));
  assert!(EvidenceGate::from_query("How do I store my family papers?").permits("Guardo los documentos familiares en cajas."));
  let mut vector=vec![0.;DIM];vector[0]=1.;
  let indexed=vec![("a".into(),vector.clone())];
  let texts=HashMap::from([("a".into(),"Mi cámara Canon EOS 80D.".into()),("b".into(),"Mi cámara Canon EOS 70D.".into())]);
  assert!(rank_verified("¿Uso Canon EOS 90D?",&vector,&["b".into()],&indexed,&texts).unwrap().hits.is_empty());
 }
 #[test]fn bounded_candidate_window_keeps_grounded_note_after_distractors(){
  let mut q=vec![0.;DIM];q[0]=1.;
  let mut below_floor=vec![0.;DIM];below_floor[1]=1.;
  let mut rows=vec![];let mut texts=HashMap::new();
  // 40 higher-ranked but incompatible entities do not hide the correct
  // literal identifier. The raw cosine floor remains mandatory.
  for i in 0..40{
   let id=format!("a{i:02}");texts.insert(id.clone(),format!("Mi cámara Canon EOS 80D tiene accesorio {i}."));
   rows.push((id,q.clone()));
  }
  texts.insert("z".into(),"Mi cámara Canon EOS 90D usa una lente fija.".into());
  rows.push(("z".into(),q.clone()));
  texts.insert("below".into(),"Mi cámara Canon EOS 90D es negra.".into());
  rows.push(("below".into(),below_floor));
  let ranking=rank_verified("¿Uso Canon EOS 90D?",&q,&["below".into()],&rows,&texts).unwrap();
  assert_eq!(ranking.hits,vec!["z"]);assert_eq!(ranking.dense_candidates.len(),41);
  let many=(0..150).map(|i|(format!("n{i:03}"),q.clone())).collect::<Vec<_>>();
  assert_eq!(dense(&q,&many).unwrap().len(),CANDIDATE_WINDOW);
 }
 #[test]fn dense_rejection_fusion_and_serialization(){
  let mut a=vec![0.;DIM];a[0]=1.;let mut b=vec![0.;DIM];b[1]=1.;
  assert_eq!(from_bytes(&bytes(&a).unwrap()).unwrap(),a);
  assert_eq!(dense(&a,&[("a".into(),a.clone()),("b".into(),b.clone())]).unwrap(),vec!["a"]);
  assert!(dense(&a,&[("b".into(),b)]).unwrap().is_empty());
  assert_eq!(fuse(&["a".into(),"b".into()],&["b".into()])[0],"b");
  assert!(bytes(&vec![f32::NAN;DIM]).is_err());assert!(parse_vectors(&json!({"data":[]}),1).is_err());
 }
}
