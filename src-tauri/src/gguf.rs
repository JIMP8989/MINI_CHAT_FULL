//! Bounded GGUF v2/v3 metadata reader and selected-file tensor directory screening.
//! Common layouts follow GGML b13171 gguf.cpp / ggml_type_traits; upstream remains
//! authoritative for unknown supported quantizations and actual tensor decoding.
use std::{collections::{HashMap,HashSet},fs::File,io::{BufReader,Read},path::Path};
const LIMIT:u64=128*1024*1024;
const MAX_KEYS:u64=65536;
const MAX_ARRAY:u64=2_000_000;
type R<T>=Result<T,String>;
#[derive(Default,Debug)]
pub struct Metadata {pub pooling_type:Option<u64>,pub architecture:Option<String>,pub declared_license:Option<String>,pub native_context:Option<u64>,pub file_type:Option<u64>,pub block_count:Option<u64>,pub embedding_length:Option<u64>,pub attention_heads:Option<u64>,pub kv_heads:Option<u64>,pub key_length:Option<u64>,pub value_length:Option<u64>}
impl Metadata {
 pub fn chat_issue(&self)->Option<&'static str>{
  match (self.architecture.as_deref(),self.pooling_type){
   (_,Some(4))=>Some("Reranker para ordenar documentos · sin chat"),
   (Some("bert"|"xlm-roberta"|"nomic-bert"|"gemma-embedding"),_)|
   (_,Some(1..=3))=>Some("Encoder para recuperación · sin chat"),
   (_,Some(5..))=>Some("Pooling desconocido · chat no habilitado"),
   _=>None,
  }
 }
}
struct Reader {f:BufReader<File>,pos:u64,end:u64}
impl Reader {
 fn take<const N:usize>(&mut self)->R<[u8;N]>{self.bound(N as u64)?;let mut b=[0;N];self.f.read_exact(&mut b).map_err(|e|e.to_string())?;self.pos+=N as u64;Ok(b)}
 fn bound(&self,n:u64)->R<()>{if n>self.end.saturating_sub(self.pos){Err("Metadatos truncados o fuera del límite".into())}else{Ok(())}}
 fn skip(&mut self,n:u64)->R<()>{self.bound(n)?;self.f.seek_relative(n as i64).map_err(|e|e.to_string())?;self.pos+=n;Ok(())}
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
fn read_metadata(path:&Path)->R<(Metadata,Reader,u64,u64,u64)>{
 let f=File::open(path).map_err(|e|e.to_string())?;let file_size=f.metadata().map_err(|e|e.to_string())?.len();let end=file_size.min(LIMIT);
 // Tokenizer arrays contain many small strings. Skip within the buffer while
 // preserving the original directory bound and logical position.
 let mut r=Reader{f:BufReader::with_capacity(64*1024,f),pos:0,end};
 if &r.take::<4>()?!=b"GGUF"||![2,3].contains(&r.u32()?){return Err("Cabecera GGUF inválida".into())}
 let tensors=r.u64()?;let count=r.u64()?;
 if tensors==0||tensors>MAX_KEYS||count==0||count>MAX_KEYS{return Err("Conteos GGUF no admitidos".into())}
 let mut out=Metadata::default();let mut contexts=HashMap::new();let mut seen=HashSet::new();let mut alignment=32u64;
 for _ in 0..count{
  let key=r.string(true)?.ok_or("Clave ausente")?;
  if !seen.insert(key.clone()){return Err("Clave GGUF duplicada".into())}
  let kind=r.u32()?;
  if key=="general.alignment"{
   if kind!=4{return Err("Tipo de alineación GGUF inválido".into())}
   alignment=u64::from(r.u32()?);
   if !(1..=4096).contains(&alignment)||!alignment.is_power_of_two(){return Err("Alineación GGUF no admitida".into())}
  }
  // The runtime can discover and open sibling shards by itself. Our identity and
  // capacity contract currently covers exactly one file; fail closed on split metadata.
  else if key=="split.count"||key=="split.no"||key=="split.tensors.count"{
   return Err("GGUF dividido: se requiere una identidad verificada de todas las partes; usa un GGUF único".into())
  }
  else if key=="general.type"{
   if kind!=8{return Err("Tipo de modelo GGUF inválido".into())}
   if r.string(true)?.as_deref().is_some_and(|t|t!="model"){return Err("El GGUF no declara un modelo de inferencia independiente".into())}
  }
  else if key=="general.architecture"{if kind!=8{return Err("Arquitectura GGUF inválida".into())}out.architecture=r.string(true)?;}
  else if key=="general.license"&&kind==8{out.declared_license=r.string(true)?.filter(|s|!s.trim().is_empty());}
  else if key.ends_with(".pooling_type"){
   let pooling=r.value(kind,true)?.ok_or("Tipo de pooling GGUF inválido")?;
   contexts.insert(key,pooling);
  }
  else if key=="general.file_type"||[".context_length",".block_count",".embedding_length",".attention.head_count",".attention.head_count_kv",".attention.key_length",".attention.value_length"].iter().any(|suffix|key.ends_with(*suffix)){if let Some(n)=r.value(kind,true)?{if key=="general.file_type"{out.file_type=Some(n)}else{contexts.insert(key,n);}}}
  else{r.value(kind,false)?;}
 }
 if let Some(a)=out.architecture.as_ref(){
  let get=|suffix:&str|contexts.get(&format!("{a}.{suffix}")).copied();
  out.pooling_type=get("pooling_type");
  out.native_context=get("context_length");out.block_count=get("block_count");out.embedding_length=get("embedding_length");
  out.attention_heads=get("attention.head_count");out.kv_heads=get("attention.head_count_kv");
  out.key_length=get("attention.key_length");out.value_length=get("attention.value_length");
 }
 Ok((out,r,tensors,alignment,file_size))
}
pub fn inspect(path:&Path)->R<Metadata>{read_metadata(path).map(|(metadata,_,_,_,_)|metadata)}
#[derive(Debug)]
pub struct Layout{pub complete:bool,pub stored_tensor_bytes:u64,pub block_bytes:Vec<(u32,u64)>,pub nonblock_bytes:u64}
/// Common type block length/encoded bytes, corresponding to pinned GGML definitions.
/// Unsupported-but-known types remain partial; upstream still decides compatibility.
fn block_traits(kind:u32)->Option<(u64,u64)>{
 match kind{0=>Some((1,4)),1|30=>Some((1,2)),2=>Some((32,18)),3=>Some((32,20)),6=>Some((32,22)),7=>Some((32,24)),
 8=>Some((32,34)),10=>Some((256,84)),11=>Some((256,110)),12=>Some((256,144)),13=>Some((256,176)),14=>Some((256,210)),15=>Some((256,292)),
 24=>Some((1,1)),25=>Some((1,2)),26=>Some((1,4)),27|28=>Some((1,8)),_=>None}
}
fn round_up(n:u64,alignment:u64)->R<u64>{n.checked_add(alignment-1).map(|v|v&!(alignment-1)).ok_or("Overflow de alineación GGUF".into())}
fn block_index(name:&str)->Option<u32>{
 let rest=name.strip_prefix("blk.")?;
 let (index,_)=rest.split_once('.')?;
 if index.is_empty()||index.len()>4||!index.bytes().all(|b|b.is_ascii_digit())||(index.len()>1&&index.starts_with('0')){return None}
 index.parse().ok()
}
/// Selected-file preflight: no payload decoding, mapping or engine launch.
pub fn inspect_selected(path:&Path)->R<(Metadata,Layout)>{
 let (metadata,mut r,tensors,alignment,file_size)=read_metadata(path)?;
 let mut seen=HashSet::new();let mut blocks=std::collections::BTreeMap::<u32,u64>::new();
 let mut expected=Some(0u64);let mut previous=None;let mut known_end=0u64;
 let mut complete=true;let mut total=0u64;let mut other=0u64;
 for _ in 0..tensors{
  let name=r.string(true)?.ok_or("Tensor sin nombre")?;
  if name.is_empty()||name.len()>=64||name.contains('\0')||!seen.insert(name.clone()){return Err("Nombre de tensor inválido o duplicado".into())}
  let rank=r.u32()?;
  if !(1..=4).contains(&rank){return Err("Dimensiones tensoriales inválidas".into())}
  let mut dims=[1u64;4];
  for dim in dims.iter_mut().take(rank as usize){*dim=r.u64()?;}
  let elements=dims.iter().try_fold(1u64,|a,&b|if b==0{None}else{a.checked_mul(b)}).ok_or("Geometría tensorial inválida")?;
  if elements>i64::MAX as u64{return Err("Geometría tensorial excede límite".into())}
  let kind=r.u32()?;let offset=r.u64()?;
  // GGML_TYPE_COUNT=44 in b13171; already removed enum values are rejected.
  if kind>=44||matches!(kind,4|5|31|32|33|36|37|38){return Err("Tipo tensorial GGML no admitido".into())}
  if offset%alignment!=0||offset>=file_size||previous.is_some_and(|p|offset<=p)||expected.is_some_and(|p|offset!=p){
   return Err("Offset tensorial inválido".into())
  }
  previous=Some(offset);
  if let Some((block,size))=block_traits(kind){
   if dims[0]%block!=0{return Err("Fila tensorial incompatible con bloque GGML".into())}
   let bytes=(elements/block).checked_mul(size).ok_or("Overflow de tamaño tensorial")?;
   let end=offset.checked_add(bytes).ok_or("Overflow de rango tensorial")?;
   if end>file_size{return Err("Rango tensorial excede archivo".into())}
   expected=Some(offset.checked_add(round_up(bytes,alignment)?).ok_or("Overflow de rango alineado")?);known_end=known_end.max(end);
   total=total.checked_add(bytes).ok_or("Overflow de pesos")?;
   if let Some(block)=block_index(&name){let value=blocks.entry(block).or_default();*value=value.checked_add(bytes).ok_or("Overflow de pesos por bloque")?}
   else{other=other.checked_add(bytes).ok_or("Overflow de pesos fuera de bloque")?;}
  }else{complete=false;expected=None;}
 }
 let data=round_up(r.pos,alignment)?;
 let max_offset=previous.ok_or("Sin tensores")?;
 if data.checked_add(max_offset).is_none_or(|v|v>=file_size)||data.checked_add(known_end).is_none_or(|v|v>file_size){
  return Err("Zona de datos tensoriales truncada".into())
 }
 Ok((metadata,Layout{complete,stored_tensor_bytes:total,block_bytes:blocks.into_iter().collect(),nonblock_bytes:other}))
}
#[cfg(test)]fn inspect_layout(path:&Path)->R<Layout>{inspect_selected(path).map(|(_,layout)|layout)}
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
 fn layout_fixture(kind:u32,dimension:u64,offset:u64,payload:usize)->Vec<u8>{
  let mut b=fixture(8192,false);
  string(&mut b,"blk.0.attn_q.weight");b.extend(1u32.to_le_bytes());b.extend(dimension.to_le_bytes());b.extend(kind.to_le_bytes());b.extend(offset.to_le_bytes());
  let padded=b.len().div_ceil(32)*32;b.resize(padded+payload,0);b
 }
 fn layout_bytes(b:&[u8])->R<Layout>{let p=std::env::temp_dir().join(format!("mini-layout-{}.gguf",uuid::Uuid::new_v4()));std::fs::write(&p,b).unwrap();let r=inspect_layout(&p);std::fs::remove_file(p).unwrap();r}
 #[test]fn known_tensor_layout_checks_payload_and_blocks(){
  let l=layout_bytes(&layout_fixture(0,8,0,32)).unwrap();
  assert!(l.complete);assert_eq!(l.stored_tensor_bytes,32);assert_eq!(l.block_bytes,vec![(0,32)]);
 }
 #[test]fn rejects_invalid_known_tensor_layout(){
  for b in [layout_fixture(0,8,1,64),layout_fixture(12,255,0,160),layout_fixture(0,8,0,16),layout_fixture(44,8,0,32)]{
   assert!(layout_bytes(&b).is_err());
  }
 }
 #[test]fn known_but_unmapped_type_is_not_certified(){
  let l=layout_bytes(&layout_fixture(16,256,0,128)).unwrap();assert!(!l.complete);
 }
 #[test]
 fn chat_screening_respects_architecture_namespace(){
  for (key,pool,blocked) in [("llama.pooling_type",0u32,false),("llama.pooling_type",3,true),
       ("llama.pooling_type",4,true),("llama.pooling_type",99,true),("other.pooling_type",3,false)]{
   let mut b=fixture(8192,false);
   b[16..24].copy_from_slice(&3u64.to_le_bytes());
   string(&mut b,key);
   b.extend(4u32.to_le_bytes());
   b.extend(pool.to_le_bytes());
   let meta=inspect_bytes(&b).unwrap();
   assert_eq!(meta.chat_issue().is_some(),blocked);
   assert_eq!(meta.native_context,Some(8192));
   let i=b.len()-8;
   b[i..i+4].copy_from_slice(&6u32.to_le_bytes());
   assert!(inspect_bytes(&b).is_err());
  }
  let encoder=Metadata{architecture:Some("gemma-embedding".into()),..Default::default()};
  assert!(encoder.chat_issue().is_some());
 }
 #[test]
 fn skips_strings_across_buffer_boundaries(){
  let mut b=fixture(8192,false);
  b[16..24].copy_from_slice(&4u64.to_le_bytes());
  string(&mut b,"tokenizer.ggml.tokens");
  b.extend(9u32.to_le_bytes());
  b.extend(8u32.to_le_bytes());
  b.extend(3u64.to_le_bytes());
  for n in [10,65536,3]{string(&mut b,&"a".repeat(n));}
  string(&mut b,"llama.pooling_type");
  b.extend(4u32.to_le_bytes());
  b.extend(4u32.to_le_bytes());
  assert_eq!(inspect_bytes(&b).unwrap().pooling_type,Some(4));
  b.pop();
  assert!(inspect_bytes(&b).is_err());
 }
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
 #[test]fn rejects_split_metadata_even_in_first_shard(){
  for (key,kind,value) in [("split.count",2u32,2u32),("split.no",2,0),("split.tensors.count",5,120)]{
   let mut b=fixture(8192,false);b[16..24].copy_from_slice(&3u64.to_le_bytes());
   string(&mut b,key);b.extend(kind.to_le_bytes());b.extend(value.to_le_bytes());
   assert!(inspect_bytes(&b).unwrap_err().contains("GGUF dividido"));
   assert!(layout_bytes(&b).unwrap_err().contains("GGUF dividido"));
  }
 }
 #[test]fn rejects_explicit_non_model_type(){
  for t in ["adapter","mmproj",""]{
   let mut b=fixture(8192,false);b[16..24].copy_from_slice(&3u64.to_le_bytes());
   string(&mut b,"general.type");b.extend(8u32.to_le_bytes());string(&mut b,t);
   assert!(inspect_bytes(&b).is_err());
  }
  let mut b=fixture(8192,false);b[16..24].copy_from_slice(&3u64.to_le_bytes());
  string(&mut b,"general.type");b.extend(8u32.to_le_bytes());string(&mut b,"model");
  assert!(inspect_bytes(&b).is_ok());
 }
 #[test]fn duplicate_key(){assert!(inspect_bytes(&fixture(8192,true)).is_err());}
 #[test]fn truncation(){let b=fixture(8192,false);assert!(inspect_bytes(&b[..b.len()-1]).is_err());}
 #[test]fn refuses_unknown_and_small(){assert!(admit(None,8192).is_err());assert!(admit(Some(4096),8192).is_err());assert!(admit(Some(32768),4096).is_err());}
}
