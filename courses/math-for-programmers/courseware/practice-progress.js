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
  function backupInventory(ids){
    if(!Array.isArray(ids)||ids.length>72||ids.some(id=>!validId(id))||new Set(ids).size!==ids.length)throw Error("Invalid practice inventory");
    return new Set(ids);
  }
  function validRecord(v){
    return v&&count(v.attempts)&&v.attempts>0&&count(v.passed)&&v.passed<=v.attempts&&
      ["passed","failed"].includes(v.lastOutcome)&&Number.isSafeInteger(v.lastAt)&&v.lastAt>=0&&
      (v.lastOutcome==="passed"?v.passed>0:v.passed<v.attempts);
  }
  function exportPractice(ids,store){
    const records=[];
    for(const id of backupInventory(ids)){
      const v=store.read(id);
      if(validRecord(v))records.push({id,attempts:v.attempts,passed:v.passed,lastOutcome:v.lastOutcome,lastAt:v.lastAt});
    }
    return {format:"sre-lab-practice-progress",schema:1,records};
  }
  function importPractice(raw,ids,storage){
    const allowed=backupInventory(ids);
    if(typeof raw!=="string"||raw.length>262144)throw Error("Backup exceeds size limit");
    const backup=JSON.parse(raw);
    if(!backup||backup.format!=="sre-lab-practice-progress"||backup.schema!==1||
       !Array.isArray(backup.records)||backup.records.length>allowed.size)throw Error("Invalid backup format");
    const seen=new Set();
    const records=backup.records.map(v=>{
      if(!validRecord(v)||!allowed.has(v.id)||seen.has(v.id)||
         Object.keys(v).some(k=>!["id","attempts","passed","lastOutcome","lastAt"].includes(k)))throw Error("Invalid backup record");
      seen.add(v.id);
      return {id:v.id,schema:1,attempts:v.attempts,passed:v.passed,lastOutcome:v.lastOutcome,lastAt:v.lastAt};
    });
    const result={imported:0,skipped:0,failed:0};
    for(const {id,...v} of records){
      try{
        if(storage.getItem(PREFIX+id)!==null){result.skipped++;continue;}
        storage.setItem(PREFIX+id,JSON.stringify(v));
        result.imported++;
      }catch{result.failed++;}
    }
    return result;
  }
  function renderDashboard(doc,storage){
    const dashboard=doc.querySelector("[data-practice-dashboard]");
    if(!dashboard)return;
    const status=dashboard.querySelector("[data-mastery-summary]");
    try{
      // A read probe distinguishes a blocked storage API from an empty record.
      storage.getItem(PREFIX+"probe");
      const entries=Array.from(doc.querySelectorAll("[data-practice-entry]"));
      const byId=new Map(entries.map(a=>[a.dataset.practiceEntry,a]));
      const rows=entries.map(a=>({id:a.dataset.practiceEntry,topic_id:a.dataset.topicId,level:Number(a.dataset.level)}));
      const result=summarizePractice(rows,createProgressStore(storage));
      status.textContent="最近通过 "+result.currentPassed+"/"+result.total+" 题 · 已练习 "+result.attempted+" 题 · 历史通过 "+result.everPassed+" 题 · 已掌握 "+result.masteredTopics+"/"+result.topics.length+" 个知识点";
      function text(tag,value){
        const el=doc.createElement(tag);
        el.textContent=value;
        return el;
      }
      function outcome(item){
        return item.state.lastOutcome==="passed"?"最近通过":item.state.lastOutcome==="failed"?"待复习":"未练习";
      }
      const topics=dashboard.querySelector("[data-mastery-topics]");
      topics.replaceChildren();
      for(const group of result.topics){
        const line=doc.createElement("p");
        const title=byId.get(group.levels[0].id).querySelector("strong").textContent;
        line.append(text("strong",title+" · "+group.passed+"/"+group.total+" · "+(group.mastered?"已掌握":"尚未掌握")));
        for(const item of group.levels){
          byId.get(item.id).querySelector("[data-practice-result]").textContent=outcome(item);
          const link=text("a","L"+item.level+" "+outcome(item));
          link.href=byId.get(item.id).href;
          line.append(doc.createTextNode(" · "),link);
        }
        topics.append(line);
      }
      function list(selector,items,emptyText){
        const target=dashboard.querySelector(selector);
        target.replaceChildren();
        if(!items.length){target.append(text("p",emptyText));return;}
        const ul=doc.createElement("ul");
        for(const item of items){
          const original=byId.get(item.id);
          const li=doc.createElement("li");
          const link=text("a","L"+item.level+" · "+original.querySelector("strong").textContent);
          link.href=original.href;
          li.append(link);
          ul.append(li);
        }
        target.append(ul);
      }
      list("[data-review-list]",result.review,"暂无待复习错题。");
      list("[data-next-list]",result.next,"已尝试全部当前题目。");
    }catch{
      status.textContent="无法读取本地学习记录；仍可打开题目练习。";
    }
  }
  if(typeof module==="object"&&module.exports)module.exports={createProgressStore,createDraftStore,summarizePractice,renderDashboard,exportPractice,importPractice};
  else{
    root.PracticeProgress={createProgressStore,createDraftStore,summarizePractice,exportPractice,importPractice};
    const render=()=>{
      if(!root.document.querySelector("[data-practice-dashboard]"))return;
      try{renderDashboard(root.document,root.localStorage);}
      catch{root.document.querySelector("[data-mastery-summary]").textContent="无法读取本地学习记录；仍可打开题目练习。";}
    };
    render();
    const dashboard=root.document.querySelector("[data-practice-dashboard]");
    if(dashboard){
      const status=dashboard.querySelector("[data-progress-backup-status]");
      const ids=()=>Array.from(root.document.querySelectorAll("[data-practice-entry]"),a=>a.dataset.practiceEntry);
      const file=dashboard.querySelector("[data-progress-file]");
      const restore=dashboard.querySelector("[data-progress-import]");
      dashboard.querySelector("[data-progress-export]").addEventListener("click",()=>{
        try{
          const storage=root.localStorage;
          storage.getItem(PREFIX+"probe");
          const backup=exportPractice(ids(),createProgressStore(storage));
          const url=root.URL.createObjectURL(new Blob([JSON.stringify(backup,null,2)+"\n"],{type:"application/json"}));
          const a=root.document.createElement("a");
          a.href=url;a.download="sre-lab-practice-progress.json";a.click();
          root.setTimeout(()=>root.URL.revokeObjectURL(url),1000);
          status.textContent="已生成 "+backup.records.length+" 条本地答题记录的备份。";
        }catch{status.textContent="无法读取或导出学习记录。";}
      });
      restore.addEventListener("click",async()=>{
        const selected=file.files[0];
        if(!selected){status.textContent="请先选择 JSON 备份文件。";return;}
        if(selected.size>262144){status.textContent="备份文件超过 256 KiB，已拒绝。";return;}
        restore.disabled=true;
        try{
          const result=importPractice(await selected.text(),ids(),root.localStorage);
          status.textContent="恢复 "+result.imported+" 条 · 保留已有 "+result.skipped+" 条 · 写入失败 "+result.failed+" 条。";
          render();
        }catch{status.textContent="备份无效、版本不兼容或存储不可用；未接受此备份。";}
        finally{restore.disabled=false;}
      });
    }
    root.addEventListener("pageshow",render);
    root.addEventListener("storage",render);
  }
})(typeof globalThis==="object"?globalThis:this);
