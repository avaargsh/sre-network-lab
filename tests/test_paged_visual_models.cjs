"use strict";
const assert=require("node:assert/strict");
const {pagedLab}=require("../courses/math-for-programmers/courseware/core-ai.js");
const a=pagedLab(8,33,80,1,48,0);
assert.equal(a.perToken,131072);assert.equal(a.blockBytes,2097152);
assert.deepEqual(a.frames.map(f=>f.status),["initial","admitted","admitted","rejected","released","admitted"]);
assert.deepEqual(a.frames[2].held.a.blocks,[0,1,2]);assert.deepEqual(a.frames[2].held.b.blocks,[3,4,5,6,7]);
assert.equal(a.frames[2].unused,15);assert.equal(a.frames[2].free,0);
assert.deepEqual(a.frames[3].held,a.frames[2].held);
assert.deepEqual(a.frames[5].held.c.blocks,[0,1,2]);assert.equal(a.frames[5].free,0);
for(let n=2;n<=16;n++)for(const reserve of [0,16,32])for(const len of [16,17,33,65]){
 const x=pagedLab(n,len,80,1,48,reserve);
 assert.equal(x.frames.length,6);
 for(const f of x.frames){
  const ids=Object.values(f.held).flatMap(r=>r.blocks);
  assert.equal(new Set(ids).size,ids.length);
  assert.equal(f.free+ids.length,n);
  assert.equal(f.allocatedBytes,ids.length*x.blockBytes);
  assert.equal(f.unused,ids.length*16-Object.values(f.held).reduce((s,r)=>s+r.tokens,0));
  for(const r of Object.values(f.held))assert.equal(r.blocks.length,Math.ceil(r.tokens/16));
 }
}
assert.equal(pagedLab(8,33,80,1,48,32).frames[1].held.a.blocks.length,5);
assert.throws(()=>pagedLab(0,33,80,1,48,0));assert.throws(()=>pagedLab(8,0,80,1,48,0));
console.log("Paged KV capacity, atomic rejection, block ownership and release/reuse PASS");
