//! Informational dense-attention CPU/F16 estimate; never an admission certificate.
//! Do not extrapolate hybrid, recurrent, MoE or unspecified geometry.
use crate::engine::Model;
use serde::Serialize;
#[derive(Serialize,Debug)]
pub struct Estimate{pub weights_bytes:u64,pub kv_bytes:u64,pub allowance_bytes:u64,pub estimate_bytes:u64,pub available_ram_bytes:u64,pub available_commit_bytes:u64,pub fits_estimate:bool}
fn calculate(weights:u64,context:u32,layers:u64,heads:u64,k:u64,v:u64,ram:u64,commit:u64)->Result<Estimate,String>{
 if !(8192..=32768).contains(&context)||weights==0||[layers,heads,k,v].contains(&0)||layers>512||heads>512||k>8192||v>8192{return Err("Geometría fuera de límites".into())}
 let padded=u64::from(context).div_ceil(256)*256;
 let kv=padded.checked_mul(layers).and_then(|n|n.checked_mul(heads)).and_then(|n|n.checked_mul(k+v)).and_then(|n|n.checked_mul(2)).ok_or("Overflow KV")?;
 let allowance=1536*1024*1024u64;
 let total=weights.checked_add(kv).and_then(|n|n.checked_add(allowance)).ok_or("Overflow memoria")?;
 Ok(Estimate{weights_bytes:weights,kv_bytes:kv,allowance_bytes:allowance,estimate_bytes:total,available_ram_bytes:ram,available_commit_bytes:commit,fits_estimate:total<=ram&&total<=commit})
}
pub fn estimate(m:&Model,context:u32)->Result<Estimate,String>{
 crate::gguf::admit(m.native_context,context)?;
 if !matches!(m.architecture.as_deref(),Some("llama"|"qwen2"|"qwen3"|"granite")){return Err("Arquitectura no incluida en estimación F16 densa".into())}
 let layers=m.block_count.ok_or("Capas desconocidas")?;
 let heads=m.attention_heads.ok_or("Cabezas desconocidas")?;
 let kv=m.kv_heads.ok_or("Cabezas KV desconocidas")?;
 if heads==0||kv==0||heads%kv!=0{return Err("Geometría GQA no verificada".into())}
 let embedding=m.embedding_length.ok_or("Embedding desconocido")?;
 if embedding==0||embedding%heads!=0{return Err("Dimensiones desconocidas".into())}
 let default=embedding/heads;
 let mem=crate::resources::capture()?;
 calculate(m.bytes,context,layers,kv,m.key_length.unwrap_or(default),m.value_length.unwrap_or(default),mem.physical_available_bytes,mem.commit_available_bytes)
}
#[cfg(test)]mod tests{
 use super::*;
 #[test]fn gqa(){let e=calculate(1<<30,8192,32,8,128,128,16<<30,16<<30).unwrap();assert_eq!(e.kv_bytes,1<<30);assert!(e.fits_estimate);}
 #[test]fn granite_dense_8k_estimate(){let e=calculate(2_244_011_552,8192,40,8,64,64,16<<30,16<<30).unwrap();assert_eq!(e.kv_bytes,671_088_640);assert!(e.fits_estimate);}
 #[test]fn commit_is_separate(){assert!(!calculate(1<<30,8192,32,8,128,128,16<<30,1<<30).unwrap().fits_estimate);}
 #[test]fn invalid_geometry_and_overflow(){assert!(calculate(1,4096,32,8,128,128,1,1).is_err());assert!(calculate(u64::MAX,8192,32,8,128,128,1,1).is_err());assert!(calculate(1,8192,0,8,128,128,1,1).is_err());}
}
