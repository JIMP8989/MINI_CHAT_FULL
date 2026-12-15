use std::{fs, io::Read, path::{Path,PathBuf}, net::TcpListener, sync::atomic::{AtomicBool,Ordering}, time::Duration};
use serde::{Serialize,Deserialize};
use serde_json::{json,Value};
use sha2::{Digest,Sha256};
use tokio::time::{sleep,Instant};
use crate::process::ManagedChild;
use futures_util::StreamExt;
use eventsource_stream::Eventsource;
use tauri::ipc::Channel;
const MIN_CTX:u32=8192;
async fn wait_cancelled(cancel:&AtomicBool){while !cancel.load(Ordering::SeqCst){sleep(Duration::from_millis(100)).await;}}
type R<T>=Result<T,String>;
fn err(e:impl std::fmt::Display)->String { e.to_string() }
async fn bounded_json(response:reqwest::Response)->R<Value>{
    let mut chunks=response.bytes_stream();
    let mut body=Vec::new();
    while let Some(chunk)=chunks.next().await{
        let chunk=chunk.map_err(err)?;
        if chunk.len()>4*1024*1024-body.len(){return Err("Respuesta JSON supera límite".into())}
        body.extend_from_slice(&chunk);
    }
    serde_json::from_slice(&body).map_err(err)
}
#[derive(Clone,Serialize,Deserialize)]
pub struct Model {pub path:String,pub name:String,pub bytes:u64,pub architecture:Option<String>,pub declared_license:Option<String>,pub native_context:Option<u64>,pub file_type:Option<u64>,pub metadata_status:String,pub block_count:Option<u64>,pub embedding_length:Option<u64>,pub attention_heads:Option<u64>,pub kv_heads:Option<u64>,pub key_length:Option<u64>,pub value_length:Option<u64>,#[serde(default)]pub tensor_layout_status:Option<String>,#[serde(default)]pub stored_tensor_bytes:Option<u64>,#[serde(default)]pub stored_block_bytes:Vec<(u32,u64)>,#[serde(default)]pub stored_nonblock_bytes:Option<u64>}
fn model_file(p:&Path)->R<fs::Metadata>{
    if !p.extension().and_then(|x|x.to_str()).is_some_and(|x|x.eq_ignore_ascii_case("gguf")) {return Err("Se exige GGUF".into())}
    let m=fs::symlink_metadata(p).map_err(err)?;
    if !m.is_file() || m.file_type().is_symlink() || m.len()<24 {return Err("GGUF inválido".into())}
    #[cfg(windows)]{use std::os::windows::fs::MetadataExt;if m.file_attributes()&0x400!=0{return Err("GGUF debe ser un archivo regular".into())}}
    Ok(m)
}
fn model(p:&Path,selected:bool)->R<Model>{
    let m=model_file(p)?;
    let mut head=[0u8;8];fs::File::open(p).and_then(|mut f|f.read_exact(&mut head)).map_err(err)?;
    if &head[..4]!=b"GGUF" || ![2,3].contains(&u32::from_le_bytes(head[4..8].try_into().unwrap())) {return Err("Cabecera GGUF no admitida".into())}
    let (meta,metadata_status,layout)=if selected {
        let (meta,layout)=crate::gguf::inspect_selected(p)?;
        (meta,"inspected".to_string(),Some(layout))
    } else {
        match crate::gguf::inspect(p){Ok(x)=>(x,"inspected".to_string(),None),Err(error)=>(crate::gguf::Metadata::default(),error,None)}
    };
    let mut result=Model{path:p.to_str().ok_or("Ruta no Unicode")?.to_string(),name:p.file_name().unwrap().to_string_lossy().into_owned(),bytes:m.len(),architecture:meta.architecture,declared_license:meta.declared_license,native_context:meta.native_context,file_type:meta.file_type,metadata_status,block_count:meta.block_count,embedding_length:meta.embedding_length,attention_heads:meta.attention_heads,kv_heads:meta.kv_heads,key_length:meta.key_length,value_length:meta.value_length,tensor_layout_status:None,stored_tensor_bytes:None,stored_block_bytes:Vec::new(),stored_nonblock_bytes:None};
    if let Some(layout)=layout{
        result.tensor_layout_status=Some(if layout.complete{"supported_layout_checked"}else{"directory_checked_partial_types"}.into());
        if layout.complete{
            result.stored_tensor_bytes=Some(layout.stored_tensor_bytes);
            result.stored_block_bytes=layout.block_bytes;
            result.stored_nonblock_bytes=Some(layout.nonblock_bytes);
        }
    }
    Ok(result)
}
pub fn scan(folder:&str)->R<Vec<Model>>{
    let root=fs::canonicalize(folder).map_err(err)?;
    if !root.is_dir(){return Err("Selecciona una carpeta".into())}
    let mut out=Vec::new();
    for item in fs::read_dir(root).map_err(err)?.take(4096) {
        let p=item.map_err(err)?.path();
        if let Ok(m)=model(&p,false){out.push(m)}
    }
    out.sort_by(|a,b|a.name.cmp(&b.name)); Ok(out)
}
pub fn selected(folder:&str,path:&str)->R<Model>{
    let root=fs::canonicalize(folder).map_err(err)?;
    let original=Path::new(path);
    model_file(original)?;
    let p=fs::canonicalize(original).map_err(err)?;
    if p.parent()!=Some(root.as_path()){return Err("Modelo fuera de carpeta".into())}
    model(&p,true)
}
/// Fingerprint the explicitly selected local file; never hash all catalog entries.
/// This records observed bytes, not publisher authenticity or an immutable file lock.
pub fn fingerprint(path:&Path,expected_bytes:u64,cancel:&AtomicBool,mut progress:impl FnMut(u64))->R<String>{
    if cancel.load(Ordering::SeqCst){return Err("Operación cancelada".into())}
    let metadata=fs::symlink_metadata(path).map_err(err)?;
    if !metadata.is_file()||metadata.file_type().is_symlink()||metadata.len()!=expected_bytes{return Err("El modelo cambió antes de calcular SHA-256".into())}
    let mut file=fs::File::open(path).map_err(err)?;
    let before=file.metadata().map_err(err)?;
    if before.len()!=expected_bytes{return Err("Tamaño GGUF cambió".into())}
    let mut sum=Sha256::new();let mut buffer=vec![0u8;1024*1024];let mut read=0u64;let mut reported=0u64;
    let stride=(expected_bytes/100).max(64*1024*1024);
    loop{
        if cancel.load(Ordering::SeqCst){return Err("Operación cancelada".into())}
        let n=file.read(&mut buffer).map_err(err)?;if n==0{break}
        read=read.checked_add(n as u64).ok_or("Tamaño GGUF desbordado")?;
        if read>expected_bytes{return Err("GGUF cambió durante lectura".into())}sum.update(&buffer[..n]);
        if read==expected_bytes||read-reported>=stride{progress(read);reported=read;}
    }
    let after=file.metadata().map_err(err)?;
    if read!=expected_bytes||after.len()!=expected_bytes||before.modified().ok()!=after.modified().ok(){return Err("GGUF cambió durante lectura".into())}
    if cancel.load(Ordering::SeqCst){return Err("Operación cancelada".into())}
    Ok(format!("{:x}",sum.finalize()))
}
#[derive(Clone,Serialize,Deserialize)]
pub struct Profile{pub context:u32,pub gpu:bool,pub layers:u32,pub quant_kv:bool}
impl Profile{
    pub fn validate(&self)->R<()>{
        if !(MIN_CTX..=32768).contains(&self.context)||self.layers>128 || (self.gpu && self.layers==0) || (!self.gpu && (self.layers!=0||self.quant_kv)){return Err("Perfil inválido: CPU sin offload ni KV cuantizado; GPU 1–128 capas; contexto 8192–32768".into())} Ok(())
    }
}
#[derive(Clone,Serialize,Deserialize)]
pub struct Message{pub role:String,pub content:String}
pub fn validate_messages(m:&[Message])->R<()>{
    if m.is_empty()||m.len()>256||m.iter().map(|x|x.content.len()).sum::<usize>()>512*1024{return Err("Historial demasiado grande o vacío".into())}
    let mut expected="user";
    for (i,x) in m.iter().enumerate(){
        if x.content.trim().is_empty() || !match x.role.as_str(){"system"=>i==0,"user"|"assistant"=>true,_=>false}{return Err("Mensaje inválido".into())}
        if i==0&&x.role=="system"{continue}
        if x.role!=expected{return Err("Secuencia de mensajes inválida".into())}
        expected=if expected=="user"{"assistant"}else{"user"};
    }
    if m.last().unwrap().role!="user"{return Err("El último turno debe ser de usuario".into())} Ok(())
}
// The pinned server reports usage on the final OpenAI-compatible SSE chunk.
fn observe_usage(event:&Value,prompt_tokens:usize,max:u32,previous:&mut Option<u64>)->R<()>{
    let Some(usage)=event.get("usage").filter(|v|!v.is_null())else{return Ok(())};
    let prompt=usage["prompt_tokens"].as_u64().ok_or("Uso de entrada inválido")?;
    let completion=usage["completion_tokens"].as_u64().ok_or("Uso de salida inválido")?;
    if prompt!=prompt_tokens as u64||completion>u64::from(max){return Err("Uso del motor no coincide con presupuesto contextual".into())}
    if previous.is_some_and(|n|n!=completion){return Err("Uso de salida inconsistente".into())}
    *previous=Some(completion);Ok(())
}
// Optional runtime-reported decode telemetry is not inferred from SSE chunks.
// Reject nonsensical readings as unknown without discarding valid textual output.
fn decode_rate(event:&Value,max:u32)->Option<f64>{
    let timing=event.get("timings")?;
    let n=timing["predicted_n"].as_u64()?;
    let ms=timing["predicted_ms"].as_f64()?;
    let rate=timing["predicted_per_second"].as_f64()?;
    if n==0||n>u64::from(max)+1||!ms.is_finite()||ms<=0.0||!rate.is_finite()||rate<=0.0{return None}
    let calculated=n as f64*1000.0/ms;
    if (rate-calculated).abs()>calculated*0.05+0.01{return None}
    Some(rate)
}
#[derive(Clone,Serialize)]
pub struct Ready{pub model:String,pub context:u32,pub profile:String,pub sha256:String,pub declared_license:Option<String>,pub catalog_persisted:bool}
#[derive(Clone,Serialize)]
#[serde(tag="kind",content="data",rename_all="snake_case")]
pub enum ChatEvent{Budget{prompt_tokens:usize,output_limit:u32},Token(String),Reasoning(String),Metrics{ttft_ms:Option<u64>,elapsed_ms:u64,completion_tokens:Option<u64>,tokens_per_second:Option<f64>,decode_tokens_per_second:Option<f64>},Done{finish_reason:String}}
/// Only pre-generation input rejections are safe to recover without unloading.
#[derive(Debug)]
pub enum GenerationFailure{Rejected(String),Engine(String)}
impl GenerationFailure{
    pub fn recoverable(&self)->bool{matches!(self,Self::Rejected(_))}
    pub fn message(self)->String{match self{Self::Rejected(s)|Self::Engine(s)=>s}}
}
impl From<String> for GenerationFailure{fn from(s:String)->Self{Self::Engine(s)}}
impl From<&str> for GenerationFailure{fn from(s:&str)->Self{Self::Engine(s.into())}}
pub struct Engine{child:ManagedChild,http:reqwest::Client,base:String,key:String,port:u16,pub ready:Ready}
impl Engine{
    /// Validate the chosen runtime before relinquishing any currently loaded model.
    pub async fn prepare_runtime(p:&Profile,cancel:&AtomicBool)->R<PathBuf>{
        if cancel.load(Ordering::SeqCst){return Err("Carga cancelada".into())}
        let exe=std::env::current_exe().map_err(err)?;
        let dir=exe.parent().ok_or("Ruta ejecutable inválida")?.join("runtime").join(if p.gpu{"gpu"}else{"cpu"});
        let bin=dir.join("llama-server.exe");
        if !bin.is_file(){return Err("Falta runtime oficial en runtime/cpu o runtime/gpu junto a la aplicación".into())}
        let verify_dir=dir.clone();
        tokio::task::spawn_blocking(move||crate::runtime_integrity::verify_for_launch(&verify_dir)).await.map_err(err)??;
        if cancel.load(Ordering::SeqCst){return Err("Carga cancelada".into())}
        Ok(dir)
    }
    pub async fn start(model:Model,p:Profile,sha256:String,dir:PathBuf,cancel:&AtomicBool)->R<Self>{
        crate::gguf::admit(model.native_context, p.context)?;
        if cancel.load(Ordering::SeqCst){return Err("Carga cancelada".into())}
        let bin=dir.join("llama-server.exe");
        let listener=TcpListener::bind(("127.0.0.1",0)).map_err(err)?;
        let port=listener.local_addr().map_err(err)?.port();drop(listener);
        let key=uuid::Uuid::new_v4().simple().to_string();
        let mut args:Vec<String>=["--host","127.0.0.1","--port",&port.to_string(),"-m",&model.path,"-c",&p.context.to_string(),"-np","1","-t","4","-b","256","-ub","128","--fit","off","--no-context-shift","--no-ui","--no-agent","--no-slots","--cache-ram","0","-ngl",&p.layers.to_string()].into_iter().map(str::to_owned).collect();
        if !p.gpu {args.extend(["--device","none","--no-kv-offload"].into_iter().map(str::to_owned));}
        else {args.extend(["--device","CUDA0"].into_iter().map(str::to_owned));}
        if p.quant_kv{args.extend(["--flash-attn","on","-ctk","q8_0","-ctv","q8_0"].into_iter().map(str::to_owned));}else{args.extend(["--flash-attn","auto","-ctk","f16","-ctv","f16"].into_iter().map(str::to_owned));}
        let http=reqwest::Client::builder().no_proxy().redirect(reqwest::redirect::Policy::none()).connect_timeout(Duration::from_secs(2)).timeout(Duration::from_secs(900)).build().map_err(err)?;
        let child=ManagedChild::spawn(&bin,&dir,&args,&key)?;
        let mut s=Self{child,http,base:format!("http://127.0.0.1:{port}"),key,port,ready:Ready{model:model.name,context:p.context,sha256,declared_license:model.declared_license,catalog_persisted:false,profile:if p.gpu{format!("GPU {} capas solicitadas",p.layers)}else{"CPU".into()}}};
        let until=Instant::now()+Duration::from_secs(180);
        loop{
            if cancel.load(Ordering::SeqCst){return Err("Carga cancelada".into())}
            if s.child.exited()?{return Err("Motor terminó antes de estar listo; revisa build, GGUF o memoria".into())}
            if Instant::now()>=until{return Err("Tiempo de carga agotado".into())}
            if !s.child.owns_listener(port)?{sleep(Duration::from_millis(300)).await;continue;}
            if let Ok(r)=s.http.get(format!("{}/health",s.base)).timeout(Duration::from_secs(2)).send().await{
                if r.status().is_success(){
                    let props=bounded_json(s.http.get(format!("{}/props",s.base)).bearer_auth(&s.key).timeout(Duration::from_secs(3)).send().await.map_err(err)?.error_for_status().map_err(err)?).await?;
                    if props["default_generation_settings"]["n_ctx"].as_u64()!=Some(p.context as u64)||props["total_slots"].as_u64()!=Some(1){return Err("Motor no confirmó contexto y slot único".into())}
                    let denied=s.http.get(format!("{}/props",s.base)).timeout(Duration::from_secs(3)).send().await.map_err(err)?;
                    if !matches!(denied.status().as_u16(),401|403){return Err("El servidor no confirmó autenticación local".into())}
                    if s.child.owns_listener(port)?{return Ok(s)}
                }
            }
            sleep(Duration::from_millis(300)).await;
        }
    }
    pub async fn live_ready(&self)->Option<Ready>{
        if !self.child.owns_listener(self.port).ok()?{return None}
        let response=self.http.get(format!("{}/health",self.base)).bearer_auth(&self.key)
            .timeout(Duration::from_secs(2)).send().await.ok()?;
        if !response.status().is_success()||!self.child.owns_listener(self.port).ok()?{return None}
        Some(self.ready.clone())
    }
    pub async fn stop(&mut self)->R<()>{self.child.stop().await}
    async fn post(&self,path:&str,body:Value)->R<Value>{
        bounded_json(self.http.post(format!("{}{}",self.base,path)).bearer_auth(&self.key).timeout(Duration::from_secs(30)).json(&body).send().await.map_err(err)?.error_for_status().map_err(err)?).await
    }
    pub async fn generate(&mut self,m:Vec<Message>,max:u32,temp:f32,sampling:crate::sampling::Sampling,cancel:&AtomicBool,ch:Channel<ChatEvent>)->Result<(),GenerationFailure>{
        validate_messages(&m).map_err(GenerationFailure::Rejected)?;
        if !(1..=4096).contains(&max)||!temp.is_finite()||!(0.0..=2.0).contains(&temp){return Err(GenerationFailure::Rejected("Parámetros inválidos".into()))}
        sampling.validate().map_err(GenerationFailure::Rejected)?;
        if !self.child.owns_listener(self.port)?{return Err("Listener del motor no confirmado".into())}
        let template=tokio::select!{_ = wait_cancelled(cancel)=>return Err("Cancelado antes de inferencia".into()), r=self.post("/apply-template",json!({"messages":m}))=>r?};
        let prompt=template["prompt"].as_str().ok_or("Plantilla no disponible")?;
        let tokenized=tokio::select!{_ = wait_cancelled(cancel)=>return Err("Cancelado antes de inferencia".into()), r=self.post("/tokenize",json!({"content":prompt,"add_special":true,"parse_special":true}))=>r?};
        let tokens=tokenized["tokens"].as_array().ok_or("Tokenización no disponible")?;
        if tokens.is_empty() || tokens.iter().any(|v|v.as_u64().is_none_or(|id|id>i32::MAX as u64)){return Err("Respuesta de tokenización inválida".into())}
        let n=tokens.len();
        crate::context::budget(n,max,self.ready.context).map_err(GenerationFailure::Rejected)?;
        ch.send(ChatEvent::Budget{prompt_tokens:n,output_limit:max}).map_err(err)?;
        let started=Instant::now();
        let mut first_text:Option<u64>=None;
        let mut completion_tokens:Option<u64>=None;
        let mut decode_tokens_per_second:Option<f64>=None;
        let mut body=json!({"messages":m,"max_tokens":max,"temperature":temp,"stream":true,"cache_prompt":true,"stream_options":{"include_usage":true}});
        sampling.merge(&mut body)?;
        let request=self.http.post(format!("{}/v1/chat/completions",self.base)).bearer_auth(&self.key).json(&body);
        let wait_cancel=async{while !cancel.load(Ordering::SeqCst){sleep(Duration::from_millis(100)).await;}};
        let response=tokio::select!{_ = wait_cancel=>return Err("Cancelado; recarga el modelo".into()), r=request.send()=>r.map_err(err)?.error_for_status().map_err(err)?};
        let mut received=0usize;
        let mut events=response.bytes_stream().map(move |r| -> Result<_,String>{
            let b=r.map_err(err)?;
            received=received.checked_add(b.len()).ok_or("Overflow SSE")?;
            if received>8*1024*1024{return Err("Flujo SSE supera límite total".into())}Ok(b)
        }).eventsource();
        let mut finish=String::new();
        let mut size=0usize;
        loop{
            let wait_cancel=async{while !cancel.load(Ordering::SeqCst){sleep(Duration::from_millis(100)).await;}};
            let next=tokio::select!{_ = wait_cancel=>return Err("Cancelado; recarga el modelo".into()), n=events.next()=>n};
            let e=next.ok_or("Flujo interrumpido sin DONE")?.map_err(err)?;
            if e.data.len()>1024*1024{return Err("Evento SSE supera límite".into())}
            if e.data=="[DONE]"{
                if finish.is_empty(){return Err("Flujo sin motivo de finalización".into())}
                if completion_tokens.is_none(){return Err("Flujo sin uso de tokens confirmado".into())}
                let elapsed_ms=started.elapsed().as_millis() as u64;
                // End-to-end rate includes prompt processing. Never count SSE chunks as tokens.
                let tokens_per_second=completion_tokens.filter(|_|elapsed_ms>0).map(|n|n as f64*1000.0/elapsed_ms as f64);
                ch.send(ChatEvent::Metrics{ttft_ms:first_text,elapsed_ms,completion_tokens,tokens_per_second,decode_tokens_per_second}).map_err(err)?;
                ch.send(ChatEvent::Done{finish_reason:finish}).map_err(err)?;return Ok(())
            }
            let v:Value=serde_json::from_str(&e.data).map_err(err)?;
            if v.get("error").is_some(){return Err("Error de inferencia".into())}
            observe_usage(&v,n,max,&mut completion_tokens)?;
            if let Some(rate)=decode_rate(&v,max){decode_tokens_per_second=Some(rate);}
            if let Some(c)=v["choices"].as_array().and_then(|a|a.first()){
                if let Some(f)=c["finish_reason"].as_str(){
                    if !finish.is_empty()||!matches!(f,"stop"|"length"){return Err("Finalización SSE inválida o duplicada".into())}
                    finish=f.to_string()
                }
                for (field,reason) in [("content",false),("reasoning_content",true)]{
                    if let Some(t)=c["delta"][field].as_str(){
                        size+=t.len();if size>1024*1024{return Err("Salida excede límite".into())}
                        if !t.is_empty(){if first_text.is_none(){first_text=Some(started.elapsed().as_millis() as u64);}ch.send(if reason{ChatEvent::Reasoning(t.into())}else{ChatEvent::Token(t.into())}).map_err(err)?;}
                    }
                }
            }
        }
    }
}
#[cfg(test)]
mod tests{
    use super::*;
    #[test]fn local_fingerprint_observed_bytes_and_cancel(){
        let path=std::env::temp_dir().join(format!("mcf-fingerprint-{}.gguf",uuid::Uuid::new_v4()));
        fs::write(&path,b"abc").unwrap();let cancel=AtomicBool::new(false);
        let mut observed_progress=Vec::new();
        let observed=fingerprint(&path,3,&cancel,|bytes|observed_progress.push(bytes));
        assert_eq!(observed_progress,vec![3]);let wrong=fingerprint(&path,4,&cancel,|_|{});
        cancel.store(true,Ordering::SeqCst);let stopped=fingerprint(&path,3,&cancel,|_|{});
        fs::remove_file(path).unwrap();
        assert_eq!(observed.unwrap(),"ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad");
        assert!(wrong.is_err());assert!(stopped.is_err());
    }
    #[test]fn usage_matches_preflight_and_rejects_conflicts(){
        let mut observed=None;
        assert!(observe_usage(&json!({"usage":null}),8144,16,&mut observed).is_ok());
        assert!(observed.is_none());
        assert!(observe_usage(&json!({"usage":{"prompt_tokens":8144,"completion_tokens":3}}),8144,16,&mut observed).is_ok());
        assert_eq!(observed,Some(3));
        for invalid in [json!({"usage":{"prompt_tokens":8143,"completion_tokens":3}}),json!({"usage":{"prompt_tokens":8144,"completion_tokens":17}}),json!({"usage":{"prompt_tokens":8144,"completion_tokens":2}}),json!({"usage":{"completion_tokens":3}})]{
            assert!(observe_usage(&invalid,8144,16,&mut observed).is_err());
        }
    }
    #[test]fn decode_speed_is_server_reported_not_chunk_count(){
        let event=json!({"timings":{"predicted_n":4,"predicted_ms":200.0,"predicted_per_second":20.0}});
        assert_eq!(decode_rate(&event,16),Some(20.0));
        assert_eq!(decode_rate(&event,2),None);
        assert_eq!(decode_rate(&json!({"timings":{"predicted_n":4,"predicted_ms":200.0,"predicted_per_second":1000.0}}),16),None);
        assert_eq!(decode_rate(&json!({}),16),None);
    }
    #[test]fn generation_failure_disposition_is_explicit(){
        assert!(GenerationFailure::Rejected("entrada inválida".into()).recoverable());
        assert!(!GenerationFailure::from("fallo del motor").recoverable());
        assert!(!GenerationFailure::from(String::from("fallo de transporte")).recoverable());
        assert_eq!(GenerationFailure::Rejected("entrada inválida".into()).message(),"entrada inválida");
    }
    #[test]fn rejects_small_context(){assert!(Profile{context:4096,gpu:false,layers:0,quant_kv:false}.validate().is_err());}
    #[test]fn gpu_requires_positive_offload(){assert!(Profile{context:8192,gpu:true,layers:0,quant_kv:false}.validate().is_err());assert!(Profile{context:8192,gpu:true,layers:1,quant_kv:false}.validate().is_ok());}
    #[test]fn accepts_cpu_8k(){assert!(Profile{context:8192,gpu:false,layers:0,quant_kv:false}.validate().is_ok());}
    #[test]fn rejects_tool_role(){assert!(validate_messages(&[Message{role:"tool".into(),content:"x".into()}]).is_err());}
    #[test]fn rejects_empty(){assert!(validate_messages(&[]).is_err());}
    #[test]fn rejects_consecutive_users(){assert!(validate_messages(&[Message{role:"user".into(),content:"a".into()},Message{role:"user".into(),content:"b".into()}]).is_err());}
    #[test]fn valid_turn(){assert!(validate_messages(&[Message{role:"user".into(),content:"Hola".into()}]).is_ok());}
}
