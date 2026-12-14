#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]
mod engine;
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
#[tauri::command]
async fn load_model(state: State<'_, App>, folder: String, path: String, profile: Profile, operation_id:String) -> Result<Ready,String> {
    let mut guard = state.engine.try_lock().map_err(|_| "Motor ocupado".to_string())?;
    profile.validate()?;
    let operation=state.operations.begin(&operation_id)?;
    // Complete non-loading validation first; never hold two engines at once.
    let flag=operation.flag.clone();let context=profile.context;
    let (model,sha256)=tokio::task::spawn_blocking(move || {
        let model=engine::selected(&folder,&path)?;
        gguf::admit(model.native_context,context)?;
        let sha256=engine::fingerprint(std::path::Path::new(&model.path),model.bytes,&flag)?;
        Ok::<_,String>((model,sha256))
    }).await.map_err(|e| e.to_string())??;
    let dir=Engine::prepare_runtime(&profile,&operation.flag).await?;
    if operation.flag.load(Ordering::SeqCst){return Err("Carga cancelada".into())}
    if let Some(mut old) = guard.take() { old.stop().await?; }
    let result = Engine::start(model.clone(), profile.clone(), sha256.clone(), dir, &operation.flag).await;
    let last=if operation.flag.load(Ordering::SeqCst){"cancelled"}else if result.is_ok(){"ready"}else{"start_failed"};
    let db=state.db.clone();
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
async fn chat(state: State<'_, App>, messages: Vec<Message>, max_tokens: u32, temperature: f32, on_event: Channel<ChatEvent>,operation_id:String,sampling:Option<sampling::Sampling>) -> Result<(),String> {
    let mut guard = state.engine.try_lock().map_err(|_| "Motor ocupado".to_string())?;
    let engine = guard.as_mut().ok_or("Carga primero un modelo")?;
    let operation=state.operations.begin(&operation_id)?;
    let result = engine.generate(messages, max_tokens, temperature, sampling.unwrap_or_default(), &operation.flag, on_event).await;
    if operation.flag.load(Ordering::SeqCst) || result.as_ref().is_err_and(|e| !e.recoverable()) {
        if let Some(mut failed) = guard.take() { failed.stop().await?; }
    }
    if operation.flag.load(Ordering::SeqCst){return Err("Operación cancelada; recarga el modelo".into())}
    result.map_err(engine::GenerationFailure::message)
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
    tauri::Builder::default().setup(|app| {
        let dir = app.path().app_local_data_dir()?;
        std::fs::create_dir_all(&dir)?;
        let instance=instance::acquire(&dir).map_err(std::io::Error::other)?;
        let db = dir.join("history.sqlite3");
        storage::init(&db).map_err(std::io::Error::other)?;
        app.manage(App {engine: Mutex::new(None), operations: operations::Operations::default(), db, _instance:instance});
        Ok(())
    }).invoke_handler(tauri::generate_handler![physical_memory,scan_models,load_model,catalog_models,current_model,unload,cancel,chat,list_chats,save_chat,delete_chat,backup_history,get_chat,search_chats,estimate_memory,list_backups,import_backup,rename_chat,gpu_memory,estimate_hybrid_memory,export_chat_json,import_chat_json])
    .run(tauri::generate_context!()).expect("No se pudo iniciar MINI CHAT FULL");
}
