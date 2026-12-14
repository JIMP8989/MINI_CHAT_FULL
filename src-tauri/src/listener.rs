//! Verify only the single loopback port belonging to the managed child.
type R<T>=Result<T,String>;
#[cfg(windows)]
mod win{
 use super::*;
 use std::ffi::c_void;
 #[link(name="iphlpapi")]
 extern "system"{fn GetExtendedTcpTable(table:*mut c_void,size:*mut u32,order:i32,family:u32,class:i32,reserved:u32)->u32;}
 pub fn owns(port:u16,pid:u32)->R<bool>{
  const AF_INET:u32=2;const TCP_TABLE_OWNER_PID_LISTENER:i32=3;const INSUFFICIENT_BUFFER:u32=122;
  let mut bytes=0;
  let r=unsafe{GetExtendedTcpTable(std::ptr::null_mut(),&mut bytes,0,AF_INET,TCP_TABLE_OWNER_PID_LISTENER,0)};
  if r!=INSUFFICIENT_BUFFER{return Err(format!("Consulta TCP: {r}"))}
  for _ in 0..3{
   if !(4..=8*1024*1024).contains(&bytes){return Err("Tamaño tabla TCP inválido".into())}
   let mut table=vec![0u32;(bytes as usize).div_ceil(4)];
   let r=unsafe{GetExtendedTcpTable(table.as_mut_ptr().cast(),&mut bytes,0,AF_INET,TCP_TABLE_OWNER_PID_LISTENER,0)};
   if r==INSUFFICIENT_BUFFER{continue}
   if r!=0{return Err(format!("Consulta TCP: {r}"))}
   let words=(bytes as usize)/4;
   if words>table.len()||words<1{return Err("Tabla TCP truncada".into())}
   return matches_owner(&table[..words],port,pid)
  }
  Err("Tabla TCP cambió repetidamente".into())
 }
}
fn matches_owner(table:&[u32],port:u16,pid:u32)->R<bool>{
 let count=*table.first().ok_or("Tabla TCP vacía")? as usize;
 let rows=table.get(1..).ok_or("Tabla TCP inválida")?;
 if count>rows.len()/6{return Err("Tabla TCP truncada".into())}
 let addr=u32::from_ne_bytes([127,0,0,1]);
 let mut found=false;
 for row in rows[..count*6].chunks_exact(6){
  if u16::from_be(row[2] as u16)!=port{continue}
  // A wildcard listener is not accepted for the private engine.
  if row[1]==0||row[1]==addr{
   if row[0]!=2||row[1]!=addr||row[5]!=pid||found{return Err("Puerto ocupado por listener no esperado".into())}
   found=true;
  }
 }
 Ok(found)
}
#[cfg(windows)]pub use win::owns;
#[cfg(not(windows))]pub fn owns(_:u16,_:u32)->R<bool>{Err("Identidad de listener sólo soportada en Windows".into())}
#[cfg(test)]mod tests{
 use super::*;
 fn row(pid:u32)->Vec<u32>{vec![1,2,u32::from_ne_bytes([127,0,0,1]),8080u16.to_be() as u32,0,0,pid]}
 #[test]fn accepts_own_only(){assert_eq!(matches_owner(&row(7),8080,7),Ok(true));assert!(matches_owner(&row(8),8080,7).is_err());assert_eq!(matches_owner(&row(7),9090,7),Ok(false));}
 #[test]fn rejects_wildcard_and_truncation(){let mut r=row(7);r[2]=0;assert!(matches_owner(&r,8080,7).is_err());assert!(matches_owner(&r[..3],8080,7).is_err());}
 #[cfg(windows)]#[test]fn actual_local_listener(){
 let listener=std::net::TcpListener::bind(("127.0.0.1",0)).unwrap();
 let port=listener.local_addr().unwrap().port();
 assert_eq!(owns(port,std::process::id()),Ok(true));
 assert!(owns(port,0).is_err());
 }
}
