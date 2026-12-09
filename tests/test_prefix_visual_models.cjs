"use strict";
const assert=require("node:assert/strict");
const {prefixLab}=require("../courses/math-for-programmers/courseware/core-ai.js");
assert.equal(prefixLab(0,0,0,0,true).hit,3);
assert.equal(prefixLab(0,0,0,1,true).hit,3);
assert.equal(prefixLab(0,0,0,1,false).hit,2);
assert.equal(prefixLab(0,0,0,2,true).hit,4);
assert.equal(prefixLab(0,0,0,3,true).hit,0);
assert.equal(prefixLab(0,0,0,4,true).hit,2);
assert.equal(prefixLab(0,0,0,5,true).hit,1);
for(let tenant=0;tenant<=1;tenant++)for(let model=0;model<=1;model++)for(let adapter=0;adapter<=1;adapter++)for(let q=0;q<6;q++)for(const branch of [false,true]){
 const x=prefixLab(tenant,model,adapter,q,branch);
 const same=tenant===0&&model===0&&adapter===0;
 const expected=same?(branch?[3,3,4,0,2,1]:[3,2,4,0,2,1])[q]:0;
 assert.equal(x.hit,expected);
 assert.equal(x.miss,x.query.length-x.hit);
 assert.equal(x.rate,x.hit/x.query.length);
 assert.deepEqual(x.path,x.query.slice(0,x.hit));
 assert.equal(x.nodes.length,same?(branch?5:4):0);
 assert.equal(x.nodes.filter(n=>n.matched).length,x.hit);
}
assert.throws(()=>prefixLab(2,0,0,0,true));
assert.throws(()=>prefixLab(0,0,0,6,true));
assert.throws(()=>prefixLab(0,0,0,0,1));
console.log("Prefix cache longest match, branch, scope and hit accounting PASS");
