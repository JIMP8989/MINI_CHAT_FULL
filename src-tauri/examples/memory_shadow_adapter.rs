//! Lab-only stdin/stdout adapter for the canonical memory implementation.
//! cargo build --locked --example memory_shadow_adapter
//! No network, database, UI, application profile or mutation.
#[allow(dead_code)]
#[path="../src/memory_intelligence.rs"]
mod memory_intelligence;
use serde_json::{json,Value};
use std::io::{self,BufRead,Write};
fn run(v:Value)->Result<Value,String>{
 let source=v["source"].as_str().ok_or("source must be text")?;
 match v["op"].as_str(){
  Some("lookup")=>{
   let enabled=v["enabled"].as_bool().ok_or("enabled must be boolean")?;
   let notes:Vec<(String,String)>=serde_json::from_value(v["notes"].clone()).map_err(|e|e.to_string())?;
   if notes.len()>2000{return Err("too many synthetic notes".into())}
   Ok(json!(memory_intelligence::shadow_lookup(source,enabled,&notes)))
  },
  Some("config")=>Ok(json!({"system":memory_intelligence::EXTRACT_SYSTEM,"schema":memory_intelligence::extraction_schema(),"tokens":memory_intelligence::EXTRACTION_TOKENS})),
  Some("sources")=>Ok(json!(memory_intelligence::extraction_sources(source)?)),
  Some("parse")=>{
   let raw=v["raw"].as_str().ok_or("raw response missing")?;
   let (p,t)=memory_intelligence::extraction_report(source,raw)?;
   Ok(json!({"proposals":p,"stats":t}))
  },
  Some("fallback")=>Ok(json!(memory_intelligence::explicit_fallback(source))),
  _=>Err("unknown operation".into())
 }
}
fn main()->io::Result<()>{
 let stdin=io::stdin();let mut out=io::stdout().lock();
 for line in stdin.lock().lines(){
  let line=line?;
  let result=match serde_json::from_str::<Value>(&line).map_err(|e|e.to_string()).and_then(run){
   Ok(r)=>json!({"result":r}),Err(e)=>json!({"error":e})
  };
  writeln!(out,"{result}")?;out.flush()?;
 }
 Ok(())
}
