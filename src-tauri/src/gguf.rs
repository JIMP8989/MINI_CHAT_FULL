//! Bounded metadata-only reader for GGUF v2/v3, little endian.
//! Does not certify tensors or publisher authenticity.
use std::{collections::{HashMap,HashSet},fs::File,io::{Read,Seek,SeekFrom},path::Path};
const LIMIT:u64=128*1024*1024;
const MAX_KEYS:u64=65536;
const MAX_ARRAY:u64=2_000_000;
type R<T>=Result<T,String>;
#[derive(Default,Debug)]
pub struct Metadata {pub architecture:Option<String>,pub declared_license:Option<String>,pub native_context:Option<u64>,pub file_type:Option<u64>,pub block_count:Option<u64>,pub embedding_length:Option<u64>,pub attention_heads:Option<u64>,pub kv_heads:Option<u64>,pub key_length:Option<u64>,pub value_length:Option<u64>}
struct Reader {f:File,pos:u64,end:u64}
impl Reader {
 fn take<const N:usize>(&mut self)->R<[u8;N]>{self.bound(N as u64)?;let mut b=[0;N];self.f.read_exact(&mut b).map_err(|e|e.to_string())?;self.pos+=N as u64;Ok(b)}
 fn bound(&self,n:u64)->R<()>{if n>self.end.saturating_sub(self.pos){Err("Metadatos truncados o fuera del límite".into())}else{Ok(())}}
 fn skip(&mut self,n:u64)->R<()>{self.bound(n)?;self.pos+=n;self.f.seek(SeekFrom::Start(self.pos)).map_err(|e|e.to_string())?;Ok(())}
 fn u32(&mut self)->R<u32>{Ok(u32::from_le_bytes(self.take()?))}
 fn u64(&mut self)->R<u64>{Ok(u64::from_le_bytes(self.take()?))}
 fn string(&mut self,capture:bool)->R<Option<String>>{let n=self.u64()?;if !capture{self.skip(n)?;return Ok(None)}if n>4096{return Err("Cadena de metadatos demasiado larga".into())}self.bound(n)?;let mut b=vec![0;n as usize];self.f.read_exact(&mut b).map_err(|e|e.to_string())?;self.pos+=n;Ok(Some(String::from_utf8(b).map_err(|_|"Metadatos UTF-8 inválidos")?))}
 fn value(&mut self,kind:u32,capture:bool)->R<Option<u64>>{
  if kind==8{self.string(false)?;return Ok(None)}
  if kind==9{let ty=self.u32()?;let n=self.u64()?;if n>MAX_ARRAY||ty==9{return Err("Array GGUF fuera de límites".into())}
   if ty==8{for _ in 0..n{self.string(false)?;}}else{let w=width(ty).ok_or("Tipo GGUF desconocido")?;self.skip(n.checked_mul(w).ok_or("Overflow")?)?;}return Ok(None)
  }
  if capture&&kind==4{return Ok(Some(self.u32()? as u64))}
  if capture&&kind==10{return Ok(Some(self.u64()?))}
  self.skip(width(kind).ok_or("Tipo GGUF desconocido")?)?;Ok(None)
 }
}
fn width(t:u32)->Option<u64>{match t{0|1|7=>Some(1),2|3=>Some(2),4|5|6=>Some(4),10|11|12=>Some(8),_=>None}}
pub fn inspect(path:&Path)->R<Metadata>{
 let f=File::open(path).map_err(|e|e.to_string())?;let end=f.metadata().map_err(|e|e.to_string())?.len().min(LIMIT);
 let mut r=Reader{f,pos:0,end};
 if &r.take::<4>()?!=b"GGUF"||![2,3].contains(&r.u32()?){return Err("Cabecera GGUF inválida".into())}
 let tensors=r.u64()?;let count=r.u64()?;
 if tensors==0||count==0||count>MAX_KEYS{return Err("Conteos GGUF no admitidos".into())}
 let mut out=Metadata::default();let mut contexts=HashMap::new();let mut seen=HashSet::new();
 for _ in 0..count{
  let key=r.string(true)?.ok_or("Clave ausente")?;
  if !seen.insert(key.clone()){return Err("Clave GGUF duplicada".into())}
  let kind=r.u32()?;
  if key=="general.architecture"{if kind!=8{return Err("Arquitectura GGUF inválida".into())}out.architecture=r.string(true)?;}
  else if key=="general.license"&&kind==8{out.declared_license=r.string(true)?.filter(|s|!s.trim().is_empty());}
  else if key=="general.file_type"||[".context_length",".block_count",".embedding_length",".attention.head_count",".attention.head_count_kv",".attention.key_length",".attention.value_length"].iter().any(|suffix|key.ends_with(*suffix)){if let Some(n)=r.value(kind,true)?{if key=="general.file_type"{out.file_type=Some(n)}else{contexts.insert(key,n);}}}
  else{r.value(kind,false)?;}
 }
 if let Some(a)=out.architecture.as_ref(){
  let get=|suffix:&str|contexts.get(&format!("{a}.{suffix}")).copied();
  out.native_context=get("context_length");out.block_count=get("block_count");out.embedding_length=get("embedding_length");
  out.attention_heads=get("attention.head_count");out.kv_heads=get("attention.head_count_kv");
  out.key_length=get("attention.key_length");out.value_length=get("attention.value_length");
 }
 Ok(out)
}
pub fn admit(native:Option<u64>, requested:u32)->R<()>{
 if requested<8192{return Err("Se exige contexto mínimo de 8192".into())}
 match native {Some(n) if n>=u64::from(requested)=>Ok(()),Some(n)=>Err(format!("Contexto nativo {n} menor que {requested}; no se extrapola")),None=>Err("Contexto nativo no verificado; modelo no admitido".into())}
}
#[cfg(test)]
mod tests{
 use super::*;
 fn string(v:&mut Vec<u8>,s:&str){v.extend_from_slice(&(s.len() as u64).to_le_bytes());v.extend_from_slice(s.as_bytes());}
 fn fixture(ctx:u32,duplicate:bool)->Vec<u8>{let mut b=b"GGUF".to_vec();b.extend(3u32.to_le_bytes());b.extend(1u64.to_le_bytes());b.extend(2u64.to_le_bytes());string(&mut b,"general.architecture");b.extend(8u32.to_le_bytes());string(&mut b,"llama");string(&mut b,if duplicate{"general.architecture"}else{"llama.context_length"});b.extend(4u32.to_le_bytes());b.extend(ctx.to_le_bytes());b}
 fn inspect_bytes(b:&[u8])->R<Metadata>{let p=std::env::temp_dir().join(format!("mini-meta-{}.gguf",uuid::Uuid::new_v4()));std::fs::write(&p,b).unwrap();let r=inspect(&p);std::fs::remove_file(p).unwrap();r}
 #[test]fn native_context(){let m=inspect_bytes(&fixture(8192,false)).unwrap();assert_eq!(m.native_context,Some(8192));assert!(admit(m.native_context,8192).is_ok());assert!(admit(m.native_context,16384).is_err());}
 #[test]fn geometry_uses_exact_architecture(){
  let mut b=fixture(8192,false);b[16..24].copy_from_slice(&5u64.to_le_bytes());
  for (k,n) in [("other.block_count",99u32),("llama.block_count",32),("llama.attention.head_count_kv",8)]{string(&mut b,k);b.extend(4u32.to_le_bytes());b.extend(n.to_le_bytes());}
  let m=inspect_bytes(&b).unwrap();assert_eq!(m.block_count,Some(32));assert_eq!(m.kv_heads,Some(8));assert_eq!(m.key_length,None);
 }
 #[test]fn license_is_declaration_not_verification(){
  let mut b=fixture(8192,false);b[16..24].copy_from_slice(&3u64.to_le_bytes());
  string(&mut b,"general.license");b.extend(8u32.to_le_bytes());string(&mut b,"apache-2.0");
  let m=inspect_bytes(&b).unwrap();assert_eq!(m.declared_license.as_deref(),Some("apache-2.0"));
  assert_eq!(inspect_bytes(&fixture(8192,false)).unwrap().declared_license,None);
 }
 #[test]fn duplicate_key(){assert!(inspect_bytes(&fixture(8192,true)).is_err());}
 #[test]fn truncation(){let b=fixture(8192,false);assert!(inspect_bytes(&b[..b.len()-1]).is_err());}
 #[test]fn refuses_unknown_and_small(){assert!(admit(None,8192).is_err());assert!(admit(Some(4096),8192).is_err());assert!(admit(Some(32768),4096).is_err());}
}
