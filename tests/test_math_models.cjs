"use strict";
const assert=require("node:assert/strict");
const {model}=require("../courses/math-for-programmers/courseware/pedagogy.js");
const near=(a,b)=>assert.ok(Math.abs(a-b)<1e-9,`${a} != ${b}`);
near(model("fare",3).value,10);near(model("fare",5).value,14);
near(model("derivative",.5).value,6.5);
near(model("euler",2).value,0);assert.ok(model("euler",2.1).value<0);
near(model("bayes",1).value,95/590);near(model("bayes",10).value,19/28);
near(model("descent",.5).value,3);near(model("descent",1).value,0);
near(model("poles",8).value,0);assert.ok(model("poles",16).value>0);
for(const [kind,values] of Object.entries({fare:[0,10],derivative:[.01,1],euler:[.1,2.2],bayes:[1,50],descent:[.05,1.2],poles:[1,16]})){
  for(const v of values){const m=model(kind,v);assert.ok(m.curves.flat().concat(m.points).flat().every(Number.isFinite));assert.ok(m.result.length);}
}
assert.throws(()=>model("unknown",1));assert.throws(()=>model("fare",NaN));
console.log("Six parameter models: deterministic boundary checks PASS");
