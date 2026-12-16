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
// Readback is evidence only for the identical chat snapshot; a prefix or different
// turn cannot confirm the write. Never normalize content or accept a different ID.
function sameSnapshot(expected,observed){
 if(!expected||!observed||typeof expected.id!=="string"||typeof expected.title!=="string"||
    observed.id!==expected.id||observed.title!==expected.title||
    !Array.isArray(expected.messages)||!Array.isArray(observed.messages)||
    expected.messages.length===0||expected.messages.length!==observed.messages.length)return false;
 for(let i=0;i<expected.messages.length;i++){
  const a=expected.messages[i],b=observed.messages[i];
  if(!a||!b||typeof a.role!=="string"||typeof a.content!=="string"||a.role!==b.role||a.content!==b.content)return false;
 }
 return true;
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
// Explorer can copy a Windows path in quotes; preserve interior spaces/Unicode.
function folderPath(value){
 const text=String(value??"").trim();
 return text.length>=2&&text[0]==='"'&&text.at(-1)==='"'?text.slice(1,-1):text;
}
function hasDraft(text){return typeof text==="string"&&text.trim().length>0;}
// Labels are projections of native events; no guessed metrics or timer-driven phases.
function enginePresentation(phase,busy,ready){
 const label=phase==="loading"?"Cargando modelo":phase==="processing"?"Procesando contexto":
  phase==="generating"?"Generando respuesta":phase==="saving"?"Guardando conversación":
  busy?"Operación en curso":ready?"Motor listo":"Motor local";
 return {label,state:busy?"working":ready?"ready":"empty"};
}
function completionStatus(reason){
 return reason==="length"?"Respuesta guardada · límite de salida alcanzado":"Respuesta guardada";
}
function canSuggest(draft){return !hasDraft(draft);}
function showPagination(offset,count){return offset>0||count>=50;}
// llama.cpp b13171, include/llama.h enum llama_ftype; declared file type, not tensor inspection.
const fileTypes={0:"F32",1:"F16",2:"Q4_0",3:"Q4_1",7:"Q8_0",8:"Q5_0",9:"Q5_1",10:"Q2_K",11:"Q3_K_S",12:"Q3_K_M",13:"Q3_K_L",14:"Q4_K_S",15:"Q4_K_M",16:"Q5_K_S",17:"Q5_K_M",18:"Q6_K",19:"IQ2_XXS",20:"IQ2_XS",21:"Q2_K_S",22:"IQ3_XS",23:"IQ3_XXS",24:"IQ1_S",25:"IQ4_NL",26:"IQ3_S",27:"IQ3_M",28:"IQ2_S",29:"IQ2_M",30:"IQ4_XS",31:"IQ1_M",32:"BF16",36:"TQ1_0",37:"TQ2_0",38:"MXFP4_MOE",39:"NVFP4",40:"Q1_0",41:"Q2_0",42:"F8_E4M3"};
function fileTypeLabel(type){
 if(!Number.isSafeInteger(type)||type<0)return "No declarada";
 return fileTypes[type]??("Tipo GGUF "+type);
}
function fileSizeLabel(bytes){
 if(!Number.isSafeInteger(bytes)||bytes<0)return "No observado";
 return bytes>=1073741824?(bytes/1073741824).toFixed(2)+" GiB":(bytes/1048576).toFixed(1)+" MiB";
}
// Explicit sampler profiles; these are starting points, not model-specific guarantees.
const samplerPresets=Object.freeze({
 precision:Object.freeze({temp:"0.2",topP:"0.9",topK:"40",minP:"0.05",repeatPenalty:"1.05"}),
 balanced:Object.freeze({temp:"0.7",topP:"0.9",topK:"40",minP:"0.05",repeatPenalty:"1.1"}),
 creative:Object.freeze({temp:"0.9",topP:"0.95",topK:"60",minP:"0.05",repeatPenalty:"1.1"})
});
function samplerPreset(key){
 if(!Object.prototype.hasOwnProperty.call(samplerPresets,key))throw Error("Perfil de generación desconocido.");
 return {...samplerPresets[key]};
}
// Explicit user statements only; no model-generated facts, secrets or background inference.
// Return a draft for review, never a persistence operation.
function suggestMemory(text){
 if(typeof text!=="string")return null;
 const t=text.trim();
 if(!t||new TextEncoder().encode(t).length>1024||/[?¿\n]/.test(t)||/contrase(?:ñ|n)a|password|token de acceso|api.?key|clave secreta|tarjeta|código de seguridad|clabe|curp|rfc|pasaporte|bearer |ghp_|github_pat_|sk-|diagn[oó]stico|medicaci[oó]n|alergia|al[eé]rgico|enfermedad/i.test(t)||/(?:[0-9][ .-]*){12}/.test(t))return null;
 const rules=[[/^(?:yo )?(?:prefiero|me gusta|no me gusta|siempre uso)\s+/i,"preferencia"],[/^(?:decidí|he decidido|usaremos|hemos decidido)\s+/i,"decision"],[/^(?:mi proyecto|trabajo en|utilizo)\s+/i,"proyecto"],[/^(?:recuerda que|quiero que recuerdes que)\s+/i,"hecho"]];
 for(const [pattern,category] of rules)if(pattern.test(t)&&t.length>=12)return {text:t,category,importance:3};
 return null;
}
const api={suggestMemory,samplerPreset,branch,sameSnapshot,lastUser,profileIssue,folderPath,hasDraft,enginePresentation,completionStatus,canSuggest,showPagination,fileTypeLabel,fileSizeLabel};if(typeof module!=="undefined"&&module.exports)module.exports=api;else root.MiniConversation=api;
})(globalThis);


