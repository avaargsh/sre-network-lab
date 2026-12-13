"use strict";
const assert=require("node:assert/strict");
const {qloraLab}=require("../courses/math-for-programmers/courseware/core-ai.js");
const a=qloraLab(7,1,false);
assert.equal(a.values.length,7);
assert.equal(a.rawBytes,28);assert.equal(a.packedBytes,4);assert.equal(a.scaleBytes,4);
assert.equal(a.totalBytes,8);
assert.ok(Math.abs(a.groups[0].scale-.2)<1e-12);
assert.equal(a.groups[0].packed.at(-1)&15,7);
for(let g=1;g<=7;g++)for(let factor=0;factor<=5;factor++)for(const zero of [false,true]){
 const x=qloraLab(g,factor,zero);
 assert.equal(x.groups.length,Math.ceil(7/g));
 assert.equal(x.scaleBytes,4*x.groups.length);
 assert.equal(x.totalBytes,x.packedBytes+x.scaleBytes);
 assert.equal(x.packedBytes,x.groups.reduce((s,r)=>s+Math.ceil(r.values.length/2),0));
 for(const r of x.groups){
  assert.equal(r.codes.length,r.values.length);
  assert.ok(r.codes.every(v=>Number.isInteger(v)&&v>=0&&v<=14));
  assert.equal(r.packed.length,Math.ceil(r.values.length/2));
  if(r.values.length%2)assert.equal(r.packed.at(-1)&15,7);
  assert.deepEqual(r.restored,r.codes.map(v=>(v-7)*r.scale));
  assert.ok(r.error<=r.scale/2+1e-12);
 }
 if(zero){assert.ok(x.restored.every(v=>v===0));assert.equal(x.maxError,0);}
}
assert.equal(qloraLab(1,1,false).totalBytes,35);
assert.throws(()=>qloraLab(0,1,false));assert.throws(()=>qloraLab(7,6,false));
assert.throws(()=>qloraLab(7,1,0));
console.log("INT4 groups, nibble packing, zero case, error bound and metadata PASS");
