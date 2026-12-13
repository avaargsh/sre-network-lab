"use strict";
const assert=require("node:assert/strict");
const {ddpLab}=require("../courses/math-for-programmers/courseware/core-ai.js");
const near=(a,b)=>assert.ok(Math.abs(a-b)<1e-10,a+" != "+b);
const m=ddpLab(1,1);
assert.deepEqual(m.counts,[1,3]);
assert.deepEqual(m.sums,[-4,36]);
assert.deepEqual(m.means,[-4,12]);
near(m.wrong,4);near(m.serial,8);near(m.correct,8);
near(m.updatedWrong,.96);near(m.updatedCorrect,.92);
for(let split=1;split<=3;split++)for(let q=0;q<=8;q++){
 const v=ddpLab(split,q/4);
 near(v.correct,v.serial);
 near(v.scaled.reduce((s,x)=>s+x,0)/2,v.serial);
 if(split===2)near(v.wrong,v.serial);
 assert.equal(v.counts.reduce((a,b)=>a+b),4);
}
assert.throws(()=>ddpLab(0,1));assert.throws(()=>ddpLab(4,1));
assert.throws(()=>ddpLab(1,NaN));
console.log("DDP global sample mean and loss scaling invariants PASS");
