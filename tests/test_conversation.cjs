"use strict";
const test=require("node:test"),assert=require("node:assert/strict"),c=require("../frontend/conversation.js");
const chat={id:"old",title:"Test",messages:[{role:"system",content:"s"},{role:"user",content:"a"},{role:"assistant",content:"b"},{role:"user",content:"c"},{role:"assistant",content:"d"}]};
test("regeneration keeps original and removes later turns",()=>{const b=c.branch(chat,"new",c.lastUser(chat));assert.equal(b.id,"new");assert.equal(b.messages.length,4);assert.equal(chat.messages.length,5);b.messages[1].content="x";assert.equal(chat.messages[1].content,"a");});
test("edit earlier turn preserves system and earlier history",()=>{const b=c.branch(chat,"new",1," changed ");assert.deepEqual(b.messages,[{role:"system",content:"s"},{role:"user",content:"changed"}]);});
test("reject assistant index and empty edits",()=>{assert.throws(()=>c.branch(chat,"new",2));assert.throws(()=>c.branch(chat,"new",1," "));});


test("validates model context and GPU layer requests without changing backend authority",()=>{
 const base={context:8192,nativeContext:16384,gpu:false,layers:0,blockCount:28};
 assert.equal(c.profileIssue(base),"");
 assert.match(c.profileIssue({...base,context:4096}),/8192/);
 assert.match(c.profileIssue({...base,context:32768}),/nativo/);
 assert.match(c.profileIssue({...base,gpu:true}),/capas/);
 assert.match(c.profileIssue({...base,gpu:true,layers:30}),/declaradas/);
 assert.equal(c.profileIssue({...base,gpu:true,layers:28}),"");
});
test("draft detection prevents deleting nonblank unsent text",()=>{
 assert.equal(c.hasDraft("   "),false);
 assert.equal(c.hasDraft("¿Unicode?"),true);
 assert.equal(c.hasDraft(null),false);
});
test("engine presentation follows work phases and actual model availability",()=>{
 assert.deepEqual(c.enginePresentation("idle",false,null),{label:"Motor local",state:"empty"});
 assert.deepEqual(c.enginePresentation("idle",false,{}),{label:"Motor listo",state:"ready"});
 assert.deepEqual(c.enginePresentation("processing",true,{}),{label:"Procesando contexto",state:"working"});
 assert.equal(c.enginePresentation("generating",true,{}).label,"Generando respuesta");
 assert.equal(c.enginePresentation("saving",true,{}).label,"Guardando conversación");
 assert.equal(c.enginePresentation("loading",true,null).label,"Cargando modelo");
});
test("completed status is plain language and reports a known output limit",()=>{
 assert.equal(c.completionStatus("stop"),"Respuesta guardada");
 assert.match(c.completionStatus("length"),/límite de salida/);
});
test("suggestions do not replace drafts; pagination is disclosed only when needed",()=>{
 assert.equal(c.canSuggest("  "),true);
 assert.equal(c.canSuggest("preservar este borrador"),false);
 assert.equal(c.showPagination(0,0),false);
 assert.equal(c.showPagination(0,49),false);
 assert.equal(c.showPagination(0,50),true);
 assert.equal(c.showPagination(50,0),true);
});
test("GGUF presentation shows declared type and actual byte-derived size only",()=>{
 assert.equal(c.fileTypeLabel(15),"Q4_K_M");
 assert.equal(c.fileTypeLabel(2),"Q4_0");
 assert.equal(c.fileTypeLabel(0),"F32");
 assert.equal(c.fileTypeLabel(499),"Tipo GGUF 499");
 assert.equal(c.fileTypeLabel(null),"No declarada");
 assert.equal(c.fileTypeLabel(15.5),"No declarada");
 assert.equal(c.fileSizeLabel(1073741824),"1.00 GiB");
 assert.equal(c.fileSizeLabel(104857600),"100.0 MiB");
 assert.equal(c.fileSizeLabel(undefined),"No observado");
});

test("folder path normalizes only Explorer double quotes and exterior whitespace",()=>{
 const {folderPath}=require("../frontend/conversation.js");
 assert.equal(folderPath('  "C:\\Users\\Javier Iván Moya\\Desktop\\MODELOS IA LOCAL"  '),'C:\\Users\\Javier Iván Moya\\Desktop\\MODELOS IA LOCAL');
 assert.equal(folderPath("  C:/GGUF folder  "),"C:/GGUF folder");
 assert.equal(folderPath('""'),"");
 assert.equal(folderPath('"C:/GGUF'),'"C:/GGUF');
});

test("readback requires identical nonempty ID, title and every ordered role/content",()=>{
 const expected={id:"id",title:"Unicode 🧪",messages:[{role:"user",content:"¿Hola?\n"},{role:"assistant",content:"é"}]};
 assert.equal(c.sameSnapshot(expected,structuredClone(expected)),true);
 for(const value of [null,{}, {...expected,id:"other"}, {...expected,title:"Otro"},
  {...expected,messages:[]}, {...expected,messages:expected.messages.slice(0,1)},
  {...expected,messages:[...expected.messages,{role:"user",content:"extra"}]},
  {...expected,messages:[...expected.messages].reverse()},
  {...expected,messages:[expected.messages[0],{role:"assistant",content:"e\u0301"}]},
  {...expected,messages:[expected.messages[0],{role:"user",content:"é"}]},
  {...expected,messages:[expected.messages[0],null]}])assert.equal(c.sameSnapshot(expected,value),false);
 assert.equal(c.sameSnapshot({...expected,messages:[]},{...expected,messages:[]}),false);
});

test("suggestion extracts only explicit bounded user statements",()=>{
 const {suggestMemory}=require("../frontend/conversation.js");
 assert.equal(suggestMemory("Prefiero español.").category,"preferencia");
 assert.equal(suggestMemory("¿Prefiero español?"),null);
 assert.equal(suggestMemory("Prefiero usar mi contraseña 123"),null);
 assert.equal(suggestMemory("Decidí usar SQLite.").category,"decision");
 assert.equal(suggestMemory("El asistente cree que prefiero español"),null);
});
