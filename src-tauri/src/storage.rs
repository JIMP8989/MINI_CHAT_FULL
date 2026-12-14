//! Schema v1 compatibility: retain the existing JSON chat table.
//! Transactional append-only saves prevent stale snapshots from overwriting history.
use std::{path::Path,time::Duration};
use rusqlite::{Connection,OpenFlags,OptionalExtension,TransactionBehavior,params};
use serde::{Serialize,Deserialize};
use crate::engine::Message;
type R<T>=Result<T,String>;
fn err(e:impl std::fmt::Display)->String{e.to_string()}
#[derive(Serialize,Deserialize)]
pub struct Chat{pub id:String,pub title:String,pub messages:Vec<Message>}
fn connect(p:&Path,create:bool)->R<Connection>{
 let mut flags=OpenFlags::SQLITE_OPEN_READ_WRITE;
 if create{flags|=OpenFlags::SQLITE_OPEN_CREATE;}
 let c=Connection::open_with_flags(p,flags).map_err(err)?;
 c.busy_timeout(Duration::from_secs(3)).map_err(err)?;
 c.pragma_update(None,"synchronous","FULL").map_err(err)?;
 Ok(c)
}
fn version(c:&Connection)->R<i64>{c.pragma_query_value(None,"user_version",|r|r.get(0)).map_err(err)}
fn check_schema(c:&Connection)->R<()>{
 if version(c)?!=1{return Err("Esquema SQLite no compatible; no modificar".into())}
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
 tx.commit().map_err(err)?;
 let mode:String=c.query_row("PRAGMA journal_mode=WAL",[],|r|r.get(0)).map_err(err)?;
 if !mode.eq_ignore_ascii_case("wal"){return Err("No se pudo activar WAL".into())}
 let check:String=c.query_row("PRAGMA quick_check(1)",[],|r|r.get(0)).map_err(err)?;
 if check!="ok"{return Err("SQLite no supera quick_check; conservar original".into())}
 Ok(())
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
pub fn save(p:&Path,x:Chat)->R<()>{
 validate(&x)?;
 let body=serde_json::to_string(&x.messages).map_err(err)?;
 if body.len()>1024*1024{return Err("Conversación supera 1 MiB".into())}
 let mut c=connect(p,false)?;let tx=c.transaction_with_behavior(TransactionBehavior::Immediate).map_err(err)?;
 check_schema(&tx)?;
 let old:Option<String>=tx.query_row("SELECT body FROM chats WHERE id=?1",[&x.id],|r|r.get(0)).optional().map_err(err)?;
 if let Some(old)=old{
  let prev:Vec<Message>=serde_json::from_str(&old).map_err(err)?;
  if prev.len()>x.messages.len()||!prev.iter().zip(&x.messages).all(|(a,b)|same(a,b)){return Err("Historial cambió: vuelve a abrirlo; no se sobrescribió".into())}
  if prev.len()==x.messages.len(){tx.commit().map_err(err)?;return Ok(())}
  tx.execute("UPDATE chats SET title=?2,body=?3,updated=unixepoch() WHERE id=?1",params![x.id,x.title,body]).map_err(err)?;
 }else{
  tx.execute("INSERT INTO chats(id,title,body,updated) VALUES(?1,?2,?3,unixepoch())",params![x.id,x.title,body]).map_err(err)?;
 }
 tx.commit().map_err(err)
}
pub fn list(p:&Path)->R<Vec<Chat>>{
 let c=connect(p,false)?;check_schema(&c)?;
 let mut q=c.prepare("SELECT id,title,body FROM chats ORDER BY updated DESC,id LIMIT 100").map_err(err)?;
 let rows=q.query_map([],|r|Ok((r.get::<_,String>(0)?,r.get::<_,String>(1)?,r.get::<_,String>(2)?))).map_err(err)?;
 let mut out=Vec::new();for row in rows{let(id,title,body)=row.map_err(err)?;out.push(Chat{id,title,messages:serde_json::from_str(&body).map_err(err)?});}Ok(out)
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
 #[test]fn missing_database_not_recreated(){let f=Fixture::new();let p=f.db();assert!(list(&p).is_err());assert!(!p.exists());}
}
