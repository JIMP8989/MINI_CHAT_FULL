/* Terminal channel event is authoritative; invoke completion is also required.
 * Independent order, bounded wait, no success on EOF or timeout. */
(function(root){
"use strict";
function create(waitMs,onEvent){
 let terminal=null,closed=false,notify=null,timer=null;
 function receive(event){
  if(closed||terminal)return;
  if(!event||typeof event.kind!=="string")return;
  if(event.kind==="done"){
   if(!event.data||typeof event.data.finish_reason!=="string"||!event.data.finish_reason)return;
   terminal=event.data;if(notify)notify(terminal);return;
  }
  onEvent(event);
 }
 async function join(invocation){
  await invocation;
  if(closed)throw Error("Canal cerrado");
  if(terminal)return terminal;
  return new Promise((resolve,reject)=>{
   notify=value=>{clearTimeout(timer);notify=null;resolve(value);};
   timer=setTimeout(()=>{notify=null;reject(Error("Canal sin evento final"));},waitMs);
  });
 }
 function close(){closed=true;clearTimeout(timer);notify=null;}
 return {receive,join,close};
}
const api={create};if(typeof module!=="undefined"&&module.exports)module.exports=api;else root.MiniStream=api;
})(globalThis);
