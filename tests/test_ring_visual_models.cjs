"use strict";
const assert=require("node:assert/strict");
const {ringLab}=require("../courses/math-for-programmers/courseware/core-ai.js");
const a=ringLab(2,512);
assert.deepEqual(a.reduced,[11,22,33,44]);
assert.equal(a.sentBytes,1024);
assert.deepEqual(a.frames[1].cells.map((r,i)=>r[i].values),[[11,22],[33,44]]);
for(let p=2;p<=8;p++)for(let chunk=128;chunk<=1024;chunk+=128){
 const x=ringLab(p,chunk);
 assert.equal(x.frames.length,2*(p-1)+1);
 assert.equal(x.sentBytes,2*(p-1)*chunk);
 assert.equal(x.payload,p*chunk);
 const mid=x.frames[p-1],last=x.frames.at(-1);
 for(let r=0;r<p;r++){
  assert.equal(mid.cells[r][r].contributors.length,p);
  assert.deepEqual(mid.cells[r][r].values,x.reduced.slice(2*r,2*r+2));
  assert.deepEqual(last.cells[r].flatMap(c=>c.values),x.reduced);
 }
 for(let t=1;t<x.frames.length;t++){
  const f=x.frames[t],prev=x.frames[t-1];
  assert.equal(f.moves.length,p);
  for(const {from,to,chunk:k} of f.moves){
   assert.equal(to,(from+1)%p);
   const src=prev.cells[from][k],dst=prev.cells[to][k],out=f.cells[to][k];
   if(t<p){
    assert.ok(src.contributors.every(v=>!dst.contributors.includes(v)));
    assert.deepEqual(out.values,src.values.map((v,i)=>v+dst.values[i]));
    assert.equal(out.contributors.length,src.contributors.length+dst.contributors.length);
   }else{
    assert.equal(src.contributors.length,p);
    assert.deepEqual(out,src);
   }
  }
  for(const row of f.cells)for(const c of row)assert.equal(new Set(c.contributors).size,c.contributors.length);
 }
}
assert.throws(()=>ringLab(1,128));assert.throws(()=>ringLab(9,128));assert.throws(()=>ringLab(4,0));
console.log("Ring ownership, per-round conservation, full reduction and byte accounting PASS");
