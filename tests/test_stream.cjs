"use strict";
const test=require("node:test"), assert=require("node:assert/strict");
const {create}=require("../frontend/stream.js");
const done={kind:"done",data:{finish_reason:"stop"}};
const budget={kind:"budget",data:{prompt_tokens:12,output_limit:128}};
const metrics={kind:"metrics",data:{ttft_ms:1,elapsed_ms:2,completion_tokens:1,tokens_per_second:500,decode_tokens_per_second:null}};
function complete(s){s.receive(budget);s.receive(metrics);s.receive(done);}
test("terminal before invoke return",async()=>{const s=create(50,()=>{});complete(s);assert.deepEqual(await s.join(Promise.resolve()),done.data);s.close();});
test("terminal after invoke return",async()=>{const s=create(100,()=>{});const p=s.join(Promise.resolve());setTimeout(()=>complete(s),5);assert.deepEqual(await p,done.data);s.close();});
test("missing terminal rejects",async()=>{const s=create(5,()=>{});await assert.rejects(s.join(Promise.resolve()),/sin evento final/);s.close();});
test("invoke failure is not success",async()=>{const s=create(50,()=>{});complete(s);await assert.rejects(s.join(Promise.reject(Error("failed"))),/failed/);s.close();});
test("late tokens ignored after terminal",()=>{let seen=0;const s=create(50,e=>{if(e.kind==="token")seen++;});s.receive(budget);s.receive({kind:"token",data:"á"});s.receive(metrics);s.receive(done);s.receive({kind:"token",data:"x"});assert.equal(seen,1);s.close();});

test("close settles outstanding terminal wait",async()=>{const s=create(1000,()=>{});const p=s.join(Promise.resolve());await Promise.resolve();s.close();await assert.rejects(p,/cerrado/);});
test("handler failure rejects despite Done",async()=>{const s=create(50,()=>{throw Error("handler");});s.receive(budget);s.receive({kind:"token",data:"x"});s.receive(done);await assert.rejects(s.join(Promise.resolve()),/handler/);});
test("invalid terminal rejects",async()=>{const s=create(50,()=>{});s.receive({kind:"done",data:{}});await assert.rejects(s.join(Promise.resolve()),/Terminal inválido/);});
test("double join rejected",async()=>{const s=create(50,()=>{});complete(s);await s.join(Promise.resolve());await assert.rejects(s.join(Promise.resolve()),/ya unido/);});


test("coalesces token painting to one frame",()=>{
 const {frameBatch}=require("../frontend/stream.js");
 const frames=new Map();let id=0,paint=0;
 const batch=frameBatch(()=>paint++,fn=>{frames.set(++id,fn);return id;},key=>frames.delete(key));
 for(let i=0;i<500;i++)batch.schedule();
 assert.equal(frames.size,1);assert.equal(paint,0);
 const [key,fn]=frames.entries().next().value;frames.delete(key);fn();
 assert.equal(paint,1);batch.schedule();assert.equal(frames.size,1);
 batch.flush();assert.equal(paint,2);assert.equal(frames.size,0);batch.close();
});
test("terminal flush paints pending text and close cancels stale display work",()=>{
 const {frameBatch}=require("../frontend/stream.js");
 let source="",display="",callback=null,lastCancelled=null;
 const batch=frameBatch(()=>display=source,fn=>{callback=fn;return 0;},id=>{lastCancelled=id;});
 source+="abc";batch.schedule();source+="def";batch.flush();
 assert.equal(display,"abcdef");assert.equal(lastCancelled,0);
 source+="ghi";batch.schedule();batch.close();callback();
 assert.equal(display,"abcdef");
});

test("unknown event cannot be acknowledged as complete",async()=>{
 const s=create(50,()=>{});s.receive(budget);s.receive({kind:"unknown",data:"x"});s.receive(metrics);s.receive(done);
 await assert.rejects(s.join(Promise.resolve()),/Evento desconocido/);
});
test("stream rejects non-string token payload without painting it",async()=>{
 const seen=[];const s=create(50,e=>seen.push(e));s.receive(budget);s.receive({kind:"token",data:{text:"x"}});s.receive(metrics);s.receive(done);
 await assert.rejects(s.join(Promise.resolve()),/Fragmento inválido/);assert.deepEqual(seen,[budget]);
});
test("stream requires budget before content",async()=>{
 const s=create(50,()=>{});s.receive({kind:"token",data:"x"});complete(s);
 await assert.rejects(s.join(Promise.resolve()),/Presupuesto ausente/);
});
test("stream rejects duplicated budget",async()=>{
 const s=create(50,()=>{});s.receive(budget);complete(s);
 await assert.rejects(s.join(Promise.resolve()),/Presupuesto duplicado/);
});
test("stream requires metrics before terminal",async()=>{
 const s=create(50,()=>{});s.receive(budget);s.receive(done);
 await assert.rejects(s.join(Promise.resolve()),/Métricas ausentes/);
});
test("stream rejects terminal reason outside native stop or length",async()=>{
 const s=create(50,()=>{});s.receive(budget);s.receive(metrics);s.receive({kind:"done",data:{finish_reason:"unknown"}});
 await assert.rejects(s.join(Promise.resolve()),/Terminal inválido/);
});
test("stream enforces metrics completion within output budget",async()=>{
 const s=create(50,()=>{});s.receive(budget);s.receive({...metrics,data:{...metrics.data,completion_tokens:129}});s.receive(done);
 await assert.rejects(s.join(Promise.resolve()),/Métricas inválidas/);
});
test("stream refuses content after metrics before terminal",async()=>{
 const s=create(50,()=>{});s.receive(budget);s.receive(metrics);s.receive({kind:"reasoning",data:"late"});s.receive(done);
 await assert.rejects(s.join(Promise.resolve()),/Evento fuera de orden/);
});
test("invalid budget is rejected",async()=>{
 const s=create(50,()=>{});s.receive({...budget,data:{prompt_tokens:-1,output_limit:128}});s.receive(metrics);s.receive(done);
 await assert.rejects(s.join(Promise.resolve()),/Presupuesto inválido/);
});
test("metrics must have a confirmed token count and nonnegative finite rates",async()=>{
 for(const data of [{...metrics.data,completion_tokens:null},{...metrics.data,tokens_per_second:-1},{...metrics.data,ttft_ms:3}]){
  const s=create(50,()=>{});s.receive(budget);s.receive({kind:"metrics",data});s.receive(done);
  await assert.rejects(s.join(Promise.resolve()),/Métricas inválidas/);
 }
});

