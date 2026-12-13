"use strict";
const assert=require("node:assert/strict");
const {rewardLab}=require("../courses/math-for-programmers/courseware/core-ai.js");
const near=(a,b)=>assert.ok(Math.abs(a-b)<1e-12,a+" != "+b);
const baseline=rewardLab(2,0,0);
near(baseline.train.loss,Math.log1p(Math.exp(-2)));
assert.equal(baseline.train.correct,4);assert.equal(baseline.held.correct,2);
assert.deepEqual(baseline.held.pairs.map(p=>p.delta),[2,2]);
const shortcut=rewardLab(2,1,0);
assert.deepEqual(shortcut.held.pairs.map(p=>p.delta),[8,-4]);
assert.equal(shortcut.held.correct,1);
assert.equal(rewardLab(0,0,0).held.correct,0);
assert.equal(rewardLab(0,0,0).held.ties,2);
for(let quality=-2;quality<=4;quality++)for(let length=-2;length<=2;length++)for(let bias=-5;bias<=5;bias++){
 const x=rewardLab(quality,length,bias),ref=rewardLab(quality,length,0);
 for(const key of ["train","held"]){
  const s=x[key],r=ref[key];
  near(s.loss,r.loss);assert.equal(s.correct,r.correct);assert.equal(s.ties,r.ties);
  for(const [i,p] of s.pairs.entries()){
   assert.equal(p.delta,r.pairs[i].delta);
   near(p.prob+r.pairs[i].reverseProb,1);
   near(p.loss,-Math.log(p.prob));
  }
 }
}
for(const args of [[5,0,0],[0,3,0],[0,0,6],[0,NaN,0]])assert.throws(()=>rewardLab(...args));
console.log("Reward pairwise ordering, shift invariance, ties and held-out length reversal PASS");
