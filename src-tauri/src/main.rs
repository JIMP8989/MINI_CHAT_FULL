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
use engine::{Engine, Model, Profile, Message, ChatEvent, Ready};
use std::{path::PathBuf, sync::atomic::Ordering};
use tauri::{Manager, State, ipc::Channel};
use tokio::sync::Mutex;
struct App { engine: Mutex<Option<Engine>>, operations: operations::Operations, db: PathBuf, _instance: std::fs::File }
#[tauri::command]
fn physical_memory()->Result<resources::MemoryReading,String>{resources::capture()}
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
        gguf::admit(model.native_context,context)?;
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
    let lookup=db.clone();
    let candidates=tokio::task::spawn_blocking(move||long_memory::retrieve(&lookup,&query)).await.map_err(|e|e.to_string())??;
    let result = engine.generate(messages, max_tokens, temperature, sampling.unwrap_or_default(), candidates, &operation.flag, on_event).await;
    if operation.flag.load(Ordering::SeqCst) || result.as_ref().is_err_and(|e| !e.recoverable()) {
        if let Some(mut failed) = guard.take() { failed.stop().await?; }
    }
    if operation.flag.load(Ordering::SeqCst){return Err("Operación cancelada; recarga el modelo".into())}
    let selected=result.map_err(|e|e.message())?;
    // Record IDs only, after terminal success. An audit-write error must not discard a completed answer.
    let turn=uuid::Uuid::parse_str(&operation_id).map_err(|_|"ID inválido")?.to_string();
    match tokio::task::spawn_blocking(move||long_memory::log_usage(&db,&turn,&selected,chat_id.as_deref(),turn_index)).await{
        Ok(Ok(()))=>Ok(None),
        _=>Ok(Some("Respuesta completada; no se confirmó el registro de recuerdos usados.".into()))
    }
}
// Mutations cannot race an active inference. A returned snapshot is committed SQLite state.
#[tauri::command]
async fn memory_get(state:State<'_,App>)->Result<long_memory::Snapshot,String>{
    let db=long_memory::path(&state.db);
    tokio::task::spawn_blocking(move||long_memory::get(&db)).await.map_err(|e|e.to_string())?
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
    let db=long_memory::path(&state.db);
    tokio::task::spawn_blocking(move||long_memory::clear(&db)).await.map_err(|e|e.to_string())?
}
#[tauri::command]
async fn memory_set_enabled(state:State<'_,App>,enabled:bool)->Result<long_memory::Snapshot,String>{
    let _guard=state.engine.try_lock().map_err(|_|"Motor ocupado".to_string())?;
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
async fn memory_search(state:State<'_,App>,query:String,category:Option<String>)->Result<Vec<long_memory::Note>,String>{
    let db=long_memory::path(&state.db);
    tokio::task::spawn_blocking(move||long_memory::search(&db,&query,category.as_deref())).await.map_err(|e|e.to_string())?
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
        app.manage(App {engine: Mutex::new(None), operations: operations::Operations::default(), db, _instance:instance});
        Ok(())
    }).invoke_handler(tauri::generate_handler![physical_memory,scan_models,load_model,catalog_models,current_model,unload,cancel,chat,list_chats,save_chat,delete_chat,backup_history,get_chat,search_chats,estimate_memory,list_backups,import_backup,rename_chat,gpu_memory,estimate_hybrid_memory,export_chat_json,import_chat_json,memory_get,memory_save,memory_delete,memory_clear,memory_set_enabled,memory_set_suggestions,memory_search,memory_similar,memory_merge,memory_recent_usage])
    .run(context).expect("No se pudo iniciar MINI CHAT FULL");
}
