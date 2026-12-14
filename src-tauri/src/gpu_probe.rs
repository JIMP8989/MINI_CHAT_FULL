//! Passive NVIDIA memory query via the Windows system directory only.
//! No installation, subprocess, inference, or fallback to an arbitrary DLL path.
use serde::Serialize;
#[derive(Serialize,Debug,PartialEq)]
pub struct GpuMemory{pub index:u32,pub name:String,pub total_bytes:u64,pub free_bytes:u64,pub used_bytes:u64}
fn reading(index:u32,name:String,total:u64,free:u64,used:u64)->Result<GpuMemory,String>{
 if name.trim().is_empty()||total==0||free>total||used>total||free.checked_add(used)!=Some(total){return Err("Lectura NVML inconsistente".into())}
 Ok(GpuMemory{index,name,total_bytes:total,free_bytes:free,used_bytes:used})
}
#[cfg(windows)]
mod native{
 use super::*;
 use std::ffi::{c_void,c_char,CStr};
 type Module=*mut c_void;
 type Device=*mut c_void;
 #[link(name="kernel32")]
 extern "system"{
  fn LoadLibraryExW(name:*const u16,file:*mut c_void,flags:u32)->Module;
  fn GetProcAddress(module:Module,name:*const c_char)->*mut c_void;
  fn FreeLibrary(module:Module)->i32;
 }
 #[repr(C)]#[derive(Default)]
 struct Memory{total:u64,free:u64,used:u64}
 struct Library(Module);
 impl Drop for Library{fn drop(&mut self){unsafe{FreeLibrary(self.0);}}}
 struct Session(unsafe extern "C" fn()->i32);
 impl Drop for Session{fn drop(&mut self){unsafe{(self.0)();}}}
 pub fn capture()->Result<Vec<GpuMemory>,String>{
  let name:Vec<u16>="nvml.dll".encode_utf16().chain(Some(0)).collect();
  let raw=unsafe{LoadLibraryExW(name.as_ptr(),std::ptr::null_mut(),0x800)};
  if raw.is_null(){return Err("NVML no disponible en System32; VRAM desconocida".into())}
  let library=Library(raw);
  macro_rules! symbol{($name:literal,$ty:ty)=>{{
   let ptr=unsafe{GetProcAddress(library.0,concat!($name,"\0").as_ptr().cast())};
   if ptr.is_null(){return Err(concat!("NVML no expone ",$name).into())}
   unsafe{std::mem::transmute::<*mut c_void,$ty>(ptr)}
  }}}
  let init=symbol!("nvmlInit_v2",unsafe extern "C" fn()->i32);
  let shutdown=symbol!("nvmlShutdown",unsafe extern "C" fn()->i32);
  let count=symbol!("nvmlDeviceGetCount_v2",unsafe extern "C" fn(*mut u32)->i32);
  let handle=symbol!("nvmlDeviceGetHandleByIndex_v2",unsafe extern "C" fn(u32,*mut Device)->i32);
  let device_name=symbol!("nvmlDeviceGetName",unsafe extern "C" fn(Device,*mut c_char,u32)->i32);
  let memory=symbol!("nvmlDeviceGetMemoryInfo",unsafe extern "C" fn(Device,*mut Memory)->i32);
  if unsafe{init()}!=0{return Err("Inicialización NVML fallida".into())}
  let _session=Session(shutdown);let mut n=0u32;
  if unsafe{count(&mut n)}!=0||n>16{return Err("Inventario NVIDIA no disponible".into())}
  let mut out=Vec::new();
  for i in 0..n{
   let mut d:Device=std::ptr::null_mut();let mut name=[0u8;128];let mut m=Memory::default();
   if unsafe{handle(i,&mut d)}!=0||d.is_null(){continue}
   if unsafe{device_name(d,name.as_mut_ptr().cast(),name.len() as u32)}!=0||!name.contains(&0)||unsafe{memory(d,&mut m)}!=0{continue}
   let text=CStr::from_bytes_until_nul(&name).map_err(|e|e.to_string())?.to_string_lossy().into_owned();
   if let Ok(g)=reading(i,text,m.total,m.free,m.used){out.push(g)}
  }
  if out.is_empty(){return Err("Ninguna lectura NVML válida; VRAM desconocida".into())}Ok(out)
 }
}
#[cfg(windows)]pub use native::capture;
#[cfg(not(windows))]pub fn capture()->Result<Vec<GpuMemory>,String>{Err("NVML disponible únicamente en Windows para este producto".into())}
#[cfg(test)]mod tests{use super::*;
 #[test]fn valid(){assert_eq!(reading(0,"GPU".into(),4096,1024,3072).unwrap().free_bytes,1024);}
 #[test]fn invalid(){assert!(reading(0,"GPU".into(),4096,4097,0).is_err());assert!(reading(0,"GPU".into(),4096,100,100).is_err());assert!(reading(0,"".into(),1,1,0).is_err());}
}
