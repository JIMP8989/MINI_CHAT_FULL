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
const api={branch,lastUser};if(typeof module!=="undefined"&&module.exports)module.exports=api;else root.MiniConversation=api;
})(globalThis);
