"use strict";
const test=require("node:test"), assert=require("node:assert/strict");
const {create}=require("../frontend/stream.js");
const done={kind:"done",data:{finish_reason:"stop"}};
test("terminal before invoke return",async()=>{const s=create(50,()=>{});s.receive(done);assert.deepEqual(await s.join(Promise.resolve()),done.data);s.close();});
test("terminal after invoke return",async()=>{const s=create(100,()=>{});const p=s.join(Promise.resolve());setTimeout(()=>s.receive(done),5);assert.deepEqual(await p,done.data);s.close();});
test("missing terminal rejects",async()=>{const s=create(5,()=>{});await assert.rejects(s.join(Promise.resolve()),/sin evento final/);s.close();});
test("invoke failure is not success",async()=>{const s=create(50,()=>{});s.receive(done);await assert.rejects(s.join(Promise.reject(Error("failed"))),/failed/);s.close();});
test("late tokens ignored after terminal",()=>{let seen=0;const s=create(50,()=>seen++);s.receive({kind:"token",data:"á"});s.receive(done);s.receive({kind:"token",data:"x"});assert.equal(seen,1);s.close();});
