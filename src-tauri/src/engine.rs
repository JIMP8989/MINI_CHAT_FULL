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
impl Model {
    pub fn admit_chat(&self,context:u32)->R<()>{
        if self.metadata_status!="inspected"{return Err(self.metadata_status.clone())}
        crate::gguf::admit(self.native_context,context)
    }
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
    // Keep the dedicated encoder LAB path independent of chat eligibility.
    let metadata_status=meta.chat_issue().map(String::from).unwrap_or(metadata_status);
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
fn selected_path(folder:&str,path:&str)->R<PathBuf>{
    let root=fs::canonicalize(folder).map_err(err)?;
    let original=Path::new(path);
    model_file(original)?;
    let p=fs::canonicalize(original).map_err(err)?;
    if p.parent()!=Some(root.as_path()){return Err("Modelo fuera de carpeta".into())}
    Ok(p)
}
pub fn selected(folder:&str,path:&str)->R<Model>{model(&selected_path(folder,path)?,true)}
/// Windows read-share handle: deny other write/delete opens while launch/use
/// is active. The model remains external; this is not a publisher signature.
fn lock_model(path:&Path)->R<fs::File>{
    let mut options=fs::OpenOptions::new();
    options.read(true);
    #[cfg(windows)]{
        use std::os::windows::fs::OpenOptionsExt;
        // FILE_SHARE_READ | FILE_FLAG_OPEN_REPARSE_POINT (separate flags).
        options.share_mode(1).custom_flags(0x00200000);
    }
    let file=options.open(path).map_err(|e|format!("No se pudo reservar GGUF para lectura: {e}"))?;
    let meta=file.metadata().map_err(err)?;
    if !meta.is_file()||meta.file_type().is_symlink(){return Err("GGUF no regular".into())}
    #[cfg(windows)]{use std::os::windows::fs::MetadataExt;if meta.file_attributes()&0x400!=0{return Err("GGUF no regular".into())}}
    Ok(file)
}
pub fn selected_locked(folder:&str,path:&str)->R<(Model,fs::File)>{
    let p=selected_path(folder,path)?;
    let lease=lock_model(&p)?;
    let selected=model(&p,true)?;
    if lease.metadata().map_err(err)?.len()!=selected.bytes{return Err("GGUF cambió antes de validación".into())}
    Ok((selected,lease))
}
/// Fingerprint the explicitly selected local file; never hash all catalog entries.
/// Load calls hold the selected read-share lease; standalone calls observe bytes only.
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
#[derive(Clone,Serialize)]
pub struct Ready{pub model:String,pub context:u32,pub profile:String,pub sha256:String,pub declared_license:Option<String>,pub catalog_persisted:bool}
#[derive(Clone,Serialize)]
#[serde(tag="kind",content="data",rename_all="snake_case")]
pub enum ChatEvent{Budget{prompt_tokens:usize,output_limit:u32,memory_notes:usize,memory_tokens:usize,memory_candidates:usize,memory_ids:Vec<String>},Token(String),Reasoning(String),Metrics{ttft_ms:Option<u64>,elapsed_ms:u64,completion_tokens:Option<u64>,tokens_per_second:Option<f64>,decode_tokens_per_second:Option<f64>},Done{finish_reason:String}}
/// Only pre-generation input rejections are safe to recover without unloading.
#[derive(Debug)]
pub enum GenerationFailure{Rejected(String),Engine(String)}
impl GenerationFailure{
    pub fn recoverable(&self)->bool{matches!(self,Self::Rejected(_))}
    pub fn message(self)->String{match self{Self::Rejected(s)|Self::Engine(s)=>s}}
}
impl From<String> for GenerationFailure{fn from(s:String)->Self{Self::Engine(s)}}
impl From<&str> for GenerationFailure{fn from(s:&str)->Self{Self::Engine(s.into())}}
pub struct Engine{child:ManagedChild,http:reqwest::Client,base:String,key:String,port:u16,pub ready:Ready,_model_lease:fs::File}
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
    pub async fn start(model:Model,p:Profile,sha256:String,dir:PathBuf,model_lease:fs::File,cancel:&AtomicBool)->R<Self>{
        model.admit_chat(p.context)?;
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
        let mut s=Self{child,http,_model_lease:model_lease,base:format!("http://127.0.0.1:{port}"),key,port,ready:Ready{model:model.name,context:p.context,sha256,declared_license:model.declared_license,catalog_persisted:false,profile:if p.gpu{format!("GPU {} capas solicitadas",p.layers)}else{"CPU".into()}}};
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
    async fn prompt_tokens(&self,m:&[Message],cancel:&AtomicBool)->Result<usize,GenerationFailure>{
        let template=tokio::select!{_ = wait_cancelled(cancel)=>return Err("Cancelado antes de inferencia".into()), r=self.post("/apply-template",json!({"messages":m}))=>r?};
        let prompt=template["prompt"].as_str().ok_or("Plantilla no disponible")?;
        let tokenized=tokio::select!{_ = wait_cancelled(cancel)=>return Err("Cancelado antes de inferencia".into()), r=self.post("/tokenize",json!({"content":prompt,"add_special":true,"parse_special":true}))=>r?};
        let tokens=tokenized["tokens"].as_array().ok_or("Tokenización no disponible")?;
        if tokens.is_empty() || tokens.iter().any(|v|v.as_u64().is_none_or(|id|id>i32::MAX as u64)){return Err("Respuesta de tokenización inválida".into())}
        Ok(tokens.len())
    }
    /// A bounded auxiliary request on the SAME authenticated, owned engine.
    /// Caller serializes it with chat/load and discards it on failure.
    pub async fn structured(&self,system:&str,user:&str,schema:Value,max:u32,cancel:&AtomicBool)->Result<String,GenerationFailure>{
        if !self.child.owns_listener(self.port)?{return Err("Listener del motor no confirmado".into())}
        let messages=vec![Message{role:"system".into(),content:system.into()},Message{role:"user".into(),content:user.into()}];
        validate_messages(&messages).map_err(GenerationFailure::Rejected)?;
        let n=self.prompt_tokens(&messages,cancel).await?;
        crate::context::budget(n,max,self.ready.context).map_err(GenerationFailure::Rejected)?;
        let body=json!({"messages":messages,"response_format":{"type":"json_schema","json_schema":{"name":"memory_proposal","schema":schema,"strict":true}},"temperature":0.0,"max_tokens":max,"stream":false,"cache_prompt":false,"chat_template_kwargs":{"enable_thinking":false},"reasoning_effort":"none"});
        let response=tokio::select!{_ = wait_cancelled(cancel)=>return Err("Análisis cancelado".into()),
            r=self.http.post(format!("{}/v1/chat/completions",self.base)).bearer_auth(&self.key).json(&body).timeout(Duration::from_secs(90)).send()=>r.map_err(err)?.error_for_status().map_err(err)?};
        let value=tokio::select!{_ = wait_cancelled(cancel)=>return Err("Análisis cancelado".into()), r=bounded_json(response)=>r?};
        let choice=&value["choices"][0];
        if choice["finish_reason"].as_str()!=Some("stop"){return Err(GenerationFailure::Rejected("El modelo no finalizó el JSON de memoria".into()))}
        let raw=choice["message"]["content"].as_str().ok_or_else(||GenerationFailure::Rejected("Respuesta de memoria sin contenido".into()))?;
        if raw.len()>8192{return Err(GenerationFailure::Rejected("Respuesta de memoria demasiado larga".into()))}
        Ok(raw.into())
    }
    pub async fn generate(&mut self,m:Vec<Message>,max:u32,temp:f32,sampling:crate::sampling::Sampling,candidates:Vec<crate::long_memory::Note>,cancel:&AtomicBool,ch:Channel<ChatEvent>)->Result<Vec<crate::long_memory::Note>,GenerationFailure>{
        validate_messages(&m).map_err(GenerationFailure::Rejected)?;
        if !(1..=4096).contains(&max)||!temp.is_finite()||!(0.0..=2.0).contains(&temp){return Err(GenerationFailure::Rejected("Parámetros inválidos".into()))}
        sampling.validate().map_err(GenerationFailure::Rejected)?;
        if !self.child.owns_listener(self.port)?{return Err("Listener del motor no confirmado".into())}
        // The base conversation and requested output must already fit. Memory never displaces them.
        let base=self.prompt_tokens(&m,cancel).await?;
        crate::context::budget(base,max,self.ready.context).map_err(GenerationFailure::Rejected)?;
        let mut chosen=0usize;
        let mut n=base;
        let mut input=m.clone();
        // Check a ranked prefix with the actual template/tokenizer, at most six extra requests
        // for 32 candidates. Non-monotonic tokenization can omit an extra note, never exceed budget.
        let mut lo=1usize;
        let mut hi=candidates.len();
        while lo<=hi{
            let mid=lo+(hi-lo)/2;
            let trial=crate::long_memory::with_notes(&m,&candidates[..mid]).map_err(GenerationFailure::Rejected)?;
            if validate_messages(&trial).is_err(){hi=mid-1;continue}
            let count=self.prompt_tokens(&trial,cancel).await?;
            if crate::context::memory_fits(base,count,max,self.ready.context,crate::long_memory::TOKEN_BUDGET){
                chosen=mid;n=count;input=trial;lo=mid+1;
            }else{hi=mid-1;}
        }
        let selected=candidates[..chosen].to_vec();
        let memory_ids=selected.iter().map(|note|note.id.clone()).collect();
        ch.send(ChatEvent::Budget{prompt_tokens:n,output_limit:max,memory_notes:chosen,memory_tokens:n.saturating_sub(base),memory_candidates:candidates.len(),memory_ids}).map_err(err)?;
        let m=input;
        let started=Instant::now();
        let mut first_text:Option<u64>=None;
        let mut completion=crate::stream_contract::Completion::new(n,max);
        let mut body=json!({"messages":m,"max_tokens":max,"temperature":temp,"stream":true,"cache_prompt":true,"stream_options":{"include_usage":true}});
        sampling.merge(&mut body)?;
        let request=self.http.post(format!("{}/v1/chat/completions",self.base)).bearer_auth(&self.key).json(&body);
        let wait_cancel=async{while !cancel.load(Ordering::SeqCst){sleep(Duration::from_millis(100)).await;}};
        let response=tokio::select!{_ = wait_cancel=>return Err("Cancelado; recarga el modelo".into()), r=request.send()=>r.map_err(err)?.error_for_status().map_err(err)?};
        let mime=response.headers().get(reqwest::header::CONTENT_TYPE).and_then(|v|v.to_str().ok());
        if !mime.is_some_and(|v|v.split(';').next().is_some_and(|s|s.trim().eq_ignore_ascii_case("text/event-stream"))){
            return Err("Tipo de contenido SSE inesperado".into())
        }
        let mut received=0usize;
        let mut events=response.bytes_stream().map(move |r| -> Result<_,String>{
            let b=r.map_err(err)?;
            received=received.checked_add(b.len()).ok_or("Overflow SSE")?;
            if received>8*1024*1024{return Err("Flujo SSE supera límite total".into())}Ok(b)
        }).eventsource();
        
        loop{
            let wait_cancel=async{while !cancel.load(Ordering::SeqCst){sleep(Duration::from_millis(100)).await;}};
            let next=tokio::select!{_ = wait_cancel=>return Err("Cancelado; recarga el modelo".into()), n=events.next()=>n};
            let e=next.ok_or("Flujo interrumpido sin DONE")?.map_err(err)?;
            if e.data.len()>1024*1024{return Err("Evento SSE supera límite".into())}
            if e.data=="[DONE]"{
                let terminal=completion.terminal()?;
                if cancel.load(Ordering::SeqCst){return Err("Cancelado; recarga el modelo".into())}
                let elapsed_ms=started.elapsed().as_millis() as u64;
                let completion_tokens=Some(terminal.completion_tokens);
                let tokens_per_second=completion_tokens.filter(|_|elapsed_ms>0).map(|n|n as f64*1000.0/elapsed_ms as f64);
                ch.send(ChatEvent::Metrics{ttft_ms:first_text,elapsed_ms,completion_tokens,tokens_per_second,decode_tokens_per_second:terminal.decode_tokens_per_second}).map_err(err)?;
                ch.send(ChatEvent::Done{finish_reason:terminal.finish_reason}).map_err(err)?;return Ok(selected)
            }
            let v:Value=serde_json::from_str(&e.data).map_err(err)?;
            for part in completion.accept(&v)? {
                if first_text.is_none(){first_text=Some(started.elapsed().as_millis() as u64);}
                let event=match part{
                    crate::stream_contract::Part::Content(s)=>ChatEvent::Token(s),
                    crate::stream_contract::Part::Reasoning(s)=>ChatEvent::Reasoning(s),
                };
                ch.send(event).map_err(err)?;
            }
        }
    }
}
#[cfg(test)]
mod tests{
    use super::*;
    #[cfg(windows)]
    #[test]fn model_read_share_lease_blocks_write_and_rename(){
        let path=std::env::temp_dir().join(format!("mcf-lease-{}.gguf",uuid::Uuid::new_v4()));
        let moved=path.with_extension("moved");
        fs::write(&path,b"test").unwrap();
        let lease=lock_model(&path).unwrap();
        assert_eq!(fs::read(&path).unwrap(),b"test");
        assert!(fs::OpenOptions::new().write(true).open(&path).is_err());
        assert!(fs::rename(&path,&moved).is_err());
        drop(lease);fs::rename(&path,&moved).unwrap();fs::remove_file(moved).unwrap();
    }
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
