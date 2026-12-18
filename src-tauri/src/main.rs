#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]
mod engine;
mod stream_contract;
mod storage;
mod gguf;
mod resources;
mod process;
mod listener;
mod runtime_integrity;
mod instance;
mod operations;
mod memory_planner;
mod context;
mod sampling;
mod gpu_probe;
mod lab_profile;
mod long_memory;
mod memory_intelligence;
mod memory_claim;
#[cfg(test)]
mod memory_verifier_lab;
mod memory_eval;
mod memory_semantic;
mod memory_formal;
mod memory_hybrid;
use engine::{Engine, Model, Profile, Message, ChatEvent, Ready};
use std::{path::PathBuf, sync::atomic::Ordering};
use tauri::{Manager, State, ipc::Channel};
use tokio::sync::Mutex;
struct App { engine: Mutex<Option<Engine>>, embedder: Mutex<Option<memory_semantic::Embedder>>, operations: operations::Operations, db: PathBuf, lab_verified:bool, _instance: std::fs::File }
#[tauri::command]
fn physical_memory()->Result<resources::MemoryReading,String>{resources::capture()}
#[tauri::command]
async fn rank_sources(state:State<'_,App>,folder:String,query:String,documents:Vec<String>,operation_id:String)->Result<Vec<usize>,String>{
    let engine=state.engine.try_lock().map_err(|_|"Motor ocupado")?;
    if engine.is_some() || state.embedder.lock().await.is_some(){
        return Err("Descarga de memoria el modelo de chat antes de ordenar fuentes".into())
    }
    let operation=state.operations.begin(&operation_id)?;
    memory_semantic::sources::rank(&folder,&query,&documents,&operation.flag).await
}
#[tauri::command]
async fn scan_models(folder: String) -> Result<Vec<Model>, String> {
    tokio::task::spawn_blocking(move || engine::scan(&folder)).await.map_err(|e| e.to_string())?
}
/// Informational stages only. Ready remains authoritative only on successful IPC return.
#[derive(Clone,serde::Serialize)]
struct LoadProgress {
    operation_id:String,
    stage:&'static str,
    bytes_read:Option<u64>,
    bytes_total:Option<u64>,
}
fn load_progress(channel:&Channel<LoadProgress>,operation_id:&str,stage:&'static str,bytes:Option<(u64,u64)>){
    // A closed renderer must not alter backend lifecycle or persist a false success.
    let _=channel.send(LoadProgress{operation_id:operation_id.to_owned(),stage,
        bytes_read:bytes.map(|v|v.0),bytes_total:bytes.map(|v|v.1)});
}
#[tauri::command]
async fn load_model(state: State<'_, App>, folder: String, path: String, profile: Profile, operation_id:String, on_progress:Channel<LoadProgress>) -> Result<Ready,String> {
    let mut guard = state.engine.try_lock().map_err(|_| "Motor ocupado".to_string())?;
    profile.validate()?;
    let operation=state.operations.begin(&operation_id)?;
    // Complete non-loading validation first; never hold two engines at once.
    let flag=operation.flag.clone();let context=profile.context;
    let progress=on_progress.clone();let progress_id=operation_id.clone();
    load_progress(&on_progress,&operation_id,"validating_model",None);
    let (model,sha256,model_lease)=tokio::task::spawn_blocking(move || {
        let (model,model_lease)=engine::selected_locked(&folder,&path)?;
        model.admit_chat(context)?;
        let bytes=model.bytes;
        load_progress(&progress,&progress_id,"hashing_model",Some((0,bytes)));
        let sha256=engine::fingerprint(std::path::Path::new(&model.path),bytes,&flag,
            |read|load_progress(&progress,&progress_id,"hashing_model",Some((read,bytes))))?;
        Ok::<_,String>((model,sha256,model_lease))
    }).await.map_err(|e| e.to_string())??;
    load_progress(&on_progress,&operation_id,"verifying_runtime",None);
    let dir=Engine::prepare_runtime(&profile,&operation.flag).await?;
    if operation.flag.load(Ordering::SeqCst){return Err("Carga cancelada".into())}
    load_progress(&on_progress,&operation_id,"switching_model",None);
    if let Some(old)=state.embedder.lock().await.take(){old.stop().await?;}
    if let Some(mut old) = guard.take() { old.stop().await?; }
    load_progress(&on_progress,&operation_id,"starting_engine",None);
    let result = Engine::start(model.clone(), profile.clone(), sha256.clone(), dir, model_lease, &operation.flag).await;
    let last=if operation.flag.load(Ordering::SeqCst){"cancelled"}else if result.is_ok(){"ready"}else{"start_failed"};
    let db=state.db.clone();
    load_progress(&on_progress,&operation_id,"persisting_catalog",None);
    let persisted=tokio::task::spawn_blocking(move||storage::remember_model(&db,&model,&sha256,&profile,last))
        .await.is_ok_and(|r|r.is_ok());
    let mut runtime=result?;
    if operation.flag.load(Ordering::SeqCst){return Err("Carga cancelada".into())}
    runtime.ready.catalog_persisted=persisted;
    let ready = runtime.ready.clone();
    *guard = Some(runtime);
    Ok(ready)
}
/// Stored references only; the catalog never initiates a load.
#[tauri::command]
async fn catalog_models(state:State<'_,App>)->Result<Vec<storage::CatalogEntry>,String>{
    let db=state.db.clone();
    tokio::task::spawn_blocking(move||storage::model_catalog(&db)).await.map_err(|e|e.to_string())?
}
/// Reconcile UI after a rejected operation with the process actually owned by this app.
#[tauri::command]
async fn current_model(state: State<'_, App>) -> Result<Option<Ready>,String> {
    let mut guard=state.engine.try_lock().map_err(|_|"Motor ocupado".to_string())?;
    let ready=match guard.as_ref(){Some(engine)=>engine.live_ready().await,None=>None};
    if ready.is_none(){
        if let Some(mut failed)=guard.take(){failed.stop().await?;}
    }
    Ok(ready)
}
#[tauri::command]
async fn unload(state: State<'_, App>) -> Result<(),String> {
    let mut guard = state.engine.try_lock().map_err(|_| "Motor ocupado".to_string())?;
    if let Some(old)=state.embedder.lock().await.take(){old.stop().await?;}
    if let Some(mut engine) = guard.take() { engine.stop().await?; }
    Ok(())
}
#[tauri::command]
fn cancel(state: State<'_, App>,operation_id:String)->Result<bool,String>{state.operations.cancel(&operation_id)}
#[tauri::command]
async fn chat(state: State<'_, App>, messages: Vec<Message>, max_tokens: u32, temperature: f32, on_event: Channel<ChatEvent>,operation_id:String,sampling:Option<sampling::Sampling>,chat_id:Option<String>,turn_index:Option<usize>) -> Result<Option<String>,String> {
    let mut guard = state.engine.try_lock().map_err(|_| "Motor ocupado".to_string())?;
    let engine = guard.as_mut().ok_or("Carga primero un modelo")?;
    let operation=state.operations.begin(&operation_id)?;
    engine::validate_messages(&messages)?;
    if chat_id.is_some()!=turn_index.is_some()||chat_id.as_ref().is_some_and(|id|uuid::Uuid::parse_str(id).is_err())||turn_index.is_some_and(|i|i!=messages.len()-1){return Err("Referencia de turno inválida".into())}
    let query=messages.last().ok_or("Falta mensaje")?.content.clone();
    let db=long_memory::path(&state.db);
    let lookup=db.clone();let query_copy=query.clone();
    let mut candidates=tokio::task::spawn_blocking(move||long_memory::retrieve(&lookup,&query_copy)).await.map_err(|e|e.to_string())??;
    let mut semantic_warning=None;
    {
        let mut slot=state.embedder.lock().await;
        if let Some(enc)=slot.as_ref(){
            let enabled=long_memory::get(&db)?.enabled;
            if enabled{
                let attempt=async{
                    let pending=long_memory::vector_pending(&db,&enc.sha,8)?;
                    if !pending.is_empty(){let texts=pending.iter().map(|n|n.text.clone()).collect::<Vec<_>>();let vs=enc.embed(&texts,false,&operation.flag).await?;long_memory::vector_save(&db,&enc.sha,&pending,&vs)?;}
                    let q=enc.embed(&[query.clone()],true,&operation.flag).await?;
                    long_memory::retrieve_hybrid(&db,&query,&enc.sha,&q[0])
                }.await;
                match attempt{Ok(v)=>candidates=v,Err(_)=>{semantic_warning=Some("Recuperación semántica no disponible; se usó FTS5.".to_owned());if let Some(old)=slot.take(){let _=old.stop().await;}}}
            }
        }
    }
    if operation.flag.load(Ordering::SeqCst){return Err("Operación cancelada antes de inferencia".into())}

    let result = engine.generate(messages, max_tokens, temperature, sampling.unwrap_or_default(), candidates, &operation.flag, on_event).await;
    if operation.flag.load(Ordering::SeqCst) || result.as_ref().is_err_and(|e| !e.recoverable()) {
        if let Some(mut failed) = guard.take() { failed.stop().await?; }
    }
    if operation.flag.load(Ordering::SeqCst){return Err("Operación cancelada; recarga el modelo".into())}
    let selected=result.map_err(|e|e.message())?;
    // Record IDs only, after terminal success. An audit-write error must not discard a completed answer.
    let turn=uuid::Uuid::parse_str(&operation_id).map_err(|_|"ID inválido")?.to_string();
    match tokio::task::spawn_blocking(move||long_memory::log_usage(&db,&turn,&selected,chat_id.as_deref(),turn_index)).await{
        Ok(Ok(()))=>Ok(semantic_warning),
        _=>Ok(Some(format!("{}Respuesta completada; no se confirmó el registro de recuerdos usados.",semantic_warning.map(|s|format!("{s} ")).unwrap_or_default())))
    }
}
// Mutations cannot race an active inference. A returned snapshot is committed SQLite state.
#[tauri::command]
async fn memory_get(state:State<'_,App>)->Result<long_memory::Snapshot,String>{
    let db=long_memory::path(&state.db);
    tokio::task::spawn_blocking(move||long_memory::get(&db)).await.map_err(|e|e.to_string())?
}
#[tauri::command]
async fn memory_backup_create(state:State<'_,App>)->Result<String,String>{
    let _guard=state.engine.try_lock().map_err(|_|"Motor ocupado".to_string())?;
    let db=long_memory::path(&state.db);
    tokio::task::spawn_blocking(move||long_memory::create_backup(&db)).await.map_err(|e|e.to_string())?
}
#[tauri::command]
async fn memory_backup_list(state:State<'_,App>)->Result<Vec<long_memory::BackupEntry>,String>{
    let db=long_memory::path(&state.db);
    tokio::task::spawn_blocking(move||long_memory::list_backups(&db)).await.map_err(|e|e.to_string())?
}
#[tauri::command]
async fn memory_backup_preview(state:State<'_,App>,name:String)->Result<long_memory::BackupPreview,String>{
    let db=long_memory::path(&state.db);
    tokio::task::spawn_blocking(move||long_memory::preview_backup(&db,&name)).await.map_err(|e|e.to_string())?
}
#[tauri::command]
async fn memory_backup_restore(state:State<'_,App>,name:String,expected_sha256:String,ids:Vec<String>)->Result<long_memory::Snapshot,String>{
    let _guard=state.engine.try_lock().map_err(|_|"Motor ocupado".to_string())?;
    let db=long_memory::path(&state.db);
    tokio::task::spawn_blocking(move||long_memory::restore_backup(&db,&name,&expected_sha256,ids)).await.map_err(|e|e.to_string())?
}
#[tauri::command]
async fn memory_save(state:State<'_,App>,id:String,text:String,relevant_only:Option<bool>,category:Option<String>,importance:Option<u8>,source:Option<String>)->Result<long_memory::Snapshot,String>{
    let _guard=state.engine.try_lock().map_err(|_|"Motor ocupado".to_string())?;
    let db=long_memory::path(&state.db);
    tokio::task::spawn_blocking(move||long_memory::save(&db,id,text,relevant_only,category,importance,source)).await.map_err(|e|e.to_string())?
}
#[tauri::command]
async fn memory_delete(state:State<'_,App>,id:String)->Result<long_memory::Snapshot,String>{
    let _guard=state.engine.try_lock().map_err(|_|"Motor ocupado".to_string())?;
    let db=long_memory::path(&state.db);
    tokio::task::spawn_blocking(move||long_memory::delete(&db,&id)).await.map_err(|e|e.to_string())?
}
#[tauri::command]
async fn memory_clear(state:State<'_,App>)->Result<long_memory::Snapshot,String>{
    let _guard=state.engine.try_lock().map_err(|_|"Motor ocupado".to_string())?;
    if let Some(old)=state.embedder.lock().await.take(){old.stop().await?;}
    let db=long_memory::path(&state.db);
    tokio::task::spawn_blocking(move||long_memory::clear(&db)).await.map_err(|e|e.to_string())?
}
#[tauri::command]
async fn memory_set_enabled(state:State<'_,App>,enabled:bool)->Result<long_memory::Snapshot,String>{
    let _guard=state.engine.try_lock().map_err(|_|"Motor ocupado".to_string())?;
    if !enabled{if let Some(old)=state.embedder.lock().await.take(){old.stop().await?;}}
    let db=long_memory::path(&state.db);
    tokio::task::spawn_blocking(move||long_memory::enabled(&db,enabled)).await.map_err(|e|e.to_string())?
}
#[tauri::command]
async fn memory_set_suggestions(state:State<'_,App>,enabled:bool)->Result<long_memory::Snapshot,String>{
    let _guard=state.engine.try_lock().map_err(|_|"Motor ocupado".to_string())?;
    let db=long_memory::path(&state.db);
    tokio::task::spawn_blocking(move||long_memory::suggestions(&db,enabled)).await.map_err(|e|e.to_string())?
}
#[tauri::command]
async fn memory_suggestion_allowed(state:State<'_,App>,text:String)->Result<bool,String>{
    let db=long_memory::path(&state.db);
    tokio::task::spawn_blocking(move||long_memory::suggestion_allowed(&db,&text)).await.map_err(|e|e.to_string())?
}
#[derive(serde::Serialize)]
struct SemanticRanks{baseline:Vec<Vec<String>>,hybrid:Vec<Vec<String>>,lexical_candidates:Vec<Vec<String>>,dense_candidates:Vec<Vec<String>>}
#[derive(serde::Serialize)]
struct SemanticQuality{baseline:memory_eval::Report,hybrid:memory_eval::Report,paired:memory_eval::Paired,qualified:bool,rankings:SemanticRanks,gate:memory_eval::GateMetrics,#[serde(skip_serializing_if="Option::is_none")] diagnostics:Option<SemanticDiagnostics>}
#[derive(serde::Serialize)]
struct SemanticDiagnostics{raw_scores:Vec<Vec<(String,f64)>>,no_floor:memory_eval::Report,adaptive_rrf:memory_eval::Report,no_floor_gate:memory_eval::GateMetrics,adaptive_gate:memory_eval::GateMetrics,no_floor_top10:Vec<Vec<String>>,adaptive_top10:Vec<Vec<String>>}
async fn score_encoder(enc:&memory_semantic::Embedder,corpus:&memory_eval::Corpus,flag:&std::sync::atomic::AtomicBool,diagnostic:bool)->Result<SemanticQuality,String>{
    let lex=long_memory::benchmark_lex(corpus)?;
    let mut baseline_iter=lex.iter();let baseline=memory_eval::evaluate(&corpus.cases,|_|Ok(baseline_iter.next().ok_or("Fixture inválido")?.clone()))?;
    let mut dense_rows=vec![];
    for chunk in corpus.memories.chunks(8){let texts=chunk.iter().map(|m|m.text.clone()).collect::<Vec<_>>();let vs=enc.embed(&texts,false,flag).await?;dense_rows.extend(chunk.iter().map(|m|m.id.clone()).zip(vs));}
    let texts:std::collections::HashMap<String,String>=corpus.memories.iter().map(|m|(m.id.clone(),m.text.clone())).collect();
    let mut fused=vec![];let mut dense_candidates=vec![];let mut raw_scores=vec![];let mut no_floor=vec![];let mut adaptive=vec![];
    for (i,chunk) in corpus.cases.chunks(8).enumerate(){
        let queries=chunk.iter().map(|c|c.query.clone()).collect::<Vec<_>>();
        for (j,q) in enc.embed(&queries,true,flag).await?.iter().enumerate(){let rank=if diagnostic{let d=memory_semantic::rank_diagnostic(&chunk[j].query,q,&lex[i*8+j],&dense_rows,&texts)?;
            raw_scores.push(d.raw_scores);no_floor.push(d.no_floor);adaptive.push(d.adaptive);d.production
        }else{memory_semantic::rank_verified(&chunk[j].query,q,&lex[i*8+j],&dense_rows,&texts)?};
        fused.push(rank.hits);dense_candidates.push(rank.dense_candidates);}
    }
    let paired=memory_eval::paired(&corpus.cases,&lex,&fused)?;
    let mut i=fused.iter();let hybrid=memory_eval::evaluate(&corpus.cases,|_|i.next().cloned().ok_or("Fixture inválido".into()))?;
    let top10=|rows:&[Vec<String>]|rows.iter().map(|v|v.iter().take(10).cloned().collect()).collect();
    let rankings=SemanticRanks{baseline:top10(&lex),hybrid:top10(&fused),lexical_candidates:lex.clone(),dense_candidates};
    let qualified=memory_eval::improves(&baseline,&hybrid);
    let gate=memory_eval::gate_metrics(&corpus.cases,&fused)?;
    let diagnostics=if diagnostic{
        let report=|rows:&[Vec<String>]|{let mut it=rows.iter();memory_eval::evaluate(&corpus.cases,|_|it.next().cloned().ok_or("Fixture inválido".into()))};
        Some(SemanticDiagnostics{raw_scores,no_floor:report(&no_floor)?,adaptive_rrf:report(&adaptive)?,no_floor_gate:memory_eval::gate_metrics(&corpus.cases,&no_floor)?,adaptive_gate:memory_eval::gate_metrics(&corpus.cases,&adaptive)?,no_floor_top10:top10(&no_floor),adaptive_top10:top10(&adaptive)})
    }else{None};
    Ok(SemanticQuality{baseline,hybrid,paired,qualified,rankings,gate,diagnostics})
}
#[derive(serde::Serialize)]
struct SemanticReceipt{model:String,sha256:String,activation_scope:&'static str,baseline:memory_eval::Report,hybrid:memory_eval::Report,paired:memory_eval::Paired,indexed:usize,#[serde(skip_serializing_if="Option::is_none")] rankings:Option<SemanticRanks>,#[serde(skip_serializing_if="Option::is_none")] holdout:Option<SemanticQuality>,#[serde(skip_serializing_if="Option::is_none")] prospective:Option<SemanticQuality>,#[serde(skip_serializing_if="Option::is_none")] prospective_v3:Option<SemanticQuality>,gate:memory_eval::GateMetrics,#[serde(skip_serializing_if="Option::is_none")] diagnostics:Option<SemanticDiagnostics>,#[serde(skip_serializing_if="Option::is_none")] prefix_contract:Option<serde_json::Value>}
#[tauri::command]
async fn memory_semantic_start(state:State<'_,App>,path:String,operation_id:String,diagnostic_holdout:Option<bool>)->Result<SemanticReceipt,String>{
    // Only the existing isolated CI fixture may activate a canonical-pass
    // encoder after an independent quality failure, to test lifecycle.
    // The ordinary application never gets this diagnostic exception.
    let diagnostic=diagnostic_holdout.unwrap_or(false);
    if diagnostic&&(!std::env::var_os("MCF_CI_EMBEDDING_MODEL").is_some_and(|p|std::path::Path::new(&p)==std::path::Path::new(&path))||
        !state.lab_verified){
        return Err("El diagnóstico de encoder requiere el fixture CI y un perfil LAB aislado".into())
    }
    let guard=state.engine.try_lock().map_err(|_|"Motor ocupado".to_string())?;
    if guard.is_none(){return Err("Carga primero el GGUF conversacional; el encoder es opcional".into())}
    let mut slot=state.embedder.lock().await;
    if let Some(old)=slot.take(){old.stop().await?;}
    let operation=state.operations.begin(&operation_id)?;
    let db=long_memory::path(&state.db);if !long_memory::get(&db)?.enabled{return Err("Activa primero la memoria".into())}
    let enc=memory_semantic::Embedder::start(path,&operation.flag).await?;
    if diagnostic{
        let lock:serde_json::Value=serde_json::from_str(include_str!("../../config/lab_embedding.lock.json")).map_err(|_|"Lock CI del encoder inválido")?;
        if lock["sha256"].as_str()!=Some(enc.sha.as_str()){enc.stop().await?;return Err("El encoder no coincide con el fixture CI fijado".into())}
    }
    let prefix_contract=if diagnostic{
        let sample=["La bicicleta está en el garaje.".to_owned()];
        let q=enc.embed(&sample,true,&operation.flag).await?;
        let p=enc.embed(&sample,false,&operation.flag).await?;
        let cosine=q[0].iter().zip(&p[0]).map(|(a,b)|*a as f64*(*b as f64)).sum::<f64>();
        let norm=|v:&[f32]|v.iter().map(|x|(*x as f64).powi(2)).sum::<f64>().sqrt();
        if !cosine.is_finite()||cosine>=0.999|| (norm(&q[0])-1.0).abs()>1e-5||(norm(&p[0])-1.0).abs()>1e-5{enc.stop().await?;return Err("Contrato de prefijos/pooling E5 fijado no verificado".into())}
        Some(serde_json::json!({"dimension":q[0].len(),"cosine":cosine,"query_norm":norm(&q[0]),"passage_norm":norm(&p[0])}))
    }else{None};
    let corpus=memory_eval::corpus()?;
    let SemanticQuality{baseline,hybrid,paired,qualified,rankings,gate,diagnostics}=score_encoder(&enc,&corpus,&operation.flag,diagnostic).await?;
    if !qualified{
        enc.stop().await?;
        return Err(format!("Encoder no supera aceptación de recuperación; FTS5 sigue activo. {}",serde_json::to_string(&serde_json::json!({"baseline":baseline,"hybrid":hybrid,"paired":paired})).unwrap_or_default()))
    }
    // Independent frozen quality must also pass before any normal activation.
    // Evaluate all three holdouts with identical ranking and unchanged thresholds.
    let independent=score_encoder(&enc,&memory_eval::holdout()?,&operation.flag,diagnostic).await?;
    let prospect=score_encoder(&enc,&memory_eval::holdout_v2()?,&operation.flag,diagnostic).await?;
    let prospect_v3=score_encoder(&enc,&memory_eval::holdout_v3()?,&operation.flag,diagnostic).await?;
    let generalizes=independent.qualified&&prospect.qualified&&prospect_v3.qualified;
    if !generalizes&&!diagnostic{
        enc.stop().await?;
        return Err(format!("Encoder no supera aceptación de recuperación; FTS5 sigue activo. {}",serde_json::to_string(&serde_json::json!({
            "baseline":baseline,"hybrid":hybrid,"paired":paired,
            "independent_qualified":independent.qualified,"prospective_qualified":prospect.qualified,
            "independent":independent.hybrid,"prospective":prospect.hybrid,"prospective_v3_qualified":prospect_v3.qualified,"prospective_v3":prospect_v3.hybrid
        })).unwrap_or_default()))
    }
    let activation_scope=if generalizes{"QUALIFIED"}else{"LAB_DIAGNOSTIC_ONLY"};
    let holdout=diagnostic.then_some(independent);
    let prospective=diagnostic.then_some(prospect);
    let prospective_v3=diagnostic.then_some(prospect_v3);
    let mut indexed=0;
    loop{if operation.flag.load(Ordering::SeqCst){return Err("Indexación cancelada; FTS5 sigue activo".into())}
        let pending=long_memory::vector_pending(&db,&enc.sha,8)?;if pending.is_empty(){break}
        let texts=pending.iter().map(|n|n.text.clone()).collect::<Vec<_>>();
        let vs=enc.embed(&texts,false,&operation.flag).await?;long_memory::vector_save(&db,&enc.sha,&pending,&vs)?;indexed+=pending.len();
    }
    let receipt=SemanticReceipt{model:enc.name.clone(),sha256:enc.sha.clone(),activation_scope,baseline,hybrid,paired,indexed,rankings:diagnostic.then_some(rankings),holdout,prospective,prospective_v3,gate,diagnostics,prefix_contract};*slot=Some(enc);Ok(receipt)
}
#[tauri::command]
async fn memory_semantic_status(state:State<'_,App>)->Result<Option<String>,String>{
    let slot=state.embedder.try_lock().map_err(|_|"Encoder ocupado".to_string())?;
    Ok(slot.as_ref().filter(|e|e.live()).map(|e|e.name.clone()))
}
#[tauri::command]
async fn memory_semantic_stop(state:State<'_,App>)->Result<long_memory::Snapshot,String>{
    let _guard=state.engine.try_lock().map_err(|_|"Motor ocupado".to_string())?;
    if let Some(old)=state.embedder.lock().await.take(){old.stop().await?;}
    let db=long_memory::path(&state.db);long_memory::vector_clear(&db)
}
#[tauri::command]
async fn memory_set_intelligent(state:State<'_,App>,enabled:bool)->Result<long_memory::Snapshot,String>{
    let _guard=state.engine.try_lock().map_err(|_|"Motor ocupado".to_string())?;
    let db=long_memory::path(&state.db);
    tokio::task::spawn_blocking(move||long_memory::intelligent(&db,enabled)).await.map_err(|e|e.to_string())?
}
#[derive(serde::Serialize)]
struct ExtractionReceipt{candidates:Vec<long_memory::Candidate>,stats:memory_intelligence::ExtractionStats}
#[tauri::command]
async fn memory_extract(state:State<'_,App>,user_text:String,operation_id:String)->Result<ExtractionReceipt,String>{
    let sources=memory_intelligence::extraction_sources(&user_text)?;
    if sources.is_empty(){return Ok(ExtractionReceipt{candidates:vec![],stats:Default::default()})}
    let mut guard=state.engine.try_lock().map_err(|_|"Motor ocupado".to_string())?;
    let operation=state.operations.begin(&operation_id)?;
    let db=long_memory::path(&state.db);
    if !tokio::task::spawn_blocking(move||long_memory::extraction_enabled(&db)).await.map_err(|e|e.to_string())??{return Ok(ExtractionReceipt{candidates:vec![],stats:Default::default()})}
    let mut proposals:Vec<memory_intelligence::Proposal>=vec![];
    let mut stats=memory_intelligence::ExtractionStats::default();
    // Independent literal user spans only; at most three calls under the
    // same operation and engine lease. No intermediate DB writes.
    for source in &sources{
        let engine=guard.as_ref().ok_or("Carga primero un modelo")?;
        let data=serde_json::json!({"user_message":source}).to_string();
        let result=engine.structured(memory_intelligence::EXTRACT_SYSTEM,&data,memory_intelligence::extraction_schema(),memory_intelligence::EXTRACTION_TOKENS,&operation.flag).await;
        if operation.flag.load(Ordering::SeqCst)||result.as_ref().is_err_and(|e|!e.recoverable()){
            if let Some(mut failed)=guard.take(){failed.stop().await?;}
        }
        if operation.flag.load(Ordering::SeqCst){return Err("Análisis cancelado; recarga el modelo".into())}
        let raw=result.map_err(|e|e.message())?;
        let (span_proposals,span_stats)=memory_intelligence::extraction_report(source,&raw)?;
        stats.model_facts+=span_stats.model_facts;
        stats.category_corrections+=span_stats.category_corrections;
        for (proposal,raw_category) in span_proposals.into_iter().zip(span_stats.raw_categories){
            if proposals.iter().any(|p|p.text.eq_ignore_ascii_case(&proposal.text)){continue}
            proposals.push(proposal);
            stats.raw_categories.push(raw_category);
        }
    }
    if proposals.len()>memory_intelligence::MAX_TURN_FACTS{return Err("El análisis encontró más de tres recuerdos; divide el mensaje o guárdalos manualmente.".into())}
    stats.accepted=proposals.len();stats.rejected=stats.model_facts.saturating_sub(stats.accepted);
    // Fallback is allowed only for a single full assertion, never used to
    // fill missing model facts in a multifactual turn.
    if proposals.is_empty()&&sources.len()==1&&sources[0]==user_text.trim(){if let Some(p)=memory_intelligence::explicit_fallback(&user_text){proposals.push(p);stats.fallback=true;}}
    if operation.flag.load(Ordering::SeqCst){return Err("Análisis cancelado; no se guardaron propuestas".into())}
    let origin=if stats.fallback{"explicit"}else{"gguf"};
    // No active memory is written by inference. The engine guard serializes staging with forget/pause.
    let db=long_memory::path(&state.db);
    let candidates=tokio::task::spawn_blocking(move||long_memory::stage_candidates(&db,&proposals,origin)).await.map_err(|e|e.to_string())??;
    Ok(ExtractionReceipt{candidates,stats})
}
#[tauri::command]
async fn memory_review(state:State<'_,App>,id:String,expected:String,proposed:String,operation_id:String,diagnostic_model_only:Option<bool>)->Result<memory_intelligence::ReviewReceipt,String>{
    let model_only=diagnostic_model_only.unwrap_or(false);
    // Read-only diagnostic uses the same validated note and operation.
    // Unlike encoder activation it cannot enable retrieval or write memory;
    // it also permits the formal physical isolated-account review.
    if proposed.trim().is_empty()||proposed.len()>long_memory::MAX_NOTE_BYTES||proposed.contains('\0'){return Err("Propuesta inválida".into())}
    let mut guard=state.engine.try_lock().map_err(|_|"Motor ocupado".to_string())?;
    let operation=state.operations.begin(&operation_id)?;
    let db=long_memory::path(&state.db);
    let previous=tokio::task::spawn_blocking(move||long_memory::current_note(&db,&id)).await.map_err(|e|e.to_string())??;
    if previous.text!=expected{return Err("El recuerdo cambió; vuelve a consultar".into())}
    if !model_only{if let Some(review)=memory_intelligence::symbolic_review(&previous.text,&proposed).or_else(||memory_intelligence::explicit_polarity_review(&previous.text,&proposed)).or_else(||memory_intelligence::literal_retraction_review(&previous.text,&proposed)).or_else(||memory_intelligence::structured_attribute_review(&previous.text,&proposed)){return Ok(memory_intelligence::ReviewReceipt{review,origin:"symbolic"})}}
    let engine=guard.as_ref().ok_or("Carga primero un modelo")?;
    let data=serde_json::json!({"previous":previous.text,"proposed":proposed}).to_string();
    let result=engine.structured(memory_intelligence::REVIEW_SYSTEM,&data,memory_intelligence::review_schema(),memory_intelligence::REVIEW_TOKENS,&operation.flag).await;
    if operation.flag.load(Ordering::SeqCst)||result.as_ref().is_err_and(|e|!e.recoverable()){
        if let Some(mut failed)=guard.take(){failed.stop().await?;}
    }
    if operation.flag.load(Ordering::SeqCst){return Err("Revisión cancelada; recarga el modelo".into())}
    let review=memory_intelligence::parse_review(&result.map_err(|e|e.message())?)?;
    if !matches!(review.action.as_str(),"revise"|"contradict"|"compatible"|"duplicate"){return Ok(memory_intelligence::ReviewReceipt{review,origin:"gguf"})}
    let verification_data=serde_json::json!({"pair":serde_json::from_str::<serde_json::Value>(&data).map_err(|_|"Datos de revisión inválidos")?,"classification":&review}).to_string();
    let engine=guard.as_ref().ok_or("Motor no disponible")?;
    let second=engine.structured(memory_intelligence::VERIFY_SYSTEM,&verification_data,memory_intelligence::verification_schema(),memory_intelligence::REVIEW_TOKENS,&operation.flag).await;
    if operation.flag.load(Ordering::SeqCst)||second.as_ref().is_err_and(|e|!e.recoverable()){
        if let Some(mut failed)=guard.take(){failed.stop().await?;}
    }
    if operation.flag.load(Ordering::SeqCst){return Err("Revisión cancelada; recarga el modelo".into())}
    let review=memory_intelligence::combine_review(review,second.map_err(|e|e.message()).and_then(|raw|memory_intelligence::parse_verification(&raw)));
    let review=if model_only{review}else{memory_intelligence::conservative_advisory(review,&previous.text,&proposed)};
    Ok(memory_intelligence::ReviewReceipt{review,origin:"gguf_verified"})
}
#[tauri::command]
async fn memory_candidate_dismiss(state:State<'_,App>,id:String)->Result<long_memory::Snapshot,String>{
    let _guard=state.engine.try_lock().map_err(|_|"Motor ocupado".to_string())?;
    let db=long_memory::path(&state.db);
    tokio::task::spawn_blocking(move||long_memory::dismiss_candidate(&db,&id)).await.map_err(|e|e.to_string())?
}
#[tauri::command]
async fn memory_candidate_approve(state:State<'_,App>,candidate:String,target:Option<String>,expected:Option<String>,text:String,category:String,importance:u8,relevant_only:bool)->Result<long_memory::Snapshot,String>{
    let _guard=state.engine.try_lock().map_err(|_|"Motor ocupado".to_string())?;
    let db=long_memory::path(&state.db);
    tokio::task::spawn_blocking(move||{
        if target.is_some()!=expected.is_some(){return Err("Falta confirmar la versión objetivo".into())}
        long_memory::approve_candidate(&db,&candidate,target.as_deref().zip(expected.as_deref()),&text,category,importance,relevant_only)
    }).await.map_err(|e|e.to_string())?
}
#[tauri::command]
async fn memory_restore_revision(state:State<'_,App>,id:String,revision_id:String,expected:String)->Result<long_memory::Snapshot,String>{
    let _guard=state.engine.try_lock().map_err(|_|"Motor ocupado".to_string())?;
    let db=long_memory::path(&state.db);
    tokio::task::spawn_blocking(move||long_memory::restore_revision(&db,&id,&revision_id,&expected)).await.map_err(|e|e.to_string())?
}
#[tauri::command]
async fn memory_review_neighbors(state:State<'_,App>,text:String,category:String,exclude_id:Option<String>)->Result<Vec<long_memory::Note>,String>{
    let db=long_memory::path(&state.db);
    tokio::task::spawn_blocking(move||long_memory::review_neighbors(&db,&text,&category,exclude_id.as_deref())).await.map_err(|e|e.to_string())?
}
#[tauri::command]
async fn memory_revise(state:State<'_,App>,id:String,expected:String,text:String,category:String,importance:u8,relevant_only:bool)->Result<long_memory::Snapshot,String>{
    let _guard=state.engine.try_lock().map_err(|_|"Motor ocupado".to_string())?;
    let db=long_memory::path(&state.db);
    tokio::task::spawn_blocking(move||long_memory::revise(&db,&id,&expected,&text,category,importance,relevant_only)).await.map_err(|e|e.to_string())?
}
#[tauri::command]
async fn memory_revisions(state:State<'_,App>,id:String)->Result<Vec<long_memory::Revision>,String>{
    let db=long_memory::path(&state.db);
    tokio::task::spawn_blocking(move||long_memory::revisions(&db,&id)).await.map_err(|e|e.to_string())?
}
#[tauri::command]
async fn memory_delete_revision(state:State<'_,App>,id:String)->Result<long_memory::Snapshot,String>{
    let _guard=state.engine.try_lock().map_err(|_|"Motor ocupado".to_string())?;
    let db=long_memory::path(&state.db);
    tokio::task::spawn_blocking(move||long_memory::delete_revision(&db,&id)).await.map_err(|e|e.to_string())?
}
// Paired experiment over a literal approved LAB note. The same owned model
// receives either a question + proposed answer or its declarative claim.
// No output is used by chat; no model or gate is activated.
#[tauri::command]
async fn memory_claim_diagnostic(state:State<'_,App>,id:String,query:String,claim:String,value:String,operation_id:String,claim_first:bool)->Result<memory_claim::PairedReceipt,String>{
    if !state.lab_verified{return Err("Diagnóstico de memoria sólo disponible en perfil LAB verificado".into())}
    let mut guard=state.engine.try_lock().map_err(|_|"Motor ocupado".to_string())?;
    let db=long_memory::path(&state.db);
    let snapshot=tokio::task::spawn_blocking(move||long_memory::get(&db)).await.map_err(|e|e.to_string())??;
    if !snapshot.enabled{return Err("Memoria pausada".into())}
    let note=snapshot.notes.into_iter().find(|n|n.id==id).ok_or("Recuerdo no aprobado o eliminado")?;
    if !memory_intelligence::eligible(&note.text){return Err("Recuerdo no elegible para prueba semántica".into())}
    let (question_input,claim_input)=memory_claim::inputs(&query,&claim,&value,&note.text)?;
    let operation=state.operations.begin(&operation_id)?;
    let ordered=if claim_first{[&claim_input,&question_input]}else{[&question_input,&claim_input]};
    let mut outputs=[None,None];
    for (i,input) in ordered.into_iter().enumerate(){
        let r=guard.as_mut().ok_or("Carga primero un modelo")?.structured(memory_claim::SYSTEM,input,memory_claim::schema(),32,&operation.flag).await;
        match r{
            Ok(raw)=>outputs[i]=memory_claim::parse(&raw),
            Err(e) if e.recoverable()&&!operation.flag.load(Ordering::SeqCst)=>outputs[i]=None,
            Err(e)=>{
                if let Some(mut failed)=guard.take(){failed.stop().await?;}
                return Err(e.message())
            }
        }
    }
    if operation.flag.load(Ordering::SeqCst){
        if let Some(mut failed)=guard.take(){failed.stop().await?;}
        return Err("Diagnóstico cancelado".into())
    }
    if claim_first{outputs.swap(0,1);}
    Ok(memory_claim::PairedReceipt{question:outputs[0],claim:outputs[1]})
}
// Explicit lab-only shadow experiment: never intercept chat, apply changes,
/// read historical/deleted notes or inject an unverified response.
#[tauri::command]
async fn memory_lookup_diagnostic(state:State<'_,App>,query:String)->Result<memory_intelligence::LookupEvidence,String>{
    if !state.lab_verified{return Err("Diagnóstico de memoria sólo disponible en perfil LAB verificado".into())}
    let db=long_memory::path(&state.db);
    tokio::task::spawn_blocking(move||{
        let snapshot=long_memory::get(&db)?;
        let notes=snapshot.notes.into_iter().map(|n|(n.id,n.text)).collect::<Vec<_>>();
        Ok(memory_intelligence::shadow_lookup(&query,snapshot.enabled,&notes))
    }).await.map_err(|e|e.to_string())?
}
// User-requested lookup, independent of the conversational engine. The
// narrower deterministic policy stays outside automatic chat injection.
#[tauri::command]
async fn memory_lookup_typed(state:State<'_,App>,query:String)->Result<long_memory::TypedLookup,String>{
    let _guard=state.engine.try_lock().map_err(|_|"Motor ocupado".to_string())?;
    let db=long_memory::path(&state.db);
    tokio::task::spawn_blocking(move||long_memory::lookup_typed(&db,&query)).await.map_err(|e|e.to_string())?
}
// Formal lookup is explicitly requested, read-only with respect to knowledge.
#[tauri::command]
async fn memory_formal_assess(state:State<'_,App>,hypothesis:String)->Result<memory_formal::Assessment,String>{
    let _guard=state.engine.try_lock().map_err(|_|"Motor ocupado".to_string())?;
    let db=long_memory::path(&state.db);
    tokio::task::spawn_blocking(move||long_memory::formal_assess(&db,&hypothesis)).await.map_err(|e|e.to_string())?
}
#[tauri::command]
async fn memory_search(state:State<'_,App>,query:String,category:Option<String>)->Result<Vec<long_memory::Note>,String>{
    let db=long_memory::path(&state.db);
    tokio::task::spawn_blocking(move||long_memory::search(&db,&query,category.as_deref())).await.map_err(|e|e.to_string())?
}
#[tauri::command]
async fn memory_consolidation_candidates(state:State<'_,App>)->Result<Vec<Vec<long_memory::Note>>,String>{
    let db=long_memory::path(&state.db);
    tokio::task::spawn_blocking(move||long_memory::consolidation_candidates(&db)).await.map_err(|e|e.to_string())?
}
#[tauri::command]
async fn memory_similar(state:State<'_,App>,text:String,exclude_id:Option<String>)->Result<Vec<long_memory::Similar>,String>{
    let db=long_memory::path(&state.db);
    tokio::task::spawn_blocking(move||long_memory::similar(&db,&text,exclude_id.as_deref())).await.map_err(|e|e.to_string())?
}
#[tauri::command]
async fn memory_merge(state:State<'_,App>,keep_id:String,remove_id:String,text:String)->Result<long_memory::Snapshot,String>{
    let _guard=state.engine.try_lock().map_err(|_|"Motor ocupado".to_string())?;
    let db=long_memory::path(&state.db);
    tokio::task::spawn_blocking(move||long_memory::merge(&db,&keep_id,&remove_id,&text)).await.map_err(|e|e.to_string())?
}
#[tauri::command]
async fn memory_recent_usage(state:State<'_,App>)->Result<Vec<long_memory::Usage>,String>{
    let db=long_memory::path(&state.db);
    tokio::task::spawn_blocking(move||long_memory::recent_usage(&db)).await.map_err(|e|e.to_string())?
}
#[tauri::command]
async fn list_chats(state: State<'_, App>) -> Result<Vec<storage::Chat>,String> {
    let db = state.db.clone();
    tokio::task::spawn_blocking(move || storage::list(&db)).await.map_err(|e| e.to_string())?
}
#[tauri::command]
async fn save_chat(state: State<'_, App>, chat: storage::Chat) -> Result<(),String> {
    let db = state.db.clone();
    tokio::task::spawn_blocking(move || storage::save(&db, chat)).await.map_err(|e| e.to_string())?
}
#[tauri::command]
async fn delete_chat(state: State<'_, App>, id: String) -> Result<(),String> {
    let db = state.db.clone();
    tokio::task::spawn_blocking(move || storage::delete(&db, &id)).await.map_err(|e| e.to_string())?
}
#[tauri::command]
async fn backup_history(state: State<'_,App>)->Result<String,String>{
 let db=state.db.clone();
 tokio::task::spawn_blocking(move||storage::backup(&db)).await.map_err(|e|e.to_string())?
}
#[tauri::command]
async fn get_chat(state: State<'_,App>,id:String)->Result<storage::Chat,String>{
    let db=state.db.clone();
    tokio::task::spawn_blocking(move||storage::get(&db,&id)).await.map_err(|e|e.to_string())?
}
#[tauri::command]
async fn search_chats(state:State<'_,App>,query:String,offset:u32)->Result<Vec<storage::Summary>,String>{
    let db=state.db.clone();
    tokio::task::spawn_blocking(move||storage::summaries(&db,&query,offset)).await.map_err(|e|e.to_string())?
}
#[tauri::command]
async fn estimate_memory(folder:String,path:String,context:u32)->Result<memory_planner::Estimate,String>{
 tokio::task::spawn_blocking(move||{let model=engine::selected(&folder,&path)?;memory_planner::estimate(&model,context)}).await.map_err(|e|e.to_string())?
}
#[tauri::command]
async fn estimate_hybrid_memory(folder:String,path:String,profile:Profile)->Result<memory_planner::HybridEstimate,String>{
 tokio::task::spawn_blocking(move||{let model=engine::selected(&folder,&path)?;memory_planner::estimate_hybrid(&model,&profile)}).await.map_err(|e|e.to_string())?
}
#[tauri::command]
async fn list_backups(state:State<'_,App>)->Result<Vec<String>,String>{
    let db=state.db.clone();
    tokio::task::spawn_blocking(move||storage::backup_names(&db)).await.map_err(|e|e.to_string())?
}
#[tauri::command]
async fn import_backup(state:State<'_,App>,name:String)->Result<usize,String>{
 let db=state.db.clone();tokio::task::spawn_blocking(move||storage::import_backup(&db,&name)).await.map_err(|e|e.to_string())?
}
#[tauri::command]
async fn rename_chat(state:State<'_,App>,id:String,title:String)->Result<(),String>{
    let db=state.db.clone();
    tokio::task::spawn_blocking(move||storage::rename(&db,&id,&title)).await.map_err(|e|e.to_string())?
}
#[tauri::command]
async fn gpu_memory()->Result<Vec<gpu_probe::GpuMemory>,String>{
 tokio::task::spawn_blocking(gpu_probe::capture).await.map_err(|e|e.to_string())?
}
#[tauri::command]
async fn export_chat_json(state:State<'_,App>,id:String)->Result<String,String>{
 let db=state.db.clone();tokio::task::spawn_blocking(move||storage::export_json(&db,&id)).await.map_err(|e|e.to_string())?
}
#[tauri::command]
async fn import_chat_json(state:State<'_,App>,raw:String)->Result<storage::Chat,String>{
 let db=state.db.clone();tokio::task::spawn_blocking(move||storage::import_json(&db,&raw)).await.map_err(|e|e.to_string())?
}
fn main() {
    let lab = lab_profile::current().unwrap_or_else(|e| {
        eprintln!("LAB: {e}"); std::process::exit(2)
    });
    let mut context = tauri::generate_context!();
    if let Some(root)=&lab {
        context.config_mut().app.app_directories_override =
            Some(tauri::utils::config::AppDirectoriesOverride::Root(root.clone()));
    }
    tauri::Builder::default().setup(move |app| {
        let dir = app.path().app_local_data_dir()?;
        if let Some(expected)=&lab {
            if dir.canonicalize()? != expected.canonicalize()? {
                return Err(std::io::Error::other("Tauri no confirmo el directorio LAB").into());
            }
            lab_profile::verify_root(&dir)?;
        }
        std::fs::create_dir_all(&dir)?;
        let instance=instance::acquire(&dir).map_err(std::io::Error::other)?;
        let db = dir.join("history.sqlite3");
        storage::init(&db).map_err(std::io::Error::other)?;
        app.manage(App {engine: Mutex::new(None), embedder:Mutex::new(None), operations: operations::Operations::default(), db, lab_verified:lab.is_some(), _instance:instance});
        Ok(())
    }).invoke_handler(tauri::generate_handler![physical_memory,scan_models,rank_sources,load_model,catalog_models,current_model,unload,cancel,chat,list_chats,save_chat,delete_chat,backup_history,get_chat,search_chats,estimate_memory,list_backups,import_backup,rename_chat,gpu_memory,estimate_hybrid_memory,export_chat_json,import_chat_json,memory_get,memory_backup_create,memory_backup_list,memory_backup_preview,memory_backup_restore,memory_save,memory_delete,memory_clear,memory_set_enabled,memory_set_suggestions,memory_suggestion_allowed,memory_lookup_diagnostic,memory_claim_diagnostic,memory_lookup_typed,memory_formal_assess,memory_search,memory_similar,memory_merge,memory_recent_usage,memory_set_intelligent,memory_extract,memory_review,memory_revise,memory_revisions,memory_delete_revision,memory_semantic_start,memory_semantic_stop,memory_semantic_status,memory_consolidation_candidates,memory_candidate_dismiss,memory_candidate_approve,memory_restore_revision,memory_review_neighbors])
    .run(context).expect("No se pudo iniciar MINI CHAT FULL");
}
