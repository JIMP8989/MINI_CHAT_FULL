"use strict";
const test=require("node:test"), assert=require("node:assert/strict");
const {create}=require("../frontend/stream.js");
const done={kind:"done",data:{finish_reason:"stop"}};
test("terminal before invoke return",async()=>{const s=create(50,()=>{});s.receive(done);assert.deepEqual(await s.join(Promise.resolve()),done.data);s.close();});
test("terminal after invoke return",async()=>{const s=create(100,()=>{});const p=s.join(Promise.resolve());setTimeout(()=>s.receive(done),5);assert.deepEqual(await p,done.data);s.close();});
test("missing terminal rejects",async()=>{const s=create(5,()=>{});await assert.rejects(s.join(Promise.resolve()),/sin evento final/);s.close();});
test("invoke failure is not success",async()=>{const s=create(50,()=>{});s.receive(done);await assert.rejects(s.join(Promise.reject(Error("failed"))),/failed/);s.close();});
test("late tokens ignored after terminal",()=>{let seen=0;const s=create(50,()=>seen++);s.receive({kind:"token",data:"á"});s.receive(done);s.receive({kind:"token",data:"x"});assert.equal(seen,1);s.close();});

test("close settles outstanding terminal wait",async()=>{const s=create(1000,()=>{});const p=s.join(Promise.resolve());await Promise.resolve();s.close();await assert.rejects(p,/cerrado/);});
test("handler failure rejects despite Done",async()=>{const s=create(50,()=>{throw Error("handler");});s.receive({kind:"token",data:"x"});s.receive(done);await assert.rejects(s.join(Promise.resolve()),/handler/);});
test("invalid terminal rejects",async()=>{const s=create(50,()=>{});s.receive({kind:"done",data:{}});await assert.rejects(s.join(Promise.resolve()),/Terminal inválido/);});
test("double join rejected",async()=>{const s=create(50,()=>{});s.receive(done);await s.join(Promise.resolve());await assert.rejects(s.join(Promise.resolve()),/ya unido/);});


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
