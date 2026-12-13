"use strict";
const assert=require("node:assert/strict");
const {ppLab}=require("../courses/math-for-programmers/courseware/core-ai.js");
const a=ppLab(4,8);
assert.equal(a.makespan,11);assert.equal(a.busy,32);assert.equal(a.slots,44);assert.equal(a.idle,12);
assert.equal(a.utilization,32/44);
for(let p=1;p<=8;p++)for(let m=1;m<=32;m++){
 const x=ppLab(p,m);
 assert.equal(x.frames.length,p);assert.equal(x.makespan,p+m-1);
 assert.equal(x.busy,p*m);assert.equal(x.idle,p*(p-1));
 assert.equal(x.bubble,1-x.utilization);
 for(let s=0;s<p;s++){
  assert.equal(x.frames[s].length,x.makespan);
  assert.deepEqual(x.frames[s].filter(v=>v!==null),Array.from({length:m},(_,i)=>i));
  for(let t=0;t<x.makespan;t++)if(s>0&&x.frames[s][t]!==null)assert.equal(x.frames[s-1][t-1],x.frames[s][t]);
 }
}
for(const args of [[0,8],[4,0],[9,8],[4,33],[2.5,8],[4,NaN]])assert.throws(()=>ppLab(...args));
console.log("PP dependency, work conservation and bubble invariants PASS");
