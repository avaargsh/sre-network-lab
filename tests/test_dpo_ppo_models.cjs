"use strict";
const assert=require("node:assert/strict");
const {dpo,ppo}=require("../courses/math-for-programmers/courseware/core-ai.js");
const near=(a,b)=>assert.ok(Math.abs(a-b)<1e-10,a+" != "+b);
const initial=dpo(0,.4);
near(initial.margin,0);near(initial.loss,Math.log(2));
near(initial.chosen,Math.exp(-.4)/(Math.exp(.3)+Math.exp(-.4)+Math.exp(.1)));
const better=dpo(2,.4),worse=dpo(-2,.4);
near(better.margin,4);assert.ok(better.loss<initial.loss&&worse.loss>initial.loss);
near(better.referenceChosen,initial.referenceChosen);
near(dpo(2,0).loss,Math.log(2));
near(better.chosen+better.rejected+better.other,1);
for(const [ratio,advantage,want] of [[1.5,2,2.4],[.5,2,1],[.5,-2,-1.6],[1.5,-2,-3],[1,2,2]]){
 const v=ppo(ratio,advantage,.2,.9,.8);near(v.objective,want);near(v.actorLoss,-want);
 near(v.gae[0],.592);near(v.gae[1],.6);
}
near(ppo(1,0,.2,.9,0).gae[0],.16);
near(ppo(1,0,.2,0,.8).gae[0],-.2);
assert.throws(()=>ppo(-1,2,.2,.9,.8));
assert.throws(()=>dpo(0,-.1));
console.log("DPO frozen reference and PPO signed clip / GAE invariants PASS");
