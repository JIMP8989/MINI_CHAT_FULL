//! Windows-only process ownership. Job association is supplied at creation,
//! not added after a running child appears. No inherited job handle, no breakaway.
use std::{path::Path,time::Duration};
type R<T>=Result<T,String>;
#[cfg(windows)]
mod win {
 use super::*;
 use std::{collections::BTreeMap,ffi::{OsStr,OsString},mem::{size_of,zeroed},os::windows::{ffi::OsStrExt,io::{AsRawHandle,FromRawHandle,OwnedHandle}},ptr::{null,null_mut}};
 use windows_sys::Win32::{
  Foundation::{HANDLE,WAIT_OBJECT_0,WAIT_TIMEOUT},
  System::{JobObjects::{CreateJobObjectW,SetInformationJobObject,QueryInformationJobObject,TerminateJobObject,JobObjectExtendedLimitInformation,JobObjectBasicAccountingInformation,JOBOBJECT_EXTENDED_LIMIT_INFORMATION,JOBOBJECT_BASIC_ACCOUNTING_INFORMATION,JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE},
  Threading::{CreateProcessW,GetProcessId,InitializeProcThreadAttributeList,UpdateProcThreadAttribute,DeleteProcThreadAttributeList,WaitForSingleObject,STARTUPINFOEXW,PROCESS_INFORMATION,LPPROC_THREAD_ATTRIBUTE_LIST,PROC_THREAD_ATTRIBUTE_JOB_LIST,CREATE_NO_WINDOW,CREATE_UNICODE_ENVIRONMENT,EXTENDED_STARTUPINFO_PRESENT}}
 };
 fn last()->String{std::io::Error::last_os_error().to_string()}
 fn raw(h:&OwnedHandle)->HANDLE{h.as_raw_handle()}
 fn wide(s:&OsStr)->R<Vec<u16>>{let mut v:Vec<u16>=s.encode_wide().collect();if v.contains(&0){return Err("NUL en argumento Windows".into())}v.push(0);Ok(v)}
 // Microsoft CRT quoting: quote every argument, double backslashes before quotes
 // and at the end of a quoted argument. Never concatenate shell commands.
 fn quote(s:&OsStr)->R<Vec<u16>>{
  let v=wide(s)?;let mut out=vec![34];let mut slashes=0;
  for &c in &v[..v.len()-1]{match c{
   92=>slashes+=1,
   34=>{out.extend(std::iter::repeat(92).take(slashes*2+1));out.push(34);slashes=0;},
   _=>{out.extend(std::iter::repeat(92).take(slashes));slashes=0;out.push(c);}
  }}
  out.extend(std::iter::repeat(92).take(slashes*2));out.push(34);Ok(out)
 }
 fn command_line(bin:&Path,args:&[String])->R<Vec<u16>>{
  let mut out=quote(bin.as_os_str())?;
  for a in args{out.push(32);out.extend(quote(OsStr::new(a))?);}
  out.push(0);if out.len()>32767{return Err("Línea de argumentos demasiado larga".into())}Ok(out)
 }
 fn environment(dir:&Path,key:&str)->R<Vec<u16>>{
  let root=std::env::var_os("SystemRoot").ok_or("SystemRoot ausente")?;
  let mut values:BTreeMap<String,OsString>=BTreeMap::new();
  for name in ["SystemRoot","WINDIR","SystemDrive","TEMP","TMP","USERPROFILE","LOCALAPPDATA"]{if let Some(v)=std::env::var_os(name){values.insert(name.to_ascii_uppercase(),v);}}
  let path=std::env::join_paths([dir.to_path_buf(),Path::new(&root).join("System32"),Path::new(&root).to_path_buf()]).map_err(|e|e.to_string())?;
  values.insert("PATH".into(),path);values.insert("LLAMA_API_KEY".into(),key.into());
  let mut block=Vec::new();for(k,v)in values{let mut entry=OsString::from(k);entry.push("=");entry.push(v);block.extend(wide(&entry)?);}
  block.push(0);Ok(block)
 }
 struct Attributes{storage:Vec<usize>}
 impl Attributes{
  fn ptr(&self)->LPPROC_THREAD_ATTRIBUTE_LIST{self.storage.as_ptr() as LPPROC_THREAD_ATTRIBUTE_LIST}
  fn new()->R<Self>{
   let mut bytes=0usize;
   unsafe{InitializeProcThreadAttributeList(null_mut(),1,0,&mut bytes);}
   if bytes==0||bytes>65536{return Err("Tamaño de atributos Win32 inválido".into())}
   let mut storage=vec![0usize;bytes.div_ceil(size_of::<usize>())];
   if unsafe{InitializeProcThreadAttributeList(storage.as_mut_ptr() as _,1,0,&mut bytes)}==0{return Err(last())}
   Ok(Self{storage})
  }
 }
 impl Drop for Attributes{fn drop(&mut self){unsafe{DeleteProcThreadAttributeList(self.ptr());}}}
 pub struct ManagedChild{job:OwnedHandle,process:OwnedHandle}
 impl ManagedChild{
  pub fn spawn(bin:&Path,dir:&Path,args:&[String],key:&str)->R<Self>{
   if !bin.is_absolute()||!dir.is_absolute(){return Err("Se exige ruta absoluta del runtime".into())}
   let application=wide(bin.as_os_str())?;let cwd=wide(dir.as_os_str())?;
   let mut line=command_line(bin,args)?;let env=environment(dir,key)?;
   // All FFI handles are immediately adopted by RAII; the job cannot be inherited.
   let handle=unsafe{CreateJobObjectW(null(),null())};
   if handle.is_null(){return Err(last())}
   let job=unsafe{OwnedHandle::from_raw_handle(handle)};
   let mut limits:JOBOBJECT_EXTENDED_LIMIT_INFORMATION=unsafe{zeroed()};
   limits.BasicLimitInformation.LimitFlags=JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE;
   if unsafe{SetInformationJobObject(raw(&job),JobObjectExtendedLimitInformation,(&limits as *const JOBOBJECT_EXTENDED_LIMIT_INFORMATION).cast(),size_of::<JOBOBJECT_EXTENDED_LIMIT_INFORMATION>() as u32)}==0{return Err(last())}
   let attr=Attributes::new()?;let jobs=[raw(&job)];
   // Keep both the handle array and attribute storage alive through CreateProcessW.
   if unsafe{UpdateProcThreadAttribute(attr.ptr(),0,PROC_THREAD_ATTRIBUTE_JOB_LIST as usize,jobs.as_ptr().cast(),size_of::<HANDLE>(),null_mut(),null_mut())}==0{return Err(last())}
   let mut startup:STARTUPINFOEXW=unsafe{zeroed()};startup.StartupInfo.cb=size_of::<STARTUPINFOEXW>() as u32;startup.lpAttributeList=attr.ptr();
   let mut pi:PROCESS_INFORMATION=unsafe{zeroed()};
   let ok=unsafe{CreateProcessW(application.as_ptr(),line.as_mut_ptr(),null(),null(),0,EXTENDED_STARTUPINFO_PRESENT|CREATE_NO_WINDOW|CREATE_UNICODE_ENVIRONMENT,env.as_ptr().cast(),cwd.as_ptr(),&startup.StartupInfo,&mut pi)};
   if ok==0{return Err(last())}
   let process=unsafe{OwnedHandle::from_raw_handle(pi.hProcess)};
   let _thread=unsafe{OwnedHandle::from_raw_handle(pi.hThread)};
   Ok(Self{job,process})
  }
  pub fn owns_listener(&self,port:u16)->R<bool>{if self.exited()?{return Err("Motor ya terminó".into())}let pid=unsafe{GetProcessId(raw(&self.process))};if pid==0{return Err(last())}crate::listener::owns(port,pid)}
  pub fn exited(&self)->R<bool>{match unsafe{WaitForSingleObject(raw(&self.process),0)}{WAIT_OBJECT_0=>Ok(true),WAIT_TIMEOUT=>Ok(false),_=>Err(last())}}
  fn active(&self)->R<u32>{
   let mut a:JOBOBJECT_BASIC_ACCOUNTING_INFORMATION=unsafe{zeroed()};
   if unsafe{QueryInformationJobObject(raw(&self.job),JobObjectBasicAccountingInformation,(&mut a as *mut JOBOBJECT_BASIC_ACCOUNTING_INFORMATION).cast(),size_of::<JOBOBJECT_BASIC_ACCOUNTING_INFORMATION>() as u32,null_mut())}==0{return Err(last())}
   Ok(a.ActiveProcesses)
  }
  pub async fn stop(&self)->R<()>{
   if self.active()?!=0&&unsafe{TerminateJobObject(raw(&self.job),1)}==0{return Err(last())}
   let deadline=tokio::time::Instant::now()+Duration::from_secs(10);
   loop{if self.active()?==0&&self.exited()?{return Ok(())}
    if tokio::time::Instant::now()>=deadline{return Err("No se confirmó cierre del Job Object".into())}
    tokio::time::sleep(Duration::from_millis(25)).await;
   }
  }
 }
 // Dropping the last non-inherited job handle also requests tree termination.
 #[cfg(test)]
 mod tests{
  use super::*;
  fn q(s:&str)->String{String::from_utf16(&quote(OsStr::new(s)).unwrap()).unwrap()}
  #[test]fn quoting(){assert_eq!(q(""),"\"\"");assert_eq!(q("a b"),"\"a b\"");assert_eq!(q("a\"b"),"\"a\\\"b\"");assert_eq!(q("x\\"),"\"x\\\\\"");assert!(quote(OsStr::new("x\0y")).is_err());}
  #[test]#[ignore]fn sleep_fixture(){std::thread::sleep(Duration::from_secs(30));}
  #[test]fn child_belongs_to_job_and_drop_terminates(){
   let exe=std::env::current_exe().unwrap();let dir=exe.parent().unwrap();
   let args=vec!["--exact".into(),"process::win::tests::sleep_fixture".into(),"--ignored".into()];
   let child=ManagedChild::spawn(&exe,dir,&args,"synthetic-test-key").unwrap();
   assert_eq!(child.active().unwrap(),1);assert!(!child.exited().unwrap());
   let process=child.process.try_clone().unwrap();drop(child);
   assert_eq!(unsafe{WaitForSingleObject(raw(&process),10000)},WAIT_OBJECT_0);
  }
  // Explicit disposable LAB fixture. The only process terminated by the outer
  // test is its own std::process::Child; the observed job member is never killed by PID.
  #[test]#[ignore]fn abrupt_owner_fixture(){
   use std::io::Write;
   let receipt=std::env::var_os("MCF_TEST_OWNER_RECEIPT").expect("fixture receipt");
   let exe=std::env::current_exe().unwrap();
   let args=vec!["--exact".into(),"process::win::tests::sleep_fixture".into(),"--ignored".into()];
   let member=ManagedChild::spawn(&exe,exe.parent().unwrap(),&args,"synthetic-test-key").unwrap();
   assert_eq!(member.active().unwrap(),1);
   let pid=unsafe{GetProcessId(raw(&member.process))};assert_ne!(pid,0);
   let mut file=std::fs::OpenOptions::new().write(true).create_new(true).open(receipt).unwrap();
   writeln!(file,"{pid}").unwrap();file.sync_all().unwrap();drop(file);
   // Bounded fallback cleanup if the outer test is interrupted.
   std::thread::sleep(Duration::from_secs(30));
   drop(member);
  }
  #[test]fn abrupt_owned_parent_exit_closes_job_member(){
   use std::process::{Child,Command,Stdio};
   use windows_sys::Win32::System::Threading::OpenProcess;
   struct OwnedFixture{parent:Child,receipt:std::path::PathBuf}
   impl Drop for OwnedFixture{fn drop(&mut self){
    if self.parent.try_wait().ok().flatten().is_none(){let _=self.parent.kill();let _=self.parent.wait();}
    let _=std::fs::remove_file(&self.receipt);
   }}
   let receipt=std::env::temp_dir().join(format!("mini-job-test-{}.pid",uuid::Uuid::new_v4()));
   let parent=Command::new(std::env::current_exe().unwrap())
    .args(["--exact","process::win::tests::abrupt_owner_fixture","--ignored"])
    .env("MCF_TEST_OWNER_RECEIPT",&receipt).stdin(Stdio::null()).stdout(Stdio::null()).stderr(Stdio::null()).spawn().unwrap();
   let mut fixture=OwnedFixture{parent,receipt};
   let deadline=std::time::Instant::now()+Duration::from_secs(10);
   let pid=loop{
    // Check the actual owner is running before consuming the private test receipt.
    assert!(fixture.parent.try_wait().unwrap().is_none(),"fixture owner exited");
    if let Ok(value)=std::fs::read_to_string(&fixture.receipt){
     if let Some(complete)=value.strip_suffix("\n"){if let Ok(pid)=complete.parse::<u32>(){if pid!=0{break pid}}}
    }
    assert!(std::time::Instant::now()<deadline,"fixture PID receipt timed out");
    std::thread::sleep(Duration::from_millis(25));
   };
   // Synchronize/query rights only; capture the process object before owner death.
   // No terminate permission on this handle and no enumeration of foreign processes.
   let handle=unsafe{OpenProcess(0x00100000|0x1000,0,pid)};
   assert!(!handle.is_null(),"could not observe owned member");
   let member=unsafe{OwnedHandle::from_raw_handle(handle)};
   assert_eq!(unsafe{GetProcessId(raw(&member))},pid);
   assert_eq!(unsafe{WaitForSingleObject(raw(&member),0)},WAIT_TIMEOUT);
   assert_ne!(fixture.parent.id(),pid);
   fixture.parent.kill().unwrap();
   let _=fixture.parent.wait().unwrap();
   assert_eq!(unsafe{WaitForSingleObject(raw(&member),10000)},WAIT_OBJECT_0,
    "job member survived abrupt owner termination");
  }
 }
}
#[cfg(windows)]
pub use win::ManagedChild;
#[cfg(not(windows))]
pub struct ManagedChild;
#[cfg(not(windows))]
impl ManagedChild{
 pub fn spawn(_: &Path,_:&Path,_:&[String],_:&str)->R<Self>{Err("Motor local soportado únicamente en Windows".into())}
 pub fn owns_listener(&self,_:u16)->R<bool>{Ok(false)}
 pub fn exited(&self)->R<bool>{Ok(true)}
 pub async fn stop(&self)->R<()>{Ok(())}
}
