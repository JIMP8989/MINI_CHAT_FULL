/* Pure conversation operations; no persistence or mutation of original history. */
(function(root){"use strict";
function branch(chat,id,index,replacement){
 if(!chat||!Array.isArray(chat.messages)||!Number.isInteger(index)||index<0||index>=chat.messages.length||chat.messages[index].role!=="user")throw Error("Selecciona un turno de usuario");
 const messages=chat.messages.slice(0,index+1).map(m=>({role:m.role,content:m.content}));
 if(replacement!==undefined){
  if(typeof replacement!=="string"||!replacement.trim()||new TextEncoder().encode(replacement).length>512*1024)throw Error("Mensaje editado inválido");
  messages[index].content=replacement.trim();
 }
 return {id,title:("Rama: "+chat.title).slice(0,100),messages};
}
function lastUser(chat){return chat?.messages?.findLastIndex(m=>m.role==="user")??-1;}
// UI-level validation. The backend remains the authority for admission and budgets.
function profileIssue({context,nativeContext,gpu,layers,blockCount}){
 if(!Number.isSafeInteger(context)||context<8192)return "El contexto debe ser de al menos 8192 tokens.";
 if(Number.isSafeInteger(nativeContext)&&nativeContext<context)return "El contexto solicitado supera el contexto nativo declarado.";
 if(gpu&&(!Number.isSafeInteger(layers)||layers<1||layers>128))return "GPU híbrida requiere entre 1 y 128 capas.";
 if(gpu&&Number.isSafeInteger(blockCount)&&blockCount>0&&layers>blockCount+1)return "Las capas GPU superan las capas declaradas del modelo.";
 return "";
}
function hasDraft(text){return typeof text==="string"&&text.trim().length>0;}
const api={branch,lastUser,profileIssue,hasDraft};if(typeof module!=="undefined"&&module.exports)module.exports=api;else root.MiniConversation=api;
})(globalThis);

