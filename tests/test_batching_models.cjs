"use strict";
const assert=require("node:assert/strict");
const {batchingLab}=require("../courses/math-for-programmers/courseware/core-ai.js");
const m=batchingLab(2,4,5);
assert.equal(m.static.makespan,12);
assert.equal(m.continuous.makespan,9);
assert.deepEqual(m.static.metrics.C,{ttft:10,e2e:11,tpot:1,admitted:9,first:11,end:12});
assert.deepEqual(m.continuous.metrics.C,{ttft:3,e2e:4,tpot:1,admitted:2,first:4,end:5});
assert.equal(m.continuous.metrics.B.tpot,null);
assert.equal(m.continuous.metrics.D.tpot,null);
assert.deepEqual(m.static.metrics.A,m.continuous.metrics.A);
const single=batchingLab(1,4,5);
assert.deepEqual(single.static.metrics,single.continuous.metrics);
const four=batchingLab(4,4,5);
assert.ok(four.continuous.metrics.C.ttft<four.static.metrics.C.ttft);
for(let slots=1;slots<=4;slots++) for(let prompt=1;prompt<=8;prompt++) for(let count=1;count<=10;count++){
 const x=batchingLab(slots,prompt,count);
 for(const policy of [x.static,x.continuous]){
  assert.equal(Object.keys(policy.metrics).length,4);
  assert.equal(policy.frames.length,policy.makespan);
  for(const frame of policy.frames){
   const executing=Object.values(frame).filter(v=>v==="prefill"||v==="decode");
   assert.ok(executing.length<=slots);
  }
  for(const [id,arrival,p,g] of x.trace){
   const values=policy.frames.map(f=>f[id]);
   assert.equal(values.filter(v=>v==="prefill").length,p);
   assert.equal(values.filter(v=>v==="decode").length,g);
   assert.equal(values.filter(v=>v==="waiting").length,policy.metrics[id].admitted-arrival);
   assert.equal(policy.metrics[id].first,values.indexOf("decode")+1);
   assert.equal(policy.metrics[id].end,values.lastIndexOf("decode")+1);
   assert.equal(policy.metrics[id].tpot,g===1?null:1);
  }
 }
}
assert.throws(()=>batchingLab(0,4,5));
assert.throws(()=>batchingLab(2,4,0));
console.log("Batching timeline, slot limit, token conservation and latency invariants PASS");
