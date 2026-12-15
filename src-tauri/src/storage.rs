//! Schema v1 compatibility: retain the existing JSON chat table.
//! Transactional append-only saves prevent stale snapshots from overwriting history.
use std::{path::Path,time::Duration};
use rusqlite::{Connection,OpenFlags,OptionalExtension,TransactionBehavior,params};
use serde::{Serialize,Deserialize};
use crate::engine::{Message,Model,Profile};
type R<T>=Result<T,String>;
fn err(e:impl std::fmt::Display)->String{e.to_string()}
#[derive(Serialize,Deserialize)]
pub struct Chat{pub id:String,pub title:String,pub messages:Vec<Message>}
fn require_patched_sqlite()->R<()>{
 if rusqlite::version_number()<3_054_000{return Err("SQLite embebido requiere versión 3.54.0 o superior".into())}Ok(())
}
fn connect(p:&Path,create:bool)->R<Connection>{
 require_patched_sqlite()?;
 let mut flags=OpenFlags::SQLITE_OPEN_READ_WRITE;
 if create{flags|=OpenFlags::SQLITE_OPEN_CREATE;}
 let c=Connection::open_with_flags(p,flags).map_err(err)?;
 c.busy_timeout(Duration::from_secs(3)).map_err(err)?;
 c.pragma_update(None,"trusted_schema","OFF").map_err(err)?;
 c.pragma_update(None,"synchronous","FULL").map_err(err)?;
 Ok(c)
}
fn version(c:&Connection)->R<i64>{c.pragma_query_value(None,"user_version",|r|r.get(0)).map_err(err)}
fn require_table(c:&Connection,name:&str)->R<()>{
 let kind:Option<String>=c.query_row("SELECT type FROM pragma_table_list WHERE schema='main' AND name=?1",[name],|r|r.get(0)).optional().map_err(err)?;
 if kind.as_deref()!=Some("table"){return Err("Objeto SQLite no es tabla ordinaria".into())}Ok(())
}
fn check_schema(c:&Connection)->R<()>{
 if version(c)?!=1{return Err("Esquema SQLite no compatible; no modificar".into())}
 require_table(c,"chats")?;
 c.prepare("SELECT id,title,body,updated FROM chats LIMIT 0").map_err(err)?;
 Ok(())
}
pub fn init(p:&Path)->R<()>{
 let mut c=connect(p,true)?;
 let tx=c.transaction_with_behavior(TransactionBehavior::Immediate).map_err(err)?;
 match version(&tx)?{
  0=>{
   let n:i64=tx.query_row("SELECT count(*) FROM sqlite_schema WHERE name NOT LIKE 'sqlite_%'",[],|r|r.get(0)).map_err(err)?;
   if n!=0{return Err("Base sin versión con objetos existentes; conservar para recuperación".into())}
   tx.execute_batch("CREATE TABLE chats(id TEXT PRIMARY KEY,title TEXT NOT NULL,body TEXT NOT NULL,updated INTEGER NOT NULL); PRAGMA user_version=1;").map_err(err)?;
  },
  1=>check_schema(&tx)?,
  _=>return Err("Esquema futuro o desconocido; no modificar".into())
 }
 // Additive separately versioned catalog: keep user_version=1 for chat/rollback readers.
 // Existing history databases and v1 backups remain readable; no live path is restored.
 tx.execute_batch("CREATE TABLE IF NOT EXISTS model_catalog_v1(id TEXT PRIMARY KEY,path TEXT NOT NULL UNIQUE,metadata TEXT NOT NULL,sha256 TEXT NOT NULL,profile TEXT NOT NULL,last_result TEXT NOT NULL,updated INTEGER NOT NULL);").map_err(err)?;
 check_catalog_schema(&tx)?;
 tx.commit().map_err(err)?;
 let mode:String=c.query_row("PRAGMA journal_mode=WAL",[],|r|r.get(0)).map_err(err)?;
 if !mode.eq_ignore_ascii_case("wal"){return Err("No se pudo activar WAL".into())}
 let check:String=c.query_row("PRAGMA quick_check(1)",[],|r|r.get(0)).map_err(err)?;
 if check!="ok"{return Err("SQLite no supera quick_check; conservar original".into())}
 Ok(())
}
const CATALOG_LIMIT:usize=256;
const CATALOG_RECORD_LIMIT:usize=64*1024;
fn check_catalog_schema(c:&Connection)->R<()>{
 check_schema(c)?;
 require_table(c,"model_catalog_v1")?;
 c.prepare("SELECT id,path,metadata,sha256,profile,last_result,updated FROM model_catalog_v1 LIMIT 0").map_err(err)?;
 Ok(())
}
#[derive(Serialize)]
pub struct CatalogEntry{pub id:String,pub model:Model,pub folder:String,pub sha256:String,pub profile:Profile,pub last_result:String,pub updated:i64}
fn catalog_validate(model:&Model,sha:&str,profile:&Profile,last:&str)->R<String>{
 profile.validate()?;
 crate::gguf::admit(model.native_context,profile.context)?;
 if model.path.len()>32768||model.name.trim().is_empty()||model.name.len()>4096||model.bytes==0||sha.len()!=64
    ||!sha.bytes().all(|b|b.is_ascii_digit()||(b'a'..=b'f').contains(&b))
    ||!matches!(last,"ready"|"start_failed"|"cancelled"){
  return Err("Referencia de modelo inválida".into())
 }
 let path=Path::new(&model.path);
 if !path.is_absolute()||!path.extension().and_then(|s|s.to_str()).is_some_and(|s|s.eq_ignore_ascii_case("gguf")){
  return Err("Ruta de catálogo inválida".into())
 }
 path.parent().and_then(Path::to_str).map(str::to_owned).ok_or("Carpeta de catálogo inválida".into())
}
/// Record only explicitly selected, fingerprinted candidates. A record is never permission to launch.
pub fn remember_model(p:&Path,model:&Model,sha:&str,profile:&Profile,last:&str)->R<()>{
 catalog_validate(model,sha,profile,last)?;
 let metadata=serde_json::to_string(model).map_err(err)?;
 let profile_json=serde_json::to_string(profile).map_err(err)?;
 if metadata.len()>CATALOG_RECORD_LIMIT||profile_json.len()>1024{return Err("Referencia demasiado grande".into())}
 let mut c=connect(p,false)?;
 let tx=c.transaction_with_behavior(TransactionBehavior::Immediate).map_err(err)?;
 check_catalog_schema(&tx)?;
 let known:Option<String>=tx.query_row("SELECT CASE WHEN typeof(id)='text' AND length(CAST(id AS BLOB))<=36 THEN id END FROM model_catalog_v1 WHERE path=?1",[&model.path],|r|r.get(0)).optional().map_err(err)?;
 let id=if let Some(id)=known{if !id_ok(&id){return Err("ID de catálogo inválido".into())}id}else{
  let count:i64=tx.query_row("SELECT count(*) FROM model_catalog_v1",[],|r|r.get(0)).map_err(err)?;
  if count>=CATALOG_LIMIT as i64{return Err("Catálogo lleno; referencia no guardada".into())}
  uuid::Uuid::new_v4().to_string()
 };
 tx.execute("INSERT INTO model_catalog_v1(id,path,metadata,sha256,profile,last_result,updated) VALUES(?1,?2,?3,?4,?5,?6,unixepoch()) ON CONFLICT(path) DO UPDATE SET metadata=excluded.metadata,sha256=excluded.sha256,profile=excluded.profile,last_result=excluded.last_result,updated=excluded.updated",
  params![id,&model.path,metadata,sha,profile_json,last]).map_err(err)?;
 tx.commit().map_err(err)
}
/// The read-only catalog contains historical observations, not current file validity.
pub fn model_catalog(p:&Path)->R<Vec<CatalogEntry>>{
 let c=connect(p,false)?;check_catalog_schema(&c)?;
 let mut stmt=c.prepare("SELECT CASE WHEN typeof(id)='text' AND length(CAST(id AS BLOB))<=36 THEN id END,CASE WHEN typeof(path)='text' AND length(CAST(path AS BLOB))<=32768 THEN path END,CASE WHEN typeof(metadata)='text' AND length(CAST(metadata AS BLOB))<=65536 THEN metadata END,CASE WHEN typeof(sha256)='text' AND length(CAST(sha256 AS BLOB))<=64 THEN sha256 END,CASE WHEN typeof(profile)='text' AND length(CAST(profile AS BLOB))<=1024 THEN profile END,CASE WHEN typeof(last_result)='text' AND length(CAST(last_result AS BLOB))<=32 THEN last_result END,updated FROM model_catalog_v1 ORDER BY updated DESC,id LIMIT 256").map_err(err)?;
 let mut rows=stmt.query([]).map_err(err)?;
 let mut result=Vec::new();
 while let Some(row)=rows.next().map_err(err)?{
  let id:String=row.get(0).map_err(err)?;let path:String=row.get(1).map_err(err)?;
  let raw:String=row.get(2).map_err(err)?;let sha256:String=row.get(3).map_err(err)?;
  let config:String=row.get(4).map_err(err)?;let last_result:String=row.get(5).map_err(err)?;
  let updated:i64=row.get(6).map_err(err)?;
  if !id_ok(&id)||raw.len()>CATALOG_RECORD_LIMIT||config.len()>1024{return Err("Registro de catálogo inválido".into())}
  let model:Model=serde_json::from_str(&raw).map_err(err)?;
  let profile:Profile=serde_json::from_str(&config).map_err(err)?;
  if path!=model.path{return Err("Ruta de catálogo inconsistente".into())}
  let folder=catalog_validate(&model,&sha256,&profile,&last_result)?;
  result.push(CatalogEntry{id,model,folder,sha256,profile,last_result,updated});
 }
 Ok(result)
}
fn id_ok(id:&str)->bool{uuid::Uuid::parse_str(id).is_ok_and(|u|u.to_string()==id)}
fn same(a:&Message,b:&Message)->bool{a.role==b.role&&a.content==b.content}
fn validate(x:&Chat)->R<()>{
 if !id_ok(&x.id)||x.title.trim().is_empty()||x.title.len()>512||x.messages.is_empty()||x.messages.len()>256{return Err("Conversación inválida".into())}
 let mut expected="user";
 for(i,m)in x.messages.iter().enumerate(){
  if m.content.trim().is_empty(){return Err("Mensaje vacío".into())}
  if i==0&&m.role=="system"{continue}
  if m.role!=expected{return Err("Orden de turnos inválido".into())}
  expected=if expected=="user"{"assistant"}else{"user"};
 }
 if x.messages.last().is_some_and(|m|m.role=="system"){return Err("Conversación sin turno".into())}
 Ok(())
}
fn decode_chat(id:String,title:String,body:String)->R<Chat>{
 if body.len()>1024*1024{return Err("Conversación supera límite".into())}
 let chat=Chat{id,title,messages:serde_json::from_str(&body).map_err(err)?};
 validate(&chat)?;Ok(chat)
}
pub fn save(p:&Path,x:Chat)->R<()>{
 validate(&x)?;
 let body=serde_json::to_string(&x.messages).map_err(err)?;
 if body.len()>1024*1024{return Err("Conversación supera 1 MiB".into())}
 let mut c=connect(p,false)?;let tx=c.transaction_with_behavior(TransactionBehavior::Immediate).map_err(err)?;
 check_schema(&tx)?;
 let old:Option<String>=tx.query_row("SELECT CASE WHEN typeof(body)='text' AND length(CAST(body AS BLOB))<=1048576 THEN body END FROM chats WHERE id=?1",[&x.id],|r|r.get(0)).optional().map_err(err)?;
 if let Some(old)=old{
  let prev:Vec<Message>=serde_json::from_str(&old).map_err(err)?;
  validate(&Chat{id:x.id.clone(),title:x.title.clone(),messages:prev.clone()})?;
  if prev.len()>x.messages.len()||!prev.iter().zip(&x.messages).all(|(a,b)|same(a,b)){return Err("Historial cambió: vuelve a abrirlo; no se sobrescribió".into())}
  if prev.len()==x.messages.len(){tx.commit().map_err(err)?;return Ok(())}
  tx.execute("UPDATE chats SET body=?2,updated=unixepoch() WHERE id=?1",params![x.id,body]).map_err(err)?;
 }else{
  tx.execute("INSERT INTO chats(id,title,body,updated) VALUES(?1,?2,?3,unixepoch())",params![x.id,x.title,body]).map_err(err)?;
 }
 tx.commit().map_err(err)
}
pub fn list(p:&Path)->R<Vec<Chat>>{
 let c=connect(p,false)?;check_schema(&c)?;
 let mut q=c.prepare("SELECT CASE WHEN typeof(id)='text' AND length(CAST(id AS BLOB))<=36 THEN id END,CASE WHEN typeof(title)='text' AND length(CAST(title AS BLOB))<=512 THEN title END,CASE WHEN typeof(body)='text' AND length(CAST(body AS BLOB))<=1048576 THEN body END FROM chats ORDER BY updated DESC,id LIMIT 100").map_err(err)?;
 let rows=q.query_map([],|r|Ok((r.get::<_,String>(0)?,r.get::<_,String>(1)?,r.get::<_,String>(2)?))).map_err(err)?;
 let mut out=Vec::new();for row in rows{let(id,title,body)=row.map_err(err)?;out.push(decode_chat(id,title,body)?);}Ok(out)
}
#[derive(Serialize)]
pub struct Summary{pub id:String,pub title:String}
pub fn summaries(p:&Path,query:&str,offset:u32)->R<Vec<Summary>>{
 if query.len()>512||offset>1_000_000{return Err("Consulta fuera de límites".into())}
 let c=connect(p,false)?;check_schema(&c)?;
 let mut q=c.prepare("SELECT CASE WHEN typeof(id)='text' AND length(CAST(id AS BLOB))<=36 THEN id END,CASE WHEN typeof(title)='text' AND length(CAST(title AS BLOB))<=512 THEN title END FROM chats WHERE instr(lower(title),lower(?1))>0 OR instr(lower(body),lower(?1))>0 ORDER BY updated DESC,id LIMIT 50 OFFSET ?2").map_err(err)?;
 let rows=q.query_map(params![query,offset],|r|Ok(Summary{id:r.get(0)?,title:r.get(1)?})).map_err(err)?;
 let mut out=Vec::new();for row in rows{let row=row.map_err(err)?;if !id_ok(&row.id)||row.title.trim().is_empty(){return Err("Referencia de conversación inválida".into())}out.push(row);}Ok(out)
}
pub fn get(p:&Path,id:&str)->R<Chat>{
 if !id_ok(id){return Err("ID inválido".into())}
 let c=connect(p,false)?;check_schema(&c)?;
 let(title,body):(String,String)=c.query_row("SELECT CASE WHEN typeof(title)='text' AND length(CAST(title AS BLOB))<=512 THEN title END,CASE WHEN typeof(body)='text' AND length(CAST(body AS BLOB))<=1048576 THEN body END FROM chats WHERE id=?1",[id],|r|Ok((r.get(0)?,r.get(1)?))).map_err(err)?;
 decode_chat(id.into(),title,body)
}
// Portable conversation interchange, independent of the database schema.
const INTERCHANGE_LIMIT:usize=2*1024*1024;
#[derive(Serialize,Deserialize)]
#[serde(deny_unknown_fields)]
struct PortableMessage{role:String,content:String}
#[derive(Serialize,Deserialize)]
#[serde(deny_unknown_fields)]
struct PortableChat{version:u32,id:String,title:String,messages:Vec<PortableMessage>}
pub fn export_json(p:&Path,id:&str)->R<String>{
 let chat=get(p,id)?;validate(&chat)?;
 let portable=PortableChat{version:1,id:chat.id,title:chat.title,messages:chat.messages.into_iter().map(|m|PortableMessage{role:m.role,content:m.content}).collect()};
 let raw=serde_json::to_string(&portable).map_err(err)?;
 if raw.len()>INTERCHANGE_LIMIT{return Err("Exportación supera límite".into())}Ok(raw)
}
pub fn import_json(p:&Path,raw:&str)->R<Chat>{
 if raw.len()>INTERCHANGE_LIMIT{return Err("Importación supera límite".into())}
 let portable:PortableChat=serde_json::from_str(raw).map_err(|_|"JSON de conversación inválido")?;
 if portable.version!=1||!id_ok(&portable.id){return Err("Versión o ID de origen no admitido".into())}
 let chat=Chat{id:uuid::Uuid::new_v4().to_string(),title:portable.title,messages:portable.messages.into_iter().map(|m|Message{role:m.role,content:m.content}).collect()};
 validate(&chat)?;
 let body=serde_json::to_string(&chat.messages).map_err(err)?;
 if body.len()>1024*1024{return Err("Conversación supera 1 MiB".into())}
 let mut c=connect(p,false)?;
 let tx=c.transaction_with_behavior(TransactionBehavior::Immediate).map_err(err)?;
 check_schema(&tx)?;
 tx.execute("INSERT INTO chats(id,title,body,updated) VALUES(?1,?2,?3,unixepoch())",params![&chat.id,&chat.title,body]).map_err(err)?;
 tx.commit().map_err(err)?;Ok(chat)
}
pub fn backup(p:&Path)->R<String>{
 use std::{fs::{self,OpenOptions},time::Instant};
 let src=connect(p,false)?;check_schema(&src)?;
 let root=p.parent().ok_or("Ruta de datos inválida")?.join("backups");
 fs::create_dir_all(&root).map_err(err)?;
 let target=root.join(format!("history-{}.sqlite3",uuid::Uuid::new_v4()));
 let reservation=OpenOptions::new().write(true).create_new(true).open(&target).map_err(err)?;drop(reservation);
 let result=(||->R<String>{
  let mut dst=Connection::open_with_flags(&target,OpenFlags::SQLITE_OPEN_READ_WRITE).map_err(err)?;
  {
   let b=rusqlite::backup::Backup::new(&src,&mut dst).map_err(err)?;
   let deadline=Instant::now()+Duration::from_secs(30);
   loop{
    if matches!(b.step(128).map_err(err)?,rusqlite::backup::StepResult::Done){break}
    if Instant::now()>=deadline{return Err("Backup excede tiempo permitido".into())}
    std::thread::sleep(Duration::from_millis(10));
   }
  }
  check_schema(&dst)?;
  let check:String=dst.query_row("PRAGMA integrity_check(1)",[],|r|r.get(0)).map_err(err)?;
  if check!="ok"{return Err("Copia no íntegra".into())}
  let mode:String=dst.query_row("PRAGMA journal_mode=DELETE",[],|r|r.get(0)).map_err(err)?;
  if mode!="delete"{return Err("Copia no autocontenida".into())}
  drop(dst);
  OpenOptions::new().write(true).open(&target).map_err(err)?.sync_all().map_err(err)?;
  Ok(target.to_string_lossy().into_owned())
 })();
 if result.is_err(){let _=fs::remove_file(&target);}
 result
}
// Import validated backup rows as new chats. Never replace the active database.
pub fn import_backup(p:&Path,name:&str)->R<usize>{
 require_patched_sqlite()?;
 let id=name.strip_prefix("history-").and_then(|n|n.strip_suffix(".sqlite3")).ok_or("Nombre de respaldo inválido")?;
 if !id_ok(id){return Err("Nombre de respaldo inválido".into())}
 let source=p.parent().ok_or("Ruta de datos inválida")?.join("backups").join(name);
 let meta=std::fs::symlink_metadata(&source).map_err(err)?;
 if !meta.is_file()||meta.file_type().is_symlink()||meta.len()>256*1024*1024{return Err("Respaldo no regular o demasiado grande".into())}
 #[cfg(windows)]{use std::os::windows::fs::MetadataExt;if meta.file_attributes()&0x400!=0{return Err("Respaldo es un enlace".into())}}
 let c=Connection::open_with_flags(&source,OpenFlags::SQLITE_OPEN_READ_ONLY).map_err(err)?;
 c.busy_timeout(Duration::from_secs(3)).map_err(err)?;
 c.pragma_update(None,"trusted_schema","OFF").map_err(err)?;
 check_schema(&c)?;
 let check:String=c.query_row("PRAGMA integrity_check(1)",[],|r|r.get(0)).map_err(err)?;
 if check!="ok"{return Err("Respaldo dañado".into())}
 let mut q=c.prepare("SELECT CASE WHEN typeof(id)='text' AND length(CAST(id AS BLOB))<=36 THEN id END,CASE WHEN typeof(title)='text' AND length(CAST(title AS BLOB))<=512 THEN title END,CASE WHEN typeof(body)='text' AND length(CAST(body AS BLOB))<=1048576 THEN body END FROM chats ORDER BY id LIMIT 10001").map_err(err)?;
 let mut rows=q.query([]).map_err(err)?;
 let mut dst=connect(p,false)?;
 let tx=dst.transaction_with_behavior(TransactionBehavior::Immediate).map_err(err)?;
 check_schema(&tx)?;
 let mut count=0usize;let mut bytes=0usize;
 while let Some(r)=rows.next().map_err(err)?{
  count+=1;if count>10000{return Err("Demasiadas conversaciones en respaldo".into())}
  let old_id:String=r.get(0).map_err(err)?;let title:String=r.get(1).map_err(err)?;let body:String=r.get(2).map_err(err)?;
  bytes=bytes.checked_add(body.len()).ok_or("Respaldo demasiado grande")?;
  if body.len()>1024*1024||bytes>128*1024*1024{return Err("Contenido excede límites".into())}
  let messages:Vec<Message>=serde_json::from_str(&body).map_err(err)?;
  validate(&Chat{id:old_id,title:title.clone(),messages:messages.clone()})?;
  let new_id=uuid::Uuid::new_v4().to_string();
  tx.execute("INSERT INTO chats(id,title,body,updated) VALUES(?1,?2,?3,unixepoch())",params![new_id,title,serde_json::to_string(&messages).map_err(err)?]).map_err(err)?;
 }
 tx.commit().map_err(err)?;Ok(count)
}
pub fn backup_names(p:&Path)->R<Vec<String>>{
 let root=p.parent().ok_or("Ruta de datos inválida")?.join("backups");
 if !root.exists(){return Ok(Vec::new())}
 let mut out=Vec::new();
 for item in std::fs::read_dir(root).map_err(err)?.take(10000){
  let item=item.map_err(err)?;let name=item.file_name().to_string_lossy().into_owned();
  if item.file_type().map_err(err)?.is_file()&&name.strip_prefix("history-").and_then(|n|n.strip_suffix(".sqlite3")).is_some_and(id_ok){out.push(name)}
 }
 out.sort();Ok(out)
}
pub fn rename(p:&Path,id:&str,title:&str)->R<()>{
 if !id_ok(id)||title.trim().is_empty()||title.len()>512{return Err("Título o ID inválido".into())}
 let c=connect(p,false)?;check_schema(&c)?;
 if c.execute("UPDATE chats SET title=?2,updated=unixepoch() WHERE id=?1",params![id,title]).map_err(err)?!=1{return Err("Conversación no encontrada".into())}Ok(())
}
pub fn delete(p:&Path,id:&str)->R<()>{
 if !id_ok(id){return Err("ID inválido".into())}
 let c=connect(p,false)?;check_schema(&c)?;
 c.execute("DELETE FROM chats WHERE id=?1",params![id]).map_err(err)?;Ok(())
}
#[cfg(test)]
mod tests{
 use super::*;
 struct Fixture(std::path::PathBuf);
 impl Fixture{fn new()->Self{let d=std::env::temp_dir().join(format!("mini-db-{}",uuid::Uuid::new_v4()));std::fs::create_dir(&d).unwrap();Self(d)} fn db(&self)->std::path::PathBuf{self.0.join("history.sqlite3")}}
 impl Drop for Fixture{fn drop(&mut self){let _=std::fs::remove_dir_all(&self.0);}}
 fn chat(id:&str,turns:&[(&str,&str)])->Chat{Chat{id:id.into(),title:"Hola".into(),messages:turns.iter().map(|(r,c)|Message{role:(*r).into(),content:(*c).into()}).collect()}}
 fn catalog_model(p:&Path)->Model{Model{path:p.join("demo.gguf").to_str().unwrap().into(),name:"demo.gguf".into(),bytes:100,architecture:Some("llama".into()),declared_license:None,native_context:Some(8192),file_type:Some(15),metadata_status:"inspected".into(),block_count:Some(2),embedding_length:Some(128),attention_heads:Some(2),kv_heads:Some(1),key_length:None,value_length:None,tensor_layout_status:None,stored_tensor_bytes:None,stored_block_bytes:Vec::new(),stored_nonblock_bytes:None}}
 #[test]fn persistent_catalog_reuses_reference_preserves_history(){
  let f=Fixture::new();let p=f.db();init(&p).unwrap();
  let id=uuid::Uuid::new_v4().to_string();save(&p,chat(&id,&[("user","original")])).unwrap();
  let model=catalog_model(&f.0);let profile=Profile{context:8192,gpu:false,layers:0,quant_kv:false};
  remember_model(&p,&model,&"a".repeat(64),&profile,"ready").unwrap();
  let first=model_catalog(&p).unwrap();assert_eq!(first.len(),1);
  let reference=first[0].id.clone();assert_eq!(first[0].sha256,"a".repeat(64));
  init(&p).unwrap();remember_model(&p,&model,&"b".repeat(64),&profile,"start_failed").unwrap();
  let entries=model_catalog(&p).unwrap();assert_eq!(entries.len(),1);assert_eq!(entries[0].id,reference);
  assert_eq!(entries[0].last_result,"start_failed");assert_eq!(entries[0].sha256,"b".repeat(64));
  assert_eq!(get(&p,&id).unwrap().messages[0].content,"original");
  assert_eq!(version(&Connection::open(&p).unwrap()).unwrap(),1);
  assert_eq!(model_catalog(Path::new(&backup(&p).unwrap())).unwrap().len(),1);
 }
 #[test]fn legacy_backup_without_catalog_still_imports(){
  let f=Fixture::new();let p=f.db();init(&p).unwrap();
  let root=f.0.join("backups");std::fs::create_dir(&root).unwrap();
  let name=format!("history-{}.sqlite3",uuid::Uuid::new_v4());let c=Connection::open(root.join(&name)).unwrap();
  c.execute_batch("CREATE TABLE chats(id TEXT PRIMARY KEY,title TEXT NOT NULL,body TEXT NOT NULL,updated INTEGER NOT NULL); PRAGMA user_version=1;").unwrap();
  let id=uuid::Uuid::new_v4().to_string();
  c.execute(r#"INSERT INTO chats VALUES(?1,'old','[{"role":"user","content":"hello"}]',1)"#,[&id]).unwrap();drop(c);
  assert_eq!(import_backup(&p,&name).unwrap(),1);
  assert_eq!(list(&p).unwrap()[0].messages[0].content,"hello");
  assert!(model_catalog(&p).unwrap().is_empty());
 }
 #[test]fn catalog_rejects_invalid_reference(){
  let f=Fixture::new();let p=f.db();init(&p).unwrap();
  let model=catalog_model(&f.0);let profile=Profile{context:8192,gpu:false,layers:0,quant_kv:false};
  assert!(remember_model(&p,&model,"bad",&profile,"ready").is_err());
  assert!(remember_model(&p,&model,&"f".repeat(64),&profile,"unknown").is_err());
  assert!(model_catalog(&p).unwrap().is_empty());
 }
 #[test]fn patched_sqlite_runtime(){assert!(require_patched_sqlite().is_ok());assert!(rusqlite::version_number()>=3_054_000);}
 #[test]fn roundtrip_and_retry(){let f=Fixture::new();let p=f.db();init(&p).unwrap();let id=uuid::Uuid::new_v4().to_string();
 save(&p,chat(&id,&[("user","á")])).unwrap();save(&p,chat(&id,&[("user","á")])).unwrap();
 assert_eq!(list(&p).unwrap()[0].messages.len(),1);
 save(&p,chat(&id,&[("user","á"),("assistant","sí")])).unwrap();init(&p).unwrap();
 assert_eq!(list(&p).unwrap()[0].messages[1].content,"sí");delete(&p,&id).unwrap();assert!(list(&p).unwrap().is_empty());}
 #[test]fn stale_snapshot_rejected(){let f=Fixture::new();let p=f.db();init(&p).unwrap();let id=uuid::Uuid::new_v4().to_string();save(&p,chat(&id,&[("user","a"),("assistant","b")])).unwrap();
 assert!(save(&p,chat(&id,&[("user","a")])).is_err());assert!(save(&p,chat(&id,&[("user","a"),("assistant","c")])).is_err());assert_eq!(list(&p).unwrap()[0].messages[1].content,"b");}
 #[test]fn future_schema_preserved(){let f=Fixture::new();let p=f.db();let c=Connection::open(&p).unwrap();c.execute_batch("PRAGMA user_version=9; CREATE TABLE future(x);").unwrap();drop(c);assert!(init(&p).is_err());assert_eq!(version(&Connection::open(&p).unwrap()).unwrap(),9);}
 #[test]fn unversioned_data_preserved(){let f=Fixture::new();let p=f.db();Connection::open(&p).unwrap().execute_batch("CREATE TABLE old(x);").unwrap();assert!(init(&p).is_err());assert_eq!(version(&Connection::open(&p).unwrap()).unwrap(),0);}
 #[test]fn legacy_v1_preserved(){let f=Fixture::new();let p=f.db();let c=Connection::open(&p).unwrap();c.execute_batch("CREATE TABLE chats(id TEXT PRIMARY KEY,title TEXT NOT NULL,body TEXT NOT NULL,updated INTEGER NOT NULL); PRAGMA user_version=1;").unwrap();let id=uuid::Uuid::new_v4().to_string();c.execute("INSERT INTO chats VALUES(?1,'old','[{\"role\":\"user\",\"content\":\"hello\"}]',1)",[&id]).unwrap();drop(c);init(&p).unwrap();assert_eq!(list(&p).unwrap()[0].messages[0].content,"hello");}
 #[test]fn rejects_invalid_turns(){let f=Fixture::new();let p=f.db();init(&p).unwrap();let id=uuid::Uuid::new_v4().to_string();assert!(save(&p,chat(&id,&[("user","a"),("user","b")])).is_err());assert!(list(&p).unwrap().is_empty());}
 #[test]fn backup_is_independent(){let f=Fixture::new();let p=f.db();init(&p).unwrap();let id=uuid::Uuid::new_v4().to_string();save(&p,chat(&id,&[("user","a")])).unwrap();let b=backup(&p).unwrap();save(&p,chat(&id,&[("user","a"),("assistant","b")])).unwrap();assert_eq!(get(Path::new(&b),&id).unwrap().messages.len(),1);assert_eq!(get(&p,&id).unwrap().messages.len(),2);assert_ne!(b,backup(&p).unwrap());}
 #[test]fn summaries_paginate_and_search(){let f=Fixture::new();let p=f.db();init(&p).unwrap();let id=uuid::Uuid::new_v4().to_string();save(&p,chat(&id,&[("user","needle")])).unwrap();assert_eq!(summaries(&p,"needle",0).unwrap()[0].id,id);assert!(summaries(&p,"needle",50).unwrap().is_empty());assert!(summaries(&p,"missing",0).unwrap().is_empty());assert!(summaries(&p,"",1_000_001).is_err());}
 #[test]fn import_preserves_existing(){let f=Fixture::new();let p=f.db();init(&p).unwrap();let id=uuid::Uuid::new_v4().to_string();save(&p,chat(&id,&[("user","a")])).unwrap();backup(&p).unwrap();save(&p,chat(&id,&[("user","a"),("assistant","b")])).unwrap();let names=backup_names(&p).unwrap();assert_eq!(import_backup(&p,&names[0]).unwrap(),1);assert_eq!(list(&p).unwrap().len(),2);assert_eq!(get(&p,&id).unwrap().messages.len(),2);}
 #[test]fn import_invalid_row_rolls_back(){let f=Fixture::new();let p=f.db();init(&p).unwrap();let id=uuid::Uuid::new_v4().to_string();save(&p,chat(&id,&[("user","a")])).unwrap();let b=backup(&p).unwrap();let c=Connection::open(&b).unwrap();c.execute("INSERT INTO chats VALUES('zz-invalid','bad','[]',1)",[]).unwrap();drop(c);assert!(import_backup(&p,Path::new(&b).file_name().unwrap().to_str().unwrap()).is_err());assert_eq!(list(&p).unwrap().len(),1);}
 #[test]fn import_rejects_path(){let f=Fixture::new();let p=f.db();init(&p).unwrap();assert!(import_backup(&p,"../history.sqlite3").is_err());}
 #[test]fn rename_preserves_body(){let f=Fixture::new();let p=f.db();init(&p).unwrap();let id=uuid::Uuid::new_v4().to_string();save(&p,chat(&id,&[("user","a")])).unwrap();rename(&p,&id,"Nuevo").unwrap();let row=get(&p,&id).unwrap();assert_eq!(row.title,"Nuevo");assert_eq!(row.messages[0].content,"a");assert!(rename(&p,&id,"").is_err());}
 #[test]fn portable_roundtrip_preserves_original(){let f=Fixture::new();let p=f.db();init(&p).unwrap();let id=uuid::Uuid::new_v4().to_string();save(&p,chat(&id,&[("user","á"),("assistant","sí")])).unwrap();let raw=export_json(&p,&id).unwrap();let imported=import_json(&p,&raw).unwrap();assert_ne!(id,imported.id);assert_eq!(imported.messages[1].content,"sí");assert_eq!(get(&p,&id).unwrap().messages[0].content,"á");assert_eq!(list(&p).unwrap().len(),2);}
 #[test]fn portable_rejects_invalid_without_writes(){let f=Fixture::new();let p=f.db();init(&p).unwrap();let id=uuid::Uuid::new_v4().to_string();
 let valid=serde_json::json!({"version":1,"id":id,"title":"T","messages":[{"role":"user","content":"a"}]});
 for (key,value) in [("version",serde_json::json!(2)),("id",serde_json::json!("bad")),("title",serde_json::json!(" ")),("messages",serde_json::json!([{"role":"assistant","content":"a"}])),("unexpected",serde_json::json!(true))]{let mut v=valid.clone();v[key]=value;assert!(import_json(&p,&v.to_string()).is_err());}
 assert!(import_json(&p,&"x".repeat(INTERCHANGE_LIMIT+1)).is_err());assert!(list(&p).unwrap().is_empty());}
 #[test]fn portable_duplicate_fields_rejected(){let f=Fixture::new();let p=f.db();init(&p).unwrap();let id=uuid::Uuid::new_v4().to_string();let raw=format!(r#"{{"version":1,"version":1,"id":"{id}","title":"T","messages":[{{"role":"user","content":"a"}}]}}"#);assert!(import_json(&p,&raw).is_err());assert!(list(&p).unwrap().is_empty());}
 #[test]fn stale_append_cannot_undo_rename(){
  let f=Fixture::new();let p=f.db();init(&p).unwrap();let id=uuid::Uuid::new_v4().to_string();
  save(&p,chat(&id,&[("user","a")])).unwrap();rename(&p,&id,"Nuevo").unwrap();
  save(&p,chat(&id,&[("user","a"),("assistant","b")])).unwrap();
  let row=get(&p,&id).unwrap();assert_eq!(row.title,"Nuevo");assert_eq!(row.messages.len(),2);
 }
 #[test]fn corrupt_rows_rejected_before_materialization(){
  let f=Fixture::new();let p=f.db();init(&p).unwrap();let id=uuid::Uuid::new_v4().to_string();
  save(&p,chat(&id,&[("user","a")])).unwrap();let c=Connection::open(&p).unwrap();
  c.execute("UPDATE chats SET title=?1 WHERE id=?2",params!["á".repeat(257),id]).unwrap();
  assert!(get(&p,&id).is_err());assert!(summaries(&p,"",0).is_err());
  c.execute("UPDATE chats SET title='OK',body=?1 WHERE id=?2",params!["x".repeat(1024*1024+1),id]).unwrap();
  assert!(get(&p,&id).is_err());assert!(list(&p).is_err());assert!(save(&p,chat(&id,&[("user","a")])).is_err());
  c.execute("UPDATE chats SET body='[]' WHERE id=?1",[&id]).unwrap();
  assert!(get(&p,&id).is_err());assert!(list(&p).is_err());assert!(save(&p,chat(&id,&[("user","a")])).is_err());
 }
 #[test]fn view_cannot_impersonate_chat_table(){
  let f=Fixture::new();let p=f.db();let c=Connection::open(&p).unwrap();
  c.execute_batch("CREATE TABLE original(id,title,body,updated); CREATE VIEW chats AS SELECT * FROM original; PRAGMA user_version=1;").unwrap();
  assert!(check_schema(&c).is_err());assert!(init(&p).is_err());
  assert_eq!(c.query_row("SELECT count(*) FROM sqlite_schema WHERE name='model_catalog_v1'",[],|r|r.get::<_,i64>(0)).unwrap(),0);
 }
 #[test]fn missing_database_not_recreated(){let f=Fixture::new();let p=f.db();assert!(list(&p).is_err());assert!(!p.exists());}
}
