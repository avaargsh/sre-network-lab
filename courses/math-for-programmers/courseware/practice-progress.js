"use strict";
(function(root){
  const PREFIX="sre-lab:practice:v1:";
  const validId=id=>typeof id==="string"&&/^(deep-learning|llm-studio|post-training|ai-infra):[0-9]{2}:l[123]$/.test(id);
  const empty=()=>({attempts:0,passed:0,everPassed:false,lastOutcome:null,lastAt:null});
  const count=n=>Number.isSafeInteger(n)&&n>=0&&n<=1000000;
  function createProgressStore(storage,now=Date.now){
    function read(id){
      if(!validId(id))return empty();
      try{
        const v=JSON.parse(storage.getItem(PREFIX+id));
        if(!v||v.schema!==1||!count(v.attempts)||!count(v.passed)||v.passed>v.attempts||
           !["passed","failed"].includes(v.lastOutcome)||!Number.isSafeInteger(v.lastAt)||v.lastAt<0||
           v.attempts===0||(v.lastOutcome==="passed"&&v.passed===0))return empty();
        return {attempts:v.attempts,passed:v.passed,everPassed:v.passed>0,lastOutcome:v.lastOutcome,lastAt:v.lastAt};
      }catch{return empty();}
    }
    function record(id,outcome){
      if(!validId(id)||!["passed","failed"].includes(outcome))return null;
      const prev=read(id),lastAt=now();
      if(prev.attempts>=1000000||!Number.isSafeInteger(lastAt)||lastAt<0)return null;
      const next={schema:1,attempts:prev.attempts+1,passed:prev.passed+(outcome==="passed"?1:0),lastOutcome:outcome,lastAt};
      try{storage.setItem(PREFIX+id,JSON.stringify(next));return {...next,everPassed:next.passed>0};}catch{return null;}
    }
    return {read,record};
  }
  if(typeof module==="object"&&module.exports)module.exports={createProgressStore};
  else root.PracticeProgress={createProgressStore};
})(typeof globalThis==="object"?globalThis:this);
