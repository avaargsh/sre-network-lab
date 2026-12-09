"use strict";
const assert=require("node:assert/strict");
const {sftLab}=require("../courses/math-for-programmers/courseware/core-ai.js");
const a=sftLab(1,16,0,true);
assert.deepEqual(a.labels.filter(t=>t!==-100),[3,4,92,8,92]);
assert.equal(a.valid,5);assert.equal(a.rows.length,16);
assert.equal(a.rows.find(r=>r.input===91).label,3);
assert.equal(a.rows.filter(r=>r.input===93&&r.label!==-100).length,0);
assert.equal(a.loss,Math.log(4));
assert.equal(sftLab(1,16,0,false).valid,12);
assert.ok(sftLab(1,16,2,true).loss<a.loss);
for(const multi of [0,1])for(let limit=4;limit<=20;limit++)for(const score of [0,1,2,3])for(const mask of [true,false]){
 const m=sftLab(multi,limit,score,mask);
 if(m.rejected){assert.equal(m.loss,null);assert.equal(m.valid,0);assert.deepEqual(m.rows,[]);continue;}
 assert.equal(m.rows.length,limit);
 assert.equal(m.valid,m.labels.filter(t=>t!==-100).length);
 assert.ok(m.valid>0);
 assert.ok(Math.abs(m.loss-m.rows.reduce((s,r)=>s+(r.loss??0),0)/m.valid)<1e-12);
 for(const r of m.rows){if(r.label===-100)assert.equal(r.loss,null);else assert.equal(r.label,r.next);}
}
assert.throws(()=>sftLab(2,16,0,true));
assert.throws(()=>sftLab(1,16,0,1));
console.log("SFT shifted labels, EOS, padding, truncation and valid-token mean PASS");
