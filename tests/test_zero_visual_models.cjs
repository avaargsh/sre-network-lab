"use strict";
const assert=require("node:assert/strict");
const {zeroLab}=require("../courses/math-for-programmers/courseware/core-ai.js");
const a=zeroLab(8,8,1,4,0,24);
assert.deepEqual(a.stages.map(s=>s.persistent),[128e9,44e9,30e9,16e9]);
assert.deepEqual(a.stages[3].parts,{weights:2e9,gradients:2e9,optimizer:12e9});
assert.equal(a.stages[3].gather,2e9);
assert.equal(a.stages[3].total,22e9);
assert.equal(a.stages[0].gather,0);
assert.equal(a.stages[2].gather,0);
assert.deepEqual(zeroLab(8,4,1,4,0,24).stages.map(s=>s.persistent),[128e9,56e9,44e9,32e9]);
for(let n=1;n<=16;n++)for(const world of [1,2,4,8,16]){
 const x=zeroLab(n,world,Math.min(1,n),4,2,24);
 for(let s=0;s<4;s++){
  const v=x.stages[s];
  assert.equal(v.persistent,Object.values(v.parts).reduce((a,b)=>a+b,0));
  assert.equal(v.total,v.persistent+v.gather+6e9);
  assert.equal(v.headroom,24e9-v.total);
  assert.equal(v.fits,v.headroom>=0);
  if(s>0)assert.ok(v.persistent<=x.stages[s-1].persistent);
 }
}
assert.throws(()=>zeroLab(0,8,1,4,0,24));
assert.throws(()=>zeroLab(8,3,1,4,0,24));
assert.throws(()=>zeroLab(8,8,9,4,0,24));
assert.throws(()=>zeroLab(8,8,1,-1,0,24));
console.log("ZeRO persistent state and conservative gather budget invariants PASS");
