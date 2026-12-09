"use strict";
// Sandboxed opaque-origin frame; the worker is disposable. No credentials,
// persisted files, or backend execution. Only the parent can request a run.
const parentOrigin=new URL(location.href).origin;
let active=null;
const send=(payload)=>parent.postMessage(payload,parentOrigin);
function stop(){
  if(active){active.worker?.terminate();if(active.url)URL.revokeObjectURL(active.url);active=null;}
}
window.addEventListener("message",async event=>{
  if(event.source!==parent||event.origin!==parentOrigin)return;
  const msg=event.data;
  if(!msg||typeof msg!=="object"||!Number.isSafeInteger(msg.id))return;
  if(msg.type==="stop"){stop();return;}
  if(msg.type!=="run"||typeof msg.code!=="string"||msg.code.length>64000)return;
  stop();const run={id:msg.id};active=run;
  try{
    const source=await fetch(new URL("python-worker.js",location.href),{credentials:"omit"});
    if(!source.ok)throw new Error("运行器资源不可用");
    const script=await source.text();
    if(active!==run)return;
    const indexURL=new URL("python-runtime/",location.href).href;
    run.url=URL.createObjectURL(new Blob(["const RUNTIME="+JSON.stringify(indexURL)+";\n",script],{type:"text/javascript"}));
    run.worker=new Worker(run.url);
    run.worker.onmessage=e=>{
      if(active!==run)return;
      const d=e.data;
      if(!d||!["ready","stdout","stderr","plot","done","error"].includes(d.type))return;
      send({...d,id:run.id});
      if(d.type==="done"||d.type==="error")stop();
    };
    run.worker.onerror=()=>{if(active===run){send({type:"error",id:run.id,text:"Python/Wasm 加载或执行失败。请检查浏览器兼容性及静态资源。"});stop();}};
    run.worker.postMessage({code:msg.code});
  }catch(e){if(active===run){send({type:"error",id:run.id,text:String(e.message||e).slice(0,1000)});stop();}}
});
send({type:"frame-ready"});
