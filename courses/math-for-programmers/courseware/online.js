"use strict";
(()=>{
  const lab=document.querySelector("[data-online-python]");
  if(!lab)return;
  const editor=lab.querySelector("[data-python-editor]"),run=lab.querySelector("[data-python-run]"),stop=lab.querySelector("[data-python-stop]"),status=lab.querySelector("[data-python-status]"),output=lab.querySelector("[data-python-output]"),plots=lab.querySelector("[data-python-plots]");
  const initial=editor.value,mode=lab.querySelector("[data-python-mode]"),practice=lab.querySelector("[data-python-practice]");
  const starter=lab.querySelector("[data-python-starter]")?.value||"",checks=lab.querySelector("[data-python-checks]")?.value||"";
  const drafts={example:initial,practice:starter};
  let current=mode?.value||"example",activeMode=current,activeCode="";
  const record=lab.querySelector("[data-practice-record]"),practiceId=lab.dataset.practiceId;
  let progress=null,draftStore=null,executionReady=false;
  const draftStatus=lab.querySelector("[data-practice-draft]");
  try{
    if(practiceId&&window.PracticeProgress){
      progress=window.PracticeProgress.createProgressStore(window.localStorage);
      draftStore=window.PracticeProgress.createDraftStore(window.localStorage);
    }
  }catch{}
  if(draftStore){
    const saved=draftStore.read(practiceId);
    if(saved!==null)drafts.practice=saved;
    if(current==="practice")editor.value=drafts.practice;
  }
  function showDraft(message){
    if(!draftStatus)return;
    draftStatus.hidden=current!=="practice";
    if(message)draftStatus.textContent=message;
    else draftStatus.textContent=draftStore?"代码草稿仅保存在当前浏览器，请勿输入敏感信息。":"本地草稿存储不可用，请下载代码备份。";
  }
  editor.addEventListener("input",()=>{
    if(current!=="practice")return;
    drafts.practice=editor.value;
    const saved=draftStore&&draftStore.save(practiceId,editor.value);
    showDraft(saved?"草稿已保存在当前浏览器。":"草稿无法保存，请下载代码备份。");
  });
  function showRecord(saved){
    if(!record)return;
    record.hidden=current!=="practice";
    if(saved===false||!progress){record.textContent="当前浏览器无法保存答题记录；不影响自测。";return;}
    const state=progress.read(practiceId);
    record.textContent="本地自测：尝试 "+state.attempts+" 次 · 通过 "+state.passed+" 次 · 最近结果 "+(state.lastOutcome==="passed"?"通过":state.lastOutcome==="failed"?"未通过":"未练习")+"（非正式认证）";
  }
  function recordOutcome(outcome){
    if(activeMode==="practice"&&executionReady&&progress)showRecord(progress.record(practiceId,outcome)!==null);
  }
  if(mode)mode.addEventListener("change",()=>{
    if(active){mode.value=current;return;}
    drafts[current]=editor.value;current=mode.value;editor.value=drafts[current];
    practice.hidden=current!=="practice";showRecord();showDraft();run.textContent=current==="practice"?"运行自测":"运行 Python";
    output.textContent="";plots.replaceChildren();status.textContent=current==="practice"?"完成 TODO 后运行公开测试。":"准备就绪。点击运行加载 Python。";
  });
  let frame=null,sequence=0,timer=null,active=0,frameReady=false,plotCount=0;
  const NS="http://www.w3.org/2000/svg";
  function add(parent,tag,attrs,text){
    const node=document.createElementNS(NS,tag);
    Object.entries(attrs).forEach(([k,v])=>node.setAttribute(k,String(v)));
    if(text!==undefined)node.textContent=text;
    parent.appendChild(node);return node;
  }
  function plot(raw){
    if(plotCount>=4||typeof raw!=="string"||raw.length>64000)return;
    let m;try{m=JSON.parse(raw);}catch{return;}
    if(!m||typeof m.title!=="string"||!Array.isArray(m.points)||m.points.length<2||m.points.length>1000||!m.points.every(p=>Array.isArray(p)&&p.length===2&&p.every(v=>Number.isFinite(v)&&Math.abs(v)<=1e100)))return;
    plotCount++;
    const fig=document.createElement("figure");fig.className="chart";
    const cap=document.createElement("figcaption");cap.textContent=m.title.slice(0,120);fig.appendChild(cap);
    const svg=add(fig,"svg",{viewBox:"0 0 500 276",role:"img","aria-label":cap.textContent});
    const xs=m.points.map(p=>p[0]),ys=m.points.map(p=>p[1]);
    let x0=Math.min(...xs),x1=Math.max(...xs),y0=Math.min(...ys),y1=Math.max(...ys);
    if(x0===x1){x0-=1;x1+=1;}if(y0===y1){y0-=1;y1+=1;}
    const X=x=>60+(x-x0)/(x1-x0)*400,Y=y=>225-(y-y0)/(y1-y0)*190;
    for(let i=0;i<=4;i++){
      const x=x0+(x1-x0)*i/4,y=y0+(y1-y0)*i/4;
      add(svg,"line",{x1:X(x),x2:X(x),y1:35,y2:225,stroke:"#dce3df"});
      add(svg,"line",{x1:60,x2:460,y1:Y(y),y2:Y(y),stroke:"#dce3df"});
      add(svg,"text",{x:X(x),y:245,"text-anchor":"middle"},Number(x.toPrecision(4)).toString());
      add(svg,"text",{x:53,y:Y(y)+4,"text-anchor":"end"},Number(y.toPrecision(4)).toString());
    }
    add(svg,"polyline",{points:m.points.map(([x,y])=>X(x)+","+Y(y)).join(" "),fill:"none",stroke:"#176e69","stroke-width":2.5});
    plots.appendChild(fig);
  }
  function finish(message){
    clearTimeout(timer);timer=null;active=0;frameReady=false;
    if(frame){frame.remove();frame=null;}
    run.disabled=false;stop.disabled=true;editor.readOnly=false;if(mode)mode.disabled=false;status.textContent=message;
  }
  function timeout(ms,message){clearTimeout(timer);timer=setTimeout(()=>finish(message),ms);}
  window.addEventListener("message",event=>{
    if(!frame||event.source!==frame.contentWindow||event.origin!=="null"||!active)return;
    const d=event.data;if(!d||typeof d!=="object")return;
    if(d.type==="frame-ready"&&!frameReady){
      frameReady=true;frame.contentWindow.postMessage({type:"run",id:active,code:activeCode},"*");return;
    }
    if(d.id!==active)return;
    if(d.type==="ready"){executionReady=true;status.textContent="Python 正在执行…";timeout(15000,"执行超过 15 秒，已终止。");}
    if(d.type==="stdout"||d.type==="stderr"){if(typeof d.text==="string")output.textContent=(output.textContent+d.text.slice(0,32000)).slice(0,33000);}
    if(d.type==="plot")plot(d.text);
    if(d.type==="done"){recordOutcome("passed");finish(activeMode==="practice"?"自测执行完成，请查看逐项结果。":"执行完成。");}
    if(d.type==="error"){recordOutcome("failed");if(typeof d.text==="string")output.textContent=(output.textContent+"\n"+d.text.slice(0,4000)).slice(0,37000);finish(activeMode==="practice"?"自测未通过或执行失败，请查看逐项结果。":"执行失败，请查看输出。");}
  });
  run.addEventListener("click",()=>{
    if(active)return;
    activeMode=current;activeCode=editor.value+(current==="practice"?"\n"+checks:"");
    if(activeCode.length>64000){status.textContent="代码超过 64,000 字符，请下载后本地运行。";return;}
    active=++sequence;executionReady=false;frameReady=false;plotCount=0;output.textContent="";plots.replaceChildren();
    run.disabled=true;stop.disabled=false;editor.readOnly=true;if(mode)mode.disabled=true;status.textContent="正在加载 Python/Wasm（首次可能较慢）…";
    frame=document.createElement("iframe");frame.title="隔离 Python 实验";frame.hidden=true;
    frame.setAttribute("sandbox","allow-scripts");frame.src="runner-frame.html";lab.appendChild(frame);
    timeout(90000,"运行时加载超时，请重试或下载本地实验。");
  });
  stop.addEventListener("click",()=>finish("已停止，可重新运行。"));
  lab.querySelector("[data-python-reset]").addEventListener("click",()=>{if(active)finish("已停止并还原。");editor.value=current==="practice"?starter:initial;if(current==="practice"){drafts.practice=starter;const cleared=draftStore&&draftStore.clear(practiceId);showDraft(cleared?"草稿已清除，答题记录保留。":"本地草稿无法清除，请检查浏览器存储。");}output.textContent="";plots.replaceChildren();status.textContent=current==="practice"?"已还原填空代码。":"已还原课程示例。";});
  lab.querySelector("[data-python-download]").addEventListener("click",()=>{
    const helper="# Standalone plot adapter: matplotlib is optional.\n"
      +"def show_plot(xs, ys, title='Python plot'):\n"
      +"    xs, ys = list(xs), list(ys)\n"
      +"    try:\n        import matplotlib.pyplot as plt\n"
      +"    except ImportError:\n        print(title, list(zip(xs, ys))[:10], '(install matplotlib for chart)')\n"
      +"    else:\n        plt.plot(xs, ys); plt.title(title); plt.show()\n\n";
    const url=URL.createObjectURL(new Blob([helper,editor.value,current==="practice"?"\n"+checks:""],{type:"text/x-python;charset=utf-8"}));
    const a=document.createElement("a");a.href=url;a.download=lab.dataset.exerciseId?lab.dataset.exerciseId.replaceAll(":","-")+".py":(lab.dataset.courseId==="math-for-programmers"?"":lab.dataset.courseId+"-")+"lesson-"+lab.dataset.lessonNumber.padStart(2,"0")+".py";a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
  });
  showRecord();showDraft();run.disabled=false;status.textContent=current==="practice"?"完成 TODO 后运行公开测试。":"准备就绪。点击运行加载 Python。";
})();
