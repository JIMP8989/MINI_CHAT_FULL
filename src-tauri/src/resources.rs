//! Passive physical-memory observation; no benchmark, driver install or load.
use serde::Serialize;
#[derive(Serialize)]
pub struct MemoryReading {
 pub physical_total_bytes:u64,
 pub physical_available_bytes:u64,
 pub commit_available_bytes:u64,
 pub logical_cpus:usize,
}
#[cfg(windows)]
pub fn capture()->Result<MemoryReading,String>{
 #[repr(C)]
 struct Status {length:u32,load:u32,total:u64,available:u64,total_page:u64,avail_page:u64,total_virtual:u64,avail_virtual:u64,extended:u64}
 #[link(name="kernel32")]
 extern "system" {fn GlobalMemoryStatusEx(status:*mut Status)->i32;}
 let mut s=Status{length:std::mem::size_of::<Status>() as u32,load:0,total:0,available:0,total_page:0,avail_page:0,total_virtual:0,avail_virtual:0,extended:0};
 // The Windows API writes exactly the documented MEMORYSTATUSEX structure.
 if unsafe {GlobalMemoryStatusEx(&mut s)}==0 || s.total==0 || s.available>s.total {return Err("Memoria física no disponible".into())}
 Ok(MemoryReading{physical_total_bytes:s.total,physical_available_bytes:s.available,commit_available_bytes:s.avail_page,logical_cpus:std::thread::available_parallelism().map(|n|n.get()).unwrap_or(1)})
}
#[cfg(not(windows))]
pub fn capture()->Result<MemoryReading,String>{Err("Diagnóstico físico disponible en Windows".into())}
