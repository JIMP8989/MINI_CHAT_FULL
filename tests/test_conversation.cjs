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
