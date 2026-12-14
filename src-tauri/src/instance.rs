//! Cooperative exclusive lock for this user's app data directory.
//! OS releases the lock at process exit, including abnormal termination.
use std::{fs::{File,OpenOptions},path::Path};
pub fn acquire(dir:&Path)->Result<File,String>{
 let file=OpenOptions::new().read(true).write(true).create(true).truncate(false).open(dir.join("instance.lock")).map_err(|e|e.to_string())?;
 file.try_lock().map_err(|e|format!("Otra instancia está activa o no se puede bloquear el directorio: {e}"))?;
 Ok(file)
}
#[cfg(test)]
mod tests{
 use super::*;
 #[test]fn exclusive_and_reusable(){
  let d=std::env::temp_dir().join(format!("mini-lock-{}",uuid::Uuid::new_v4()));std::fs::create_dir(&d).unwrap();
  let one=acquire(&d).unwrap();assert!(acquire(&d).is_err());drop(one);
  let two=acquire(&d).unwrap();drop(two);std::fs::remove_dir_all(d).unwrap();
 }
}
