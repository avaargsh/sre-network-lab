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
  const DRAFT_PREFIX="sre-lab:practice-draft:v1:";
  const validCode=code=>typeof code==="string"&&code.length<=64000;
  function createDraftStore(storage){
    function read(id){
      if(!validId(id))return null;
      try{
        const raw=storage.getItem(DRAFT_PREFIX+id);
        if(typeof raw!=="string"||raw.length>400000)return null;
        const v=JSON.parse(raw);
        return v&&v.schema===1&&validCode(v.code)?v.code:null;
      }catch{return null;}
    }
    function save(id,code){
      if(!validId(id)||!validCode(code))return false;
      try{storage.setItem(DRAFT_PREFIX+id,JSON.stringify({schema:1,code}));return true;}catch{return false;}
    }
    function clear(id){
      if(!validId(id))return false;
      try{storage.removeItem(DRAFT_PREFIX+id);return true;}catch{return false;}
    }
    return {read,save,clear};
  }
  function summarizePractice(rows,store){
    const ids=new Set(),groups=new Map(),review=[],next=[];
    let attempted=0,everPassed=0,currentPassed=0;
    for(const row of rows){
      if(!validId(row.id)||row.id!==row.topic_id+":l"+row.level||ids.has(row.id))throw Error("Invalid practice inventory");
      ids.add(row.id);
      const state=store.read(row.id);
      const group=groups.get(row.topic_id)||{id:row.topic_id,total:0,passed:0,attempted:0,levels:[]};
      group.total++;
      if(state.attempts){attempted++;group.attempted++;}
      if(state.everPassed)everPassed++;
      if(state.lastOutcome==="passed"){currentPassed++;group.passed++;}
      const item={...row,state};
      group.levels.push(item);
      groups.set(row.topic_id,group);
      if(state.lastOutcome==="failed")review.push(item);
      if(!state.attempts)next.push(item);
    }
    const topics=Array.from(groups.values(),g=>({...g,mastered:g.total===3&&g.passed===3}));
    review.sort((a,b)=>b.state.lastAt-a.state.lastAt||a.id.localeCompare(b.id));
    return {total:rows.length,attempted,everPassed,currentPassed,topics,masteredTopics:topics.filter(g=>g.mastered).length,review,next};
  }
  if(typeof module==="object"&&module.exports)module.exports={createProgressStore,createDraftStore,summarizePractice};
  else root.PracticeProgress={createProgressStore,createDraftStore,summarizePractice};
})(typeof globalThis==="object"?globalThis:this);
