"use strict";
const assert=require("node:assert/strict");
const {createProgressStore}=require("./practice-progress.js");
const map=new Map();
const storage={getItem:k=>map.get(k)??null,setItem:(k,v)=>map.set(k,v)};
const a="llm-studio:02:l1",b="llm-studio:02:l2";
let store=createProgressStore(storage,()=>123);
assert.equal(store.read(a).attempts,0);
assert.equal(store.record(a,"failed").attempts,1);
assert.equal(store.record(a,"passed").passed,1);
assert.equal(store.record(a,"failed").everPassed,true);
assert.equal(store.read(a).attempts,3);
assert.equal(store.read(a).lastOutcome,"failed");
assert.equal(store.read(a).lastAt,123);
assert.equal(store.read(b).attempts,0);
store=createProgressStore(storage,()=>456);
assert.equal(store.read(a).passed,1);
assert.equal(store.record(a,"cancelled"),null);
assert.equal(store.read(a).attempts,3);
assert.equal(store.record("invalid","passed"),null);
const broken=createProgressStore({getItem(){throw Error("blocked")},setItem(){throw Error("blocked")}});
assert.equal(broken.read(a).attempts,0);
assert.equal(broken.record(a,"passed"),null);
for(const k of map.keys())map.set(k,"{broken");
assert.equal(store.read(a).attempts,0);
console.log("practice progress contracts PASS");

const {createDraftStore}=require("./practice-progress.js");
const draftMap=new Map();
const draftStorage={getItem:k=>draftMap.get(k)??null,setItem:(k,v)=>draftMap.set(k,v),removeItem:k=>draftMap.delete(k)};
let drafts=createDraftStore(draftStorage);
assert.equal(drafts.read(a),null);
assert.equal(drafts.save(a,"def f():\n    return 1\n"),true);
assert.equal(drafts.save(b,""),true);
drafts=createDraftStore(draftStorage);
assert.equal(drafts.read(a),"def f():\n    return 1\n");
assert.equal(drafts.read(b),"");
assert.equal(drafts.save(a,"x".repeat(64001)),false);
assert.equal(drafts.read(a),"def f():\n    return 1\n");
assert.equal(drafts.save("invalid","x"),false);
assert.equal(drafts.clear(a),true);
assert.equal(drafts.read(a),null);
assert.equal(drafts.read(b),"");
for(const k of draftMap.keys())draftMap.set(k,'{"schema":2,"code":"bad"}');
assert.equal(drafts.read(b),null);
const blockedDrafts=createDraftStore({getItem(){throw Error("blocked")},setItem(){throw Error("blocked")},removeItem(){throw Error("blocked")}});
assert.equal(blockedDrafts.read(a),null);
assert.equal(blockedDrafts.save(a,"x"),false);
assert.equal(blockedDrafts.clear(a),false);
console.log("practice draft contracts PASS");

const {summarizePractice}=require("./practice-progress.js");
const rows=[
 {id:"llm-studio:02:l1",topic_id:"llm-studio:02",level:1},
 {id:"llm-studio:02:l2",topic_id:"llm-studio:02",level:2},
 {id:"llm-studio:02:l3",topic_id:"llm-studio:02",level:3},
 {id:"ai-infra:04:l1",topic_id:"ai-infra:04",level:1},
 {id:"ai-infra:04:l2",topic_id:"ai-infra:04",level:2},
 {id:"ai-infra:04:l3",topic_id:"ai-infra:04",level:3}
];
const records=new Map();
let clock=0;
const masteryStore=createProgressStore({getItem:k=>records.get(k)??null,setItem:(k,v)=>records.set(k,v)},()=>++clock);
masteryStore.record(rows[0].id,"passed");
masteryStore.record(rows[1].id,"failed");
masteryStore.record(rows[3].id,"passed");
masteryStore.record(rows[3].id,"failed");
let summary=summarizePractice(rows,masteryStore);
assert.equal(summary.total,6);
assert.equal(summary.attempted,3);
assert.equal(summary.everPassed,2);
assert.equal(summary.currentPassed,1);
assert.equal(summary.masteredTopics,0);
assert.deepEqual(summary.review.map(x=>x.id),[rows[3].id,rows[1].id]);
assert.equal(summary.topics[0].mastered,false);
assert.equal(summary.topics[0].passed,1);
assert.equal(summary.topics[0].total,3);
assert.deepEqual(summary.next.map(x=>x.id),[rows[2].id,rows[4].id,rows[5].id]);
masteryStore.record(rows[1].id,"passed");
masteryStore.record(rows[2].id,"passed");
summary=summarizePractice(rows,masteryStore);
assert.equal(summary.masteredTopics,1);
assert.equal(summary.review.length,1);
assert.equal(summary.currentPassed,3);
assert.equal(summarizePractice([],masteryStore).total,0);
assert.throws(()=>summarizePractice([...rows,rows[0]],masteryStore));
console.log("practice mastery and review contracts PASS");
