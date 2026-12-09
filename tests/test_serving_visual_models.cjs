"use strict";
const assert=require("node:assert/strict");
const {servingLab}=require("../courses/math-for-programmers/courseware/core-ai.js");
const a=servingLab(5,2,true,false);
assert.equal(a.makespan,18);assert.equal(a.pinned,1);
assert.deepEqual(a.requests.map(r=>r.hit),[4,4,0,4]);
assert.deepEqual(a.requests.map(r=>r.admitted),[0,0,8,8]);
assert.deepEqual(a.requests.map(r=>r.first),[5,3,17,9]);
assert.deepEqual(a.requests.map(r=>r.end),[8,4,18,9]);
assert.equal(a.peakBlocks,5);
const b=servingLab(5,2,false,false);
assert.equal(b.makespan,22);assert.equal(b.pinned,0);
assert.deepEqual(b.requests.map(r=>r.hit),[0,0,0,0]);
for(let pool=2;pool<=12;pool++)for(let slots=1;slots<=4;slots++)for(const cache of [false,true])for(const compatible of [false,true]){
 const m=servingLab(pool,slots,cache,compatible);
 assert.ok(m.peakBlocks<=pool);
 assert.equal(m.frames.length,m.makespan);
 for(const f of m.frames){
  assert.ok(f.used<=pool);assert.ok(f.active<=slots);
  assert.equal(f.used,m.pinned+f.privateBlocks);
 }
 for(const r of m.requests){
  assert.equal(r.blocks,Math.ceil((r.prompt+r.gen-r.hit)/4));
  if(r.rejected){assert.equal(r.admitted,null);assert.equal(r.first,null);assert.equal(r.end,null);assert.ok(r.blocks+m.pinned>pool);}
  else {
   assert.ok(r.admitted>=r.arrival);assert.equal(r.first,r.admitted+r.prompt-r.hit+1);
   assert.equal(r.end,r.first+r.gen-1);
   assert.equal(r.ttft,r.first-r.arrival);
   assert.equal(m.frames.filter(f=>f.states[r.id]==="prefill").length,r.prompt-r.hit);
   assert.equal(m.frames.filter(f=>f.states[r.id]==="decode").length,r.gen);
  }
 }
}
assert.throws(()=>servingLab(1,2,true,false));assert.throws(()=>servingLab(5,0,true,false));assert.throws(()=>servingLab(5,2,1,false));
console.log("Integrated serving capacity, FIFO, prefix compatibility and latency invariants PASS");
