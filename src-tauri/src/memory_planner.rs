//! Informational dense-attention F16 planning; never an admission certificate.
//! No extrapolation to recurrent, MoE, unspecified geometry or quantized KV.
use crate::engine::{Model,Profile};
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
#[derive(Serialize,Debug)]
pub struct HybridEstimate{
 pub host_estimate_bytes:u64,pub gpu_weight_budget_bytes:u64,pub gpu_kv_bytes:u64,pub gpu_allowance_bytes:u64,
 pub gpu_estimate_bytes:u64,pub repeating_gpu_layers:u64,pub available_ram_bytes:u64,pub available_commit_bytes:u64,
 pub available_vram_bytes:u64,pub gpu_name:String,pub fits_estimate:bool,
 /// Largest candidate within the same snapshot, including an extra free-VRAM reserve.
 /// None means no candidate with at least one repeating layer is estimated to fit.
 pub suggested_gpu_layers:Option<u32>,pub suggested_gpu_estimate_bytes:Option<u64>,
 pub suggestion_reserve_bytes:u64
}
const GPU_ALLOWANCE:u64=512*1024*1024;
const SUGGESTION_RESERVE:u64=256*1024*1024;

fn suggest_layers(base:&Estimate,layers:u64,blocks:&[(u32,u64)],other:u64,vram:u64)->Result<(Option<u32>,Option<u64>),String>{
 // Called only after full layout validation. One observed snapshot, no model load.
 if !base.fits_estimate{return Ok((None,None))}
 let Some(budget)=vram.checked_sub(SUGGESTION_RESERVE) else{return Ok((None,None))};
 let mut bytes=other.checked_add(GPU_ALLOWANCE).ok_or("Overflow presupuesto GPU")?;
 let mut result=(None,None);
 // b13171 offloads the output first; start at 2 to include a repeating layer.
 let kv_per_layer=base.kv_bytes/layers;
 for (i,(_,weight)) in blocks.iter().rev().take(127).enumerate(){
  bytes=bytes.checked_add(*weight).and_then(|n|n.checked_add(kv_per_layer)).ok_or("Overflow presupuesto GPU")?;
  if bytes>budget{break}
  result=(Some((i+2) as u32),Some(bytes));
 }
 Ok(result)
}
/// Pinned b13171 assigns the output layer at n_layer_all, then the last N-1 repeating layers.
/// The complete non-block payload is allowed on GPU conservatively; host keeps the full CPU estimate.
/// Weight bytes are encoded sizes rather than measured device allocations.
fn hybrid_calculate(base:Estimate,layers:u64,requested:u32,blocks:&[(u32,u64)],other:u64,payload:u64,gpu_name:String,vram:u64)->Result<HybridEstimate,String>{
 if layers==0||layers>512||requested==0||u64::from(requested)>layers+1||blocks.len()!=layers as usize{
  return Err("Geometría de offload no incluida en la estimación".into())
 }
 let mut sum=other;
 for (i,(index,bytes)) in blocks.iter().enumerate(){
  if *index!=i as u32||*bytes==0{return Err("Inventario de bloques no verificado".into())}
  sum=sum.checked_add(*bytes).ok_or("Overflow de pesos")?;
 }
 if sum!=payload||payload>base.weights_bytes||base.kv_bytes%layers!=0{return Err("Inventario de pesos/KV inconsistente".into())}
 let repeating=u64::from(requested).saturating_sub(1).min(layers);
 let weights=blocks.iter().skip((layers-repeating) as usize).try_fold(other,|a,(_,bytes)|a.checked_add(*bytes)).ok_or("Overflow de pesos GPU")?;
 let kv=(base.kv_bytes/layers).checked_mul(repeating).ok_or("Overflow KV GPU")?;
 let allowance=GPU_ALLOWANCE;
 let estimate=weights.checked_add(kv).and_then(|n|n.checked_add(allowance)).ok_or("Overflow memoria GPU")?;
 let (suggested_gpu_layers,suggested_gpu_estimate_bytes)=suggest_layers(&base,layers,blocks,other,vram)?;
 Ok(HybridEstimate{host_estimate_bytes:base.estimate_bytes,gpu_weight_budget_bytes:weights,gpu_kv_bytes:kv,
  gpu_allowance_bytes:allowance,gpu_estimate_bytes:estimate,repeating_gpu_layers:repeating,available_ram_bytes:base.available_ram_bytes,
  available_commit_bytes:base.available_commit_bytes,available_vram_bytes:vram,gpu_name,fits_estimate:base.fits_estimate&&estimate<=vram,suggested_gpu_layers,suggested_gpu_estimate_bytes,suggestion_reserve_bytes:SUGGESTION_RESERVE})
}
pub fn estimate_hybrid(m:&Model,p:&Profile)->Result<HybridEstimate,String>{
 p.validate()?;
 if !p.gpu||p.quant_kv{return Err("Estimación híbrida sólo para GPU con KV F16; KV cuantizado requiere medición".into())}
 if m.tensor_layout_status.as_deref()!=Some("supported_layout_checked"){return Err("Layout tensorial completo no verificado".into())}
 let base=estimate(m,p.context)?;
 let layers=m.block_count.ok_or("Capas desconocidas")?;
 let payload=m.stored_tensor_bytes.ok_or("Pesos almacenados no verificados")?;
 let other=m.stored_nonblock_bytes.ok_or("Pesos fuera de bloque desconocidos")?;
 let mut devices=crate::gpu_probe::capture()?;
 if devices.len()!=1{return Err("Estimación GPU requiere una única NVIDIA observada".into())}
 let gpu=devices.pop().ok_or("VRAM no observada")?;
 hybrid_calculate(base,layers,p.layers,&m.stored_block_bytes,other,payload,gpu.name,gpu.free_bytes)
}
#[cfg(test)]mod tests{
 use super::*;
 #[test]fn hybrid_uses_explicit_blocks_and_separate_observations(){
  let base=calculate(2<<30,8192,2,8,128,128,16<<30,16<<30).unwrap();
  let expected_kv=base.kv_bytes/2;
  let h=hybrid_calculate(base,2,2,&[(0,1<<29),(1,1<<29)],1<<29,3<<29,"GPU LAB".into(),4<<30).unwrap();
  assert_eq!(h.repeating_gpu_layers,1);assert_eq!(h.gpu_weight_budget_bytes,1<<30);assert_eq!(h.gpu_kv_bytes,expected_kv);assert!(h.fits_estimate);
 }
 #[test]fn hybrid_refuses_missing_geometry_and_low_vram(){
  let base=||calculate(2<<30,8192,2,8,128,128,16<<30,16<<30).unwrap();
  assert!(hybrid_calculate(base(),2,2,&[(0,1<<29)],1<<29,1<<30,"GPU".into(),4<<30).is_err());
  let h=hybrid_calculate(base(),2,2,&[(0,1<<29),(1,1<<29)],1<<29,3<<29,"GPU".into(),1<<29).unwrap();
  assert!(!h.fits_estimate);assert_eq!(h.repeating_gpu_layers,1);
 }
 #[test]fn suggestions_respect_full_count_reserve_and_host_budget(){
  let base=||calculate(2<<30,8192,2,8,128,128,16<<30,16<<30).unwrap();
  let blocks=[(0,1<<29),(1,1<<29)];
  let full=hybrid_calculate(base(),2,1,&blocks,1<<29,3<<29,"GPU".into(),4<<30).unwrap();
  assert_eq!(full.suggested_gpu_layers,Some(3));
  let full_estimate=full.suggested_gpu_estimate_bytes.unwrap();
  let partial=hybrid_calculate(base(),2,1,&blocks,1<<29,3<<29,"GPU".into(),full_estimate+SUGGESTION_RESERVE-1).unwrap();
  assert_eq!(partial.suggested_gpu_layers,Some(2));
  let no_fit=hybrid_calculate(base(),2,1,&blocks,1<<29,3<<29,"GPU".into(),1<<30).unwrap();
  assert_eq!(no_fit.suggested_gpu_layers,None);
  assert_eq!(no_fit.suggested_gpu_estimate_bytes,None);
  let host_limited=calculate(2<<30,8192,2,8,128,128,1<<30,16<<30).unwrap();
  assert_eq!(hybrid_calculate(host_limited,2,1,&blocks,1<<29,3<<29,"GPU".into(),4<<30).unwrap().suggested_gpu_layers,None);
 }
 #[test]fn suggestion_never_exceeds_profile_layer_limit(){
  let base=calculate(1<<30,8192,128,1,1,1,16<<30,16<<30).unwrap();
  let blocks:Vec<(u32,u64)>=(0..128).map(|i|(i,1024)).collect();
  assert_eq!(hybrid_calculate(base,128,1,&blocks,0,128*1024,"GPU".into(),4<<30).unwrap().suggested_gpu_layers,Some(128));
 }
 #[test]fn gqa(){let e=calculate(1<<30,8192,32,8,128,128,16<<30,16<<30).unwrap();assert_eq!(e.kv_bytes,1<<30);assert!(e.fits_estimate);}
 #[test]fn granite_dense_8k_estimate(){let e=calculate(2_244_011_552,8192,40,8,64,64,16<<30,16<<30).unwrap();assert_eq!(e.kv_bytes,671_088_640);assert!(e.fits_estimate);}
 #[test]fn commit_is_separate(){assert!(!calculate(1<<30,8192,32,8,128,128,16<<30,1<<30).unwrap().fits_estimate);}
 #[test]fn invalid_geometry_and_overflow(){assert!(calculate(1,4096,32,8,128,128,1,1).is_err());assert!(calculate(u64::MAX,8192,32,8,128,128,1,1).is_err());assert!(calculate(1,8192,0,8,128,128,1,1).is_err());}
}
