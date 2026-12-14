//! Shared checked context policy; callers count the full rendered chat template.
pub const MARGIN:usize=32;
pub fn budget(prompt:usize,output:u32,context:u32)->Result<usize,String>{
 if prompt==0||!(1..=4096).contains(&output)||!(8192..=32768).contains(&context){return Err("Presupuesto contextual inválido".into())}
 let total=prompt.checked_add(output as usize).and_then(|v|v.checked_add(MARGIN)).ok_or("Overflow de contexto")?;
 if total>context as usize{return Err(format!("Contexto insuficiente: {prompt} entrada + {output} salida + {MARGIN} margen."))}
 Ok(total)
}
#[cfg(test)]mod tests{use super::*;
 #[test]fn exact_boundary(){assert_eq!(budget(7135,1024,8192),Ok(8191));assert_eq!(budget(7136,1024,8192),Ok(8192));assert!(budget(7137,1024,8192).is_err());assert_eq!(budget(8143,16,8192),Ok(8191));assert_eq!(budget(8144,16,8192),Ok(8192));assert!(budget(8145,16,8192).is_err());}
 #[test]fn bounds(){assert!(budget(0,1,8192).is_err());assert!(budget(10,4097,8192).is_err());assert!(budget(10,1,4096).is_err());assert!(budget(usize::MAX,1,8192).is_err());}
}
