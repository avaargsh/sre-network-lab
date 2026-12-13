"use strict";
const assert=require("node:assert/strict");
const {tpLab}=require("../courses/math-for-programmers/courseware/core-ai.js");
for(const split of [1,2,3])for(const mode of ["column","row"])for(const bias of [false,true]){
 const m=tpLab(split,mode,bias);
 const full=[[30,40,50,60],[20,30,40,50]];
 assert.deepEqual(m.full,full);
 assert.deepEqual(m.combined,full);
 assert.deepEqual(m.output,full.map(row=>row.map((v,j)=>v+(bias?j+1:0))));
 if(mode==="column"){
  assert.equal(m.local[0][0].length,split);
  assert.equal(m.local[1][0].length,4-split);
  assert.deepEqual(m.local[0].map((r,i)=>r.concat(m.local[1][i])),full);
 }else{
  assert.equal(m.local[0][0].length,4);
  assert.equal(m.local[1][0].length,4);
  assert.deepEqual(m.local[0].map((r,i)=>r.map((v,j)=>v+m.local[1][i][j])),full);
  assert.deepEqual(m.duplicatedBias,full.map(r=>r.map((v,j)=>v+(bias?2*(j+1):0))));
 }
}
assert.throws(()=>tpLab(0,"row",true));
assert.throws(()=>tpLab(4,"column",true));
assert.throws(()=>tpLab(2,"unknown",true));
assert.throws(()=>tpLab(2,"row",1));
console.log("TP row/column partition, recombination, bias-once invariants PASS");
