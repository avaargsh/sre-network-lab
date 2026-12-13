"use strict";
const assert=require("node:assert/strict");
const {reinforceLab}=require("../courses/math-for-programmers/courseware/core-ai.js");
const near=(a,b)=>assert.ok(Math.abs(a-b)<1e-10,a+" != "+b);
for(let i=-30;i<=30;i++){
 const theta=i/10,p=1/(1+Math.exp(-theta));
 for(let j=-5;j<=15;j++){
  const b=j/10,m=reinforceLab(theta,b);
  near(m.p,p);near(m.exact,p*(1-p));near(m.expected,m.exact);
  near(m.variance,p*(1-p)*(1-p-b)**2);
  near(m.estimates[0],b*p);near(m.estimates[1],(1-b)*(1-p));
 }
 const optimal=reinforceLab(theta,1-p);
 near(optimal.variance,0);near(optimal.estimates[0],optimal.exact);near(optimal.estimates[1],optimal.exact);
}
const x=reinforceLab(0,0);near(x.variance,.0625);near(reinforceLab(0,1.5).variance,.25);
assert.throws(()=>reinforceLab(NaN,0));assert.throws(()=>reinforceLab(4,0));assert.throws(()=>reinforceLab(0,2));
console.log("REINFORCE expectation, action-independent baseline and variance invariants PASS");
