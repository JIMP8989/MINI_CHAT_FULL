//! Local integrity policy: manifest must come from an independently reviewed build.
//! Hash equality does NOT authenticate the publisher or prevent a local TOCTOU race.
use std::{collections::BTreeMap,fs,io::{Read,Seek,SeekFrom},path::Path};
use serde::Deserialize;
use sha2::{Digest,Sha256};
type R<T>=Result<T,String>;
fn err(e:impl std::fmt::Display)->String{e.to_string()}
const MANIFEST:&str="runtime-manifest.json";
#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Manifest{schema:u32,files:Vec<Entry>}
#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Entry{name:String,sha256:String,bytes:u64}
fn reparse(m:&fs::Metadata)->bool{
 #[cfg(windows)]{use std::os::windows::fs::MetadataExt;return m.file_attributes()&0x400!=0;}
 #[cfg(not(windows))]{m.file_type().is_symlink()}
}
fn metadata(p:&Path,dir:bool)->R<fs::Metadata>{
 let m=fs::symlink_metadata(p).map_err(err)?;
 if reparse(&m)||if dir{!m.is_dir()}else{!m.is_file()}{return Err("Ruta runtime no regular o enlace".into())}Ok(m)
}
fn name_ok(s:&str)->bool{
 !s.is_empty()&&s.len()<=180&&s.is_ascii()&&!s.starts_with('.')&&!s.ends_with('.')&&!s.ends_with(' ')&&s.bytes().all(|b|b.is_ascii_alphanumeric()||matches!(b,b'.'|b'_'|b'-'))
}
fn inspect_file(p:&Path,size:u64)->R<String>{
 let mut f=fs::File::open(p).map_err(err)?;
 if f.metadata().map_err(err)?.len()!=size{return Err("Tamaño runtime discrepante".into())}
 if p.extension().and_then(|s|s.to_str()).is_some_and(|s|s.eq_ignore_ascii_case("exe")||s.eq_ignore_ascii_case("dll")){
  let mut h=[0u8;64];f.read_exact(&mut h).map_err(err)?;
  if &h[..2]!=b"MZ"{return Err("Cabecera PE ausente".into())}
  let off=u32::from_le_bytes(h[60..64].try_into().unwrap()) as u64;
  if off<64||off>size.saturating_sub(6){return Err("Offset PE inválido".into())}
  f.seek(SeekFrom::Start(off)).map_err(err)?;let mut sig=[0;6];f.read_exact(&mut sig).map_err(err)?;
  if sig!=[80,69,0,0,100,134]{return Err("Runtime no AMD64 PE".into())}
  f.seek(SeekFrom::Start(0)).map_err(err)?;
 }
 let mut h=Sha256::new();let mut buf=[0u8;65536];let mut read=0u64;
 loop{let n=f.read(&mut buf).map_err(err)?;if n==0{break}read+=n as u64;if read>size{return Err("Runtime cambió durante lectura".into())}h.update(&buf[..n]);}
 if read!=size{return Err("Runtime cambió durante lectura".into())}
 Ok(format!("{:x}",h.finalize()))
}
pub fn verify(dir:&Path)->R<()>{
 metadata(dir,true)?;
 if let Some(parent)=dir.parent(){metadata(parent,true)?;}
 let mp=dir.join(MANIFEST);let m=metadata(&mp,false).map_err(|_|"Falta manifiesto de referencia runtime-manifest.json")?;
 if m.len()>256*1024{return Err("Manifiesto runtime demasiado grande".into())}
 let mut data=Vec::new();fs::File::open(&mp).map_err(err)?.take(256*1024+1).read_to_end(&mut data).map_err(err)?;
 if data.len()>256*1024{return Err("Manifiesto runtime demasiado grande".into())}
 let manifest:Manifest=serde_json::from_slice(&data).map_err(err)?;
 if manifest.schema!=1||manifest.files.is_empty()||manifest.files.len()>256{return Err("Esquema o conteo runtime inválido".into())}
 let mut expected=BTreeMap::new();
 for e in manifest.files{
  if !name_ok(&e.name)||e.name.eq_ignore_ascii_case(MANIFEST)||e.bytes==0||e.bytes>8*1024*1024*1024||e.sha256.len()!=64||!e.sha256.bytes().all(|b|b.is_ascii_digit()||matches!(b,b'a'..=b'f')){return Err("Entrada de manifiesto inválida".into())}
  if expected.insert(e.name.to_ascii_lowercase(),e).is_some(){return Err("Nombre runtime duplicado".into())}
 }
 if !expected.contains_key("llama-server.exe"){return Err("Falta llama-server.exe en manifiesto".into())}
 let mut actual=BTreeMap::new();
 for item in fs::read_dir(dir).map_err(err)?{
  let p=item.map_err(err)?.path();let name=p.file_name().and_then(|x|x.to_str()).ok_or("Nombre runtime inválido")?;
  if name==MANIFEST{continue}
  if !name_ok(name){return Err("Nombre runtime no admitido".into())}
  let meta=metadata(&p,false)?;
  if actual.insert(name.to_ascii_lowercase(),(p.clone(),meta.len())).is_some()||actual.len()>256{return Err("Inventario runtime ambiguo".into())}
 }
 if actual.len()!=expected.len(){return Err("Inventario runtime incompleto o extra".into())}
 for(k,e)in expected{
  let(p,n)=actual.get(&k).ok_or("Archivo runtime ausente")?;
  if p.file_name().and_then(|s|s.to_str())!=Some(e.name.as_str())||*n!=e.bytes||inspect_file(p,*n)?!=e.sha256{return Err(format!("Integridad runtime no confirmada: {}",e.name))}
 }
 Ok(())
}
// The separately stored reference detects replacement of the local manifest.
// It is not a signature or a trust anchor against a user who controls the entire installation.
pub fn verify_for_launch(dir:&Path)->R<()>{
 verify(dir)?;
 let parent=dir.parent().ok_or("Ruta runtime inválida")?;
 let profile=dir.file_name().and_then(|n|n.to_str()).ok_or("Perfil runtime inválido")?;
 if !matches!(profile,"cpu"|"gpu"){return Err("Perfil runtime inválido".into())}
 let trusted=parent.join("trusted");metadata(&trusted,true)?;
 let reference=trusted.join(format!("{profile}.json"));let local=dir.join(MANIFEST);
 fn bytes(p:&Path)->R<Vec<u8>>{
  let m=metadata(p,false)?;if m.len()>256*1024{return Err("Referencia demasiado grande".into())}
  let mut b=Vec::new();fs::File::open(p).map_err(err)?.take(256*1024+1).read_to_end(&mut b).map_err(err)?;
  if b.len()>256*1024{return Err("Referencia demasiado grande".into())}Ok(b)
 }
 if bytes(&reference)?!=bytes(&local)?{return Err("Manifiesto no coincide con referencia separada".into())}
 Ok(())
}
#[cfg(test)]
mod tests{
 use super::*;
 struct Fixture(std::path::PathBuf);
 impl Fixture{fn new()->Self{let d=std::env::temp_dir().join(format!("mini-runtime-{}",uuid::Uuid::new_v4()));fs::create_dir(&d).unwrap();Self(d)}}
 impl Drop for Fixture{fn drop(&mut self){let _=fs::remove_dir_all(&self.0);}}
 fn setup()->Fixture{let f=Fixture::new();let mut b=[0u8;70];b[..2].copy_from_slice(b"MZ");b[60..64].copy_from_slice(&64u32.to_le_bytes());b[64..70].copy_from_slice(&[80,69,0,0,100,134]);fs::write(f.0.join("llama-server.exe"),b).unwrap();let h=format!("{:x}",Sha256::digest(b));fs::write(f.0.join(MANIFEST),serde_json::json!({"schema":1,"files":[{"name":"llama-server.exe","sha256":h,"bytes":70}]}).to_string()).unwrap();f}
 #[test]fn exact_inventory(){let f=setup();assert!(verify(&f.0).is_ok());}
 #[test]fn modified_exe(){let f=setup();let p=f.0.join("llama-server.exe");let mut b=fs::read(&p).unwrap();b[12]=1;fs::write(p,b).unwrap();assert!(verify(&f.0).is_err());}
 #[test]fn extra_dll(){let f=setup();fs::write(f.0.join("other.dll"),b"unexpected").unwrap();assert!(verify(&f.0).is_err());}
 #[test]fn missing_manifest(){let f=setup();fs::remove_file(f.0.join(MANIFEST)).unwrap();assert!(verify(&f.0).is_err());}
 #[test]fn separate_reference_required(){
 let f=setup();let cpu=f.0.join("cpu");fs::create_dir(&cpu).unwrap();for name in [MANIFEST,"llama-server.exe"]{fs::rename(f.0.join(name),cpu.join(name)).unwrap();}
 assert!(verify_for_launch(&cpu).is_err());
 let trusted=f.0.join("trusted");fs::create_dir(&trusted).unwrap();fs::copy(cpu.join(MANIFEST),trusted.join("cpu.json")).unwrap();
 assert!(verify_for_launch(&cpu).is_ok());
 let mut data=fs::read(cpu.join(MANIFEST)).unwrap();data.push(b' ');fs::write(cpu.join(MANIFEST),data).unwrap();
 assert!(verify(&cpu).is_ok());assert!(verify_for_launch(&cpu).is_err());
 }
 #[test]fn ambiguous_name(){let f=setup();let h="0".repeat(64);fs::write(f.0.join(MANIFEST),serde_json::json!({"schema":1,"files":[{"name":"llama-server.exe","sha256":h,"bytes":70},{"name":"LLAMA-SERVER.EXE","sha256":h,"bytes":70}]}).to_string()).unwrap();assert!(verify(&f.0).is_err());}
}
