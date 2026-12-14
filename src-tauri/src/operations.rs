//! An operation owns its cancellation flag; delayed requests cannot cancel a successor.
use std::sync::{Arc,Mutex,atomic::{AtomicBool,Ordering}};
#[derive(Default)]
pub struct Operations(Mutex<Option<(uuid::Uuid,Arc<AtomicBool>)>>);
pub struct Active<'a>{owner:&'a Operations,id:uuid::Uuid,pub flag:Arc<AtomicBool>}
impl Operations{
 pub fn begin(&self,id:&str)->Result<Active<'_>,String>{
  let id=uuid::Uuid::parse_str(id).map_err(|_|"ID de operación inválido")?;
  let mut slot=self.0.lock().map_err(|_|"Estado de operación no disponible")?;
  if slot.is_some(){return Err("Operación activa".into())}
  let flag=Arc::new(AtomicBool::new(false));*slot=Some((id,flag.clone()));
  Ok(Active{owner:self,id,flag})
 }
 pub fn cancel(&self,id:&str)->Result<bool,String>{
  let id=uuid::Uuid::parse_str(id).map_err(|_|"ID de operación inválido")?;
  let slot=self.0.lock().map_err(|_|"Estado de operación no disponible")?;
  if let Some((active,flag))=&*slot{if *active==id{flag.store(true,Ordering::SeqCst);return Ok(true)}}
  Ok(false)
 }
}
impl Drop for Active<'_>{fn drop(&mut self){if let Ok(mut slot)=self.owner.0.lock(){if slot.as_ref().is_some_and(|(id,_)|*id==self.id){*slot=None;}}}}
#[cfg(test)]
mod tests{
 use super::*;
 #[test]fn stale_cancel(){let o=Operations::default();let a=uuid::Uuid::new_v4().to_string();let b=uuid::Uuid::new_v4().to_string();let x=o.begin(&a).unwrap();assert!(o.begin(&b).is_err());assert!(o.cancel(&a).unwrap());assert!(x.flag.load(Ordering::SeqCst));drop(x);let y=o.begin(&b).unwrap();assert!(!o.cancel(&a).unwrap());assert!(!y.flag.load(Ordering::SeqCst));assert!(o.cancel(&b).unwrap());}
 #[test]fn invalid_id(){let o=Operations::default();assert!(o.begin("bad").is_err());assert!(o.cancel("bad").is_err());}
}