const {loadProgress}=require("../frontend/stream.js");
test("loading channel correlates operation and reports only actual bytes read",()=>{
 const seen=[];const p=loadProgress("mine",s=>seen.push(s));
 const emit=(stage,bytes_read=null,bytes_total=null,operation_id="mine")=>p.receive({stage,bytes_read,bytes_total,operation_id});
 assert.equal(emit("validating_model",null,null,"other"),false);
 assert.equal(emit("validating_model"),true);
 assert.equal(emit("hashing_model",0,100),true);
 assert.equal(emit("hashing_model",40,100),true);
 assert.match(seen.at(-1),/40% del archivo leído/);
 assert.equal(emit("hashing_model",40,100),false);
 assert.equal(emit("hashing_model",20,100),false);
 assert.equal(emit("hashing_model",80,99),false);
 assert.equal(emit("hashing_model",101,100),false);
 assert.equal(emit("hashing_model",100,100),true);
 assert.equal(emit("verifying_runtime"),true);
 assert.equal(emit("hashing_model",100,100),false);
 assert.equal(emit("switching_model"),true);
 assert.equal(emit("starting_engine"),true);
 assert.equal(emit("persisting_catalog"),true);
 assert.ok(!seen.some(s=>s.includes("Modelo disponible")));
 p.close();assert.equal(emit("starting_engine"),false);assert.equal(seen.length,8);
});
test("loading channel ignores unknown phases and nonnumeric counters",()=>{
 const seen=[];const p=loadProgress("op",s=>seen.push(s));
 for(const event of [null,{operation_id:"op",stage:"ready"},{operation_id:"op",stage:"hashing_model",bytes_read:"1",bytes_total:4},{operation_id:"op",stage:"hashing_model",bytes_read:1,bytes_total:0},{operation_id:"op",stage:"starting_engine",bytes_read:1,bytes_total:4}]){
  assert.equal(p.receive(event),false);
 }
 assert.deepEqual(seen,[]);
});

test("loading progress callback exposes only validated native stage and bytes",()=>{
 const seen=[];const p=loadProgress("op",(message,e)=>seen.push({message,...e}));
 p.receive({operation_id:"op",stage:"validating_model",bytes_read:null,bytes_total:null});
 p.receive({operation_id:"op",stage:"hashing_model",bytes_read:10,bytes_total:20});
 p.receive({operation_id:"op",stage:"starting_engine",bytes_read:null,bytes_total:null});
 assert.equal(seen.length,3);assert.equal(seen[1].bytes_read,10);assert.equal(seen[1].bytes_total,20);
 assert.equal(seen[2].bytes_read,null);assert.equal(seen[2].stage,"starting_engine");
});

test("memory count is native and bounded",async()=>{
 for(const value of [-1,33,1.5,"1",null]){
  const s=create(50,()=>{});s.receive({...budget,data:{...budget.data,memory_notes:value}});s.receive(metrics);s.receive(done);
  await assert.rejects(s.join(Promise.resolve()),/Presupuesto inválido/);
 }
 let observed;const s=create(50,e=>{if(e.kind==="budget")observed=e.data.memory_notes});
 s.receive({...budget,data:{...budget.data,memory_notes:2}});s.receive(metrics);s.receive(done);
 await s.join(Promise.resolve());assert.equal(observed,2);
});

test("memory token budget and source identities validated",async()=>{
 const id="4a550860-2179-43a3-9ee3-b7b8e42d8904", valid={...budget.data,memory_notes:1,memory_tokens:100,memory_candidates:2,memory_ids:[id]};
 for(const patch of [{memory_tokens:601},{memory_candidates:0},{memory_ids:[]},{memory_ids:["x"]},{memory_notes:2,memory_ids:[id,id]}]){
  const s=create(50,()=>{});s.receive({...budget,data:{...valid,...patch}});s.receive(metrics);s.receive(done);await assert.rejects(s.join(Promise.resolve()),/Presupuesto/);
 }
 const s=create(50,()=>{});s.receive({...budget,data:valid});s.receive(metrics);s.receive(done);await s.join(Promise.resolve());
});
