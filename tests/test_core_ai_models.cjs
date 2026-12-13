"use strict";
const assert=require("node:assert/strict");
const {attention,transformer,grpo}=require("../courses/math-for-programmers/courseware/core-ai.js");
const near=(a,b)=>assert.ok(Math.abs(a-b)<1e-9,`${a} != ${b}`);
const a=attention(0,true);
for(const [i,row] of a.weights.entries()){
  near(row.reduce((x,y)=>x+y,0),1);
  row.slice(i+1).forEach(w=>near(w,0));
}
assert.deepEqual(a.output[0],[3,0]);
assert.ok(attention(10,true).weights[1][0]>a.weights[1][0]);
assert.ok(attention(0,false).weights[0][2]>0);
const t=transformer(1);
assert.equal(t.output.length,3);
assert.ok(t.output.every(row=>row.length===4&&row.every(Number.isFinite)));
assert.deepEqual(transformer(0).output,transformer(0).residual);
assert.notDeepEqual(t.output,t.residual);
const g=grpo(1,0,1,0);
g.advantages.forEach((v,i)=>near(v,([1,-1,1,-1][i])/(1+2e-8)));
assert.deepEqual(grpo(.5,.5,.5,.5).advantages,[0,0,0,0]);
near(grpo(0,0,0,1).advantages.reduce((a,b)=>a+b,0),0);
console.log("Core AI model invariants PASS");
