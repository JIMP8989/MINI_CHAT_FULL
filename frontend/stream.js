/* Terminal channel and successful invocation are both required. */
(function(root){
"use strict";
function create(waitMs,onEvent){
 if(!Number.isFinite(waitMs)||waitMs<0||typeof onEvent!=="function")throw Error("Configuración de canal inválida");
 let terminal=null,closed=false,joined=false,failure=null,notify=null,timer=null;
 function fail(error){failure=error instanceof Error?error:Error(String(error));if(notify)notify(); }
 function receive(event){
  if(closed||terminal||failure)return;
  if(!event||typeof event.kind!=="string"){fail(Error("Evento inválido"));return;}
  if(event.kind==="done"){
   if(!event.data||typeof event.data.finish_reason!=="string"||!event.data.finish_reason){fail(Error("Terminal inválido"));return;}
   terminal=event.data;if(notify)notify();return;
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
const api={create,frameBatch};if(typeof module!=="undefined"&&module.exports)module.exports=api;else root.MiniStream=api;
})(globalThis);

