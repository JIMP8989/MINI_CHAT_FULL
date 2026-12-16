/* Terminal channel and successful invocation are both required. */
(function(root){
"use strict";
function create(waitMs,onEvent){
 if(!Number.isFinite(waitMs)||waitMs<0||typeof onEvent!=="function")throw Error("Configuración de canal inválida");
 let terminal=null,closed=false,joined=false,failure=null,notify=null,timer=null;
 let budget=null,metricsSeen=false;
 const integer=(v)=>Number.isSafeInteger(v)&&v>=0;
 const rate=(v)=>v===null||(Number.isFinite(v)&&v>=0);
 const object=(v)=>v!==null&&typeof v==="object"&&!Array.isArray(v);
 function fail(error){failure=error instanceof Error?error:Error(String(error));if(notify)notify(); }
 function receive(event){
  if(closed||terminal||failure)return;
  if(!event||typeof event.kind!=="string"){fail(Error("Evento inválido"));return;}
  const d=event.data;
  // Mirrors engine::ChatEvent and its emission order, not the upstream SSE shapes.
  // Only the native engine computes token counts; this boundary rejects inconsistent data.
  if(event.kind==="done"){
   if(!object(d)||!["stop","length"].includes(d.finish_reason)){fail(Error("Terminal inválido"));return;}
   if(!budget){fail(Error("Presupuesto ausente"));return;}
   if(!metricsSeen){fail(Error("Métricas ausentes"));return;}
   terminal=d;if(notify)notify();return;
  }
  if(!["budget","token","reasoning","metrics"].includes(event.kind)){fail(Error("Evento desconocido"));return;}
  if(event.kind==="budget"){
   if(budget){fail(Error("Presupuesto duplicado"));return;}
   if(!object(d)||!integer(d.prompt_tokens)||d.prompt_tokens===0||!integer(d.output_limit)||d.output_limit<1||d.output_limit>4096||(d.memory_notes!==undefined&&(!integer(d.memory_notes)||d.memory_notes>32))){fail(Error("Presupuesto inválido"));return;}
   if(d.memory_tokens!==undefined||d.memory_candidates!==undefined||d.memory_ids!==undefined){
    if(!integer(d.memory_tokens)||d.memory_tokens>600||!integer(d.memory_candidates)||d.memory_candidates>32||!integer(d.memory_notes)||d.memory_notes>d.memory_candidates||
       !Array.isArray(d.memory_ids)||d.memory_ids.length!==d.memory_notes||new Set(d.memory_ids).size!==d.memory_ids.length||
       d.memory_ids.some(id=>typeof id!=="string"||!(/^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/).test(id))||(d.memory_notes===0&&d.memory_tokens!==0)){
      fail(Error("Presupuesto de memoria inválido"));return;
    }
   }
   budget=d;
  }else{
   if(!budget){fail(Error("Presupuesto ausente"));return;}
   if(metricsSeen){fail(Error("Evento fuera de orden"));return;}
   if(event.kind==="metrics"){
    if(!object(d)||!integer(d.elapsed_ms)||!(d.ttft_ms===null||(integer(d.ttft_ms)&&d.ttft_ms<=d.elapsed_ms))||
       !integer(d.completion_tokens)||d.completion_tokens>budget.output_limit||!rate(d.tokens_per_second)||!rate(d.decode_tokens_per_second)){
     fail(Error("Métricas inválidas"));return;
    }
    metricsSeen=true;
   }else if(typeof d!=="string"||!d.length){fail(Error("Fragmento inválido"));return;}
  }
  try{onEvent(event);}catch(e){fail(e);}
 }
 async function join(invocation){
  if(joined)throw Error("Canal ya unido");joined=true;
  await invocation;
  if(failure)throw failure;if(closed)throw Error("Canal cerrado");
  if(terminal)return terminal;
  return new Promise((resolve,reject)=>{
   notify=()=>{clearTimeout(timer);notify=null;if(failure)reject(failure);else if(closed)reject(Error("Canal cerrado"));else resolve(terminal);};
   timer=setTimeout(()=>{closed=true;notify=null;reject(Error("Canal sin evento final"));},waitMs);
  });
 }
 function close(){closed=true;if(notify)notify();clearTimeout(timer);}
 return {receive,join,close};
}
// Coalesce display work without touching the ordered stream protocol.
// The injected scheduler makes batching and terminal flush deterministic in tests.
function frameBatch(render,request,cancel){
 let handle=null,closed=false;
 function schedule(){
  if(closed||handle!==null)return;
  handle=request(()=>{handle=null;if(!closed)render();});
 }
 function flush(){
  if(closed)return;
  if(handle!==null){cancel(handle);handle=null;}
  render();
 }
 function close(){
  closed=true;if(handle!==null){cancel(handle);handle=null;}
 }
 return {schedule,flush,close};
}
// Loading is informative, independent of the chat terminal protocol. The
// promise result, not a progress message, establishes a loaded model.
function loadProgress(operationId,onText){
 const stages=[
  ["validating_model","Validando modelo GGUF…"],
  ["hashing_model","Calculando SHA-256 local…"],
  ["verifying_runtime","Verificando integridad del motor…"],
  ["switching_model","Preparando sustitución del motor…"],
  ["starting_engine","Iniciando motor; esperando confirmación nativa…"],
  ["persisting_catalog","Registrando resultado de carga…"]
 ];
 let last=-1,read=-1,total=null,closed=false;
 return {
  receive(event){
   if(closed||!event||event.operation_id!==operationId)return false;
   const index=stages.findIndex(s=>s[0]===event.stage);
   if(index<0||index<last)return false;
   let message=stages[index][1];
   if(index===1){
    const a=event.bytes_read,b=event.bytes_total;
    if(!Number.isSafeInteger(a)||!Number.isSafeInteger(b)||b<=0||a<0||a>b||a<read||(total!==null&&total!==b))return false;
    if(index===last&&a===read)return false;
    read=a;total=b;
    message+=" "+Math.floor(a/b*100)+"% del archivo leído";
   }else if(event.bytes_read!==null||event.bytes_total!==null||index===last)return false;
   last=index;onText(message,{stage:event.stage,bytes_read:event.bytes_read,bytes_total:event.bytes_total});return true;
  },
  close(){closed=true;}
 };
}
const api={create,frameBatch,loadProgress};if(typeof module!=="undefined"&&module.exports)module.exports=api;else root.MiniStream=api;
})(globalThis);

