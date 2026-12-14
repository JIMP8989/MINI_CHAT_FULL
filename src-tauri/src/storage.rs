use std::path::Path;
use rusqlite::{Connection,params};
use serde::{Serialize,Deserialize};
use crate::engine::Message;
type R<T>=Result<T,String>;
fn err(e:impl std::fmt::Display)->String{e.to_string()}
#[derive(Serialize,Deserialize)]
pub struct Chat{pub id:String,pub title:String,pub messages:Vec<Message>}
fn connect(p:&Path)->R<Connection>{let c=Connection::open(p).map_err(err)?;c.busy_timeout(std::time::Duration::from_secs(3)).map_err(err)?;Ok(c)}
pub fn init(p:&Path)->R<()>{connect(p)?.execute_batch("CREATE TABLE IF NOT EXISTS chats(id TEXT PRIMARY KEY,title TEXT NOT NULL,body TEXT NOT NULL,updated INTEGER NOT NULL); PRAGMA user_version=1;").map_err(err)}
fn id_ok(id:&str)->bool{uuid::Uuid::parse_str(id).is_ok()}
pub fn save(p:&Path,x:Chat)->R<()>{
    if !id_ok(&x.id)||x.title.len()>512||x.messages.len()>256||x.messages.iter().any(|m|!matches!(m.role.as_str(),"user"|"assistant"|"system")){return Err("Conversación inválida".into())}
    let body=serde_json::to_string(&x.messages).map_err(err)?;
    if body.len()>1024*1024{return Err("Conversación supera 1 MiB".into())}
    connect(p)?.execute("INSERT INTO chats VALUES(?1,?2,?3,unixepoch()) ON CONFLICT(id) DO UPDATE SET title=excluded.title,body=excluded.body,updated=excluded.updated",params![x.id,x.title,body]).map_err(err)?;Ok(())
}
pub fn list(p:&Path)->R<Vec<Chat>>{
    let c=connect(p)?;let mut q=c.prepare("SELECT id,title,body FROM chats ORDER BY updated DESC,id LIMIT 100").map_err(err)?;
    let rows=q.query_map([],|r|Ok((r.get::<_,String>(0)?,r.get::<_,String>(1)?,r.get::<_,String>(2)?))).map_err(err)?;
    let mut out=Vec::new();for row in rows{let(id,title,body)=row.map_err(err)?;out.push(Chat{id,title,messages:serde_json::from_str(&body).map_err(err)?});}Ok(out)
}
pub fn delete(p:&Path,id:&str)->R<()>{
    if !id_ok(id){return Err("ID inválido".into())}
    connect(p)?.execute("DELETE FROM chats WHERE id=?1",params![id]).map_err(err)?;Ok(())
}
#[cfg(test)]
mod tests{
 use super::*;
 #[test]fn roundtrip(){let p=std::env::temp_dir().join(format!("mini-{}.sqlite3",uuid::Uuid::new_v4()));init(&p).unwrap();let id=uuid::Uuid::new_v4().to_string();save(&p,Chat{id:id.clone(),title:"Hola".into(),messages:vec![Message{role:"user".into(),content:"á".into()}]}).unwrap();assert_eq!(list(&p).unwrap()[0].messages[0].content,"á");delete(&p,&id).unwrap();assert!(list(&p).unwrap().is_empty());std::fs::remove_file(p).unwrap();}
}
