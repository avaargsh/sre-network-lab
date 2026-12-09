"use strict";
(function(){
  const dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0);
  const sum=a=>a.reduce((s,x)=>s+x,0);
  const mean=a=>sum(a)/a.length;
  const add=(a,b)=>a.map((v,i)=>v+b[i]);
  const norm=a=>{const m=mean(a),d=Math.sqrt(mean(a.map(v=>(v-m)**2))+1e-5);return a.map(v=>(v-m)/d);};
  const softmax=a=>{const m=Math.max(...a),e=a.map(v=>Math.exp(v-m)),z=sum(e);return e.map(v=>v/z);};
  function attention(query=0,causal=true){
    if(!Number.isFinite(query)||query<0||query>10)throw new RangeError("query");
    const q=[[1,0],query===0?[0,1]:[query,1],[1,1]],k=[[1,0],[0,1],[1,1]],v=[[3,0],[0,4],[5,5]];
    const scores=q.map(row=>k.map(key=>dot(row,key)/Math.sqrt(2)));
    const weights=scores.map((row,i)=>softmax(row.map((s,j)=>causal&&j>i?-Infinity:s)));
    const output=weights.map(row=>[0,1].map(j=>sum(row.map((w,i)=>w*v[i][j]))));
    return {q,k,v,scores,weights,output,causal};
  }
  function transformer(scale=1){
    if(!Number.isFinite(scale)||scale<0||scale>2)throw new RangeError("FFN scale");
    const x=[[1,0,0,1],[.1,2,1,0],[1.2,1,0,3]],normalized=x.map(norm);
    const heads=[0,2].map(start=>normalized.map((row,t)=>{
      const qr=row.slice(start,start+2),keys=normalized.slice(0,t+1).map(r=>r.slice(start,start+2));
      const weights=softmax(keys.map(k=>dot(qr,k)/Math.sqrt(2)));
      return [0,1].map(j=>sum(weights.map((w,i)=>w*keys[i][j])));
    }));
    const mixed=x.map((_,i)=>heads[0][i].concat(heads[1][i]));
    const residual=x.map((row,i)=>add(row,mixed[i]));
    // Notebook W1 duplicates each feature; W2 combines both copies with .2.
    const normalized2=residual.map(norm),ffn=normalized2.map(row=>row.map(v=>.4*scale*Math.max(0,v)));
    const output=residual.map((r,i)=>add(r,ffn[i]));
    return {x,normalized,heads,mixed,residual,normalized2,ffn,output};
  }
  function grpo(...rewards){
    if(rewards.length!==4||rewards.some(r=>!Number.isFinite(r)||r<0||r>1))throw new RangeError("rewards");
    const m=mean(rewards),sd=Math.sqrt(mean(rewards.map(r=>(r-m)**2)));
    return {rewards,mean:m,std:sd,advantages:rewards.map(r=>(r-m)/(sd+1e-8))};
  }
  if(typeof module!=="undefined"&&module.exports)module.exports={attention,transformer,grpo};
  if(typeof document==="undefined")return;
  const fmt=v=>Math.abs(v)<.0000005?"0":v.toFixed(3);
  function matrix(title,rows,heat=false){
    const fig=document.createElement("figure");fig.className="ai-matrix";
    const cap=document.createElement("figcaption");cap.textContent=title;fig.append(cap);
    const table=document.createElement("table");table.setAttribute("aria-label",title);
    const head=document.createElement("tr");const corner=document.createElement("th");corner.textContent="行 / 列";head.append(corner);
    rows[0].forEach((_,j)=>{const th=document.createElement("th");th.scope="col";th.textContent=String(j+1);head.append(th);});table.append(head);
    rows.forEach((row,i)=>{
      const tr=document.createElement("tr"),th=document.createElement("th");th.scope="row";th.textContent=String(i+1);tr.append(th);
      row.forEach(v=>{const td=document.createElement("td");td.textContent=fmt(v);if(heat){td.style.backgroundColor="rgba(23,110,105,"+(.06+.65*v)+")";if(v>.7)td.style.color="#fff";}tr.append(td);});table.append(tr);
    });fig.append(table);return fig;
  }
  document.querySelectorAll("[data-core-ai]").forEach(el=>{
    const params=[...el.querySelectorAll("input[type=range]")],check=el.querySelector("input[type=checkbox]"),stage=el.querySelector("[data-ai-stage]"),output=el.querySelector("[data-ai-result]"),visual=el.querySelector("[data-ai-visual]");
    function render(){
      const vals=params.map(p=>Number(p.value));
      params.forEach(p=>{p.closest("label").querySelector("output").textContent=p.value;});
      visual.replaceChildren();
      if(el.dataset.coreAi==="attention"){
        const m=attention(vals[0],check.checked);
        visual.append(matrix("QKᵀ / √2（掩码前）",m.scores),matrix("注意力权重（逐行归一化）",m.weights,true),matrix("输出 AV",m.output));
        output.textContent="第二个 query 的第一个 key 权重："+fmt(m.weights[1][0])+"；第一个 query 的未来权重："+fmt(m.weights[0][2])+"。";
      }else if(el.dataset.coreAi==="transformer"){
        const m=transformer(vals[0]);
        const states=[["输入 X",m.x],["第一次 LayerNorm",m.normalized],["Head 1",m.heads[0]],["Head 2",m.heads[1]],["拼接与单位输出投影",m.mixed],["残差 U=X+MHA",m.residual],["第二次 LayerNorm",m.normalized2],["FFN 增量",m.ffn],["最终 Y=U+FFN",m.output]];
        visual.append(matrix(states[Number(stage.value)][0],states[Number(stage.value)][1]));
        output.textContent="第一个 token 的最终输出："+m.output[0].map(fmt).join(", ")+"；FFN 缩放："+vals[0]+"。";
      }else{
        const m=grpo(...vals);
        visual.append(matrix("四个回答的奖励",[m.rewards]),matrix("组内相对优势",[m.advantages]));
        const bars=document.createElement("div");bars.className="ai-bars";
        m.advantages.forEach((v,i)=>{const row=document.createElement("div"),label=document.createElement("span"),track=document.createElement("div"),bar=document.createElement("span");
          label.textContent="回答 "+(i+1)+"："+fmt(v);track.className="ai-bar-track";bar.className=v<0?"negative":"positive";
          bar.style.width=Math.min(50,Math.abs(v)/2*50)+"%";bar.style.left=v<0?(50-Math.min(50,Math.abs(v)/2*50))+"%":"50%";track.append(bar);row.append(label,track);bars.append(row);});
        visual.append(bars);
        output.textContent="均值 "+fmt(m.mean)+"；总体标准差 "+fmt(m.std)+"；优势和 "+fmt(sum(m.advantages))+(m.std===0?"；组内无相对奖励信号。":"。");
      }
    }
    el.addEventListener("input",render);el.addEventListener("change",render);
    el.querySelector("[data-ai-reset]").addEventListener("click",()=>{params.forEach(p=>p.value=p.defaultValue);if(check)check.checked=check.defaultChecked;if(stage)stage.selectedIndex=0;render();});
    el.querySelector("[data-ai-controls]").hidden=false;render();
  });
})();
