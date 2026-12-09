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
  function bpe(steps=8,text="low lower"){
    if(!Number.isInteger(steps)||steps<0||steps>8||typeof text!=="string"||text.length>200)throw new RangeError("BPE input");
    const enc=new TextEncoder(),dec=new TextDecoder(),bytes=s=>Array.from(enc.encode(s));
    const vocab=Array.from({length:256},(_,i)=>[i]);
    let docs=[...Array(6).fill("low lower lowest"),...Array(3).fill("slow low")].map(bytes);
    const merges=[],history=[];
    function merge(seq,pair,id){
      const out=[];
      for(let i=0;i<seq.length;){
        if(seq[i]===pair[0]&&seq[i+1]===pair[1]){out.push(id);i+=2;}
        else out.push(seq[i++]);
      }
      return out;
    }
    for(let step=0;step<steps;step++){
      const counts=new Map();
      docs.forEach(seq=>{for(let i=0;i+1<seq.length;i++){const key=seq[i]+","+seq[i+1];counts.set(key,(counts.get(key)||0)+1);}});
      const ranked=[...counts].map(([key,count])=>({pair:key.split(",").map(Number),count})).sort((a,b)=>b.count-a.count||a.pair[0]-b.pair[0]||a.pair[1]-b.pair[1]);
      if(!ranked.length)break;
      const {pair,count}=ranked[0],id=256+step;
      vocab[id]=vocab[pair[0]].concat(vocab[pair[1]]);
      const before=docs.reduce((n,s)=>n+s.length,0);
      docs=docs.map(s=>merge(s,pair,id));
      merges.push([pair,id]);history.push({pair,id,count,before,after:docs.reduce((n,s)=>n+s.length,0)});
    }
    const original=bytes(text);let ids=original;
    for(const [pair,id] of merges)ids=merge(ids,pair,id);
    return {merges,history,ids,original,decoded:dec.decode(Uint8Array.from(ids.flatMap(id=>vocab[id]))),tokens:ids.map(id=>({id,bytes:vocab[id]}))};
  }
  function rope(m=0,n=5){
    if(!Number.isInteger(m)||!Number.isInteger(n)||Math.abs(m)>200||Math.abs(n)>200)throw new RangeError("position");
    const q=[1,2,-1,.3],k=[.7,-1,4,.2];
    const rotate=(v,pos)=>{
      const out=[];
      for(let i=0;i<v.length;i+=2){
        const angle=pos/10000**(i/v.length),c=Math.cos(angle),s=Math.sin(angle);
        out.push(v[i]*c-v[i+1]*s,v[i]*s+v[i+1]*c);
      }
      return out;
    };
    const qr=rotate(q,m),kr=rotate(k,n);
    return {q,k,qr,kr,score:dot(qr,kr),relative:dot(q,rotate(k,n-m)),delta:n-m};
  }
  function kvCache(t=7,chunk=3,heads=4,bytesPer=4){
    if(!Number.isInteger(t)||!Number.isInteger(chunk)||t<1||t>32||chunk<1||chunk>t||![1,2,4].includes(heads)||![2,4].includes(bytesPer))throw new RangeError("cache dimensions");
    const offset=t-chunk,mask=Array.from({length:chunk},(_,i)=>Array.from({length:t},(_,j)=>Number(j<=offset+i)));
    return {t,chunk,offset,heads,bytesPer,bytes:2*2*2*t*heads*8*bytesPer,fullScores:t*t,newScores:chunk*t,visibleScores:mask.flat().reduce((s,v)=>s+v,0),mask};
  }
  function lora(rank=2,alpha=4,strength=1){
    if(![1,2].includes(rank)||!Number.isFinite(alpha)||alpha<0||alpha>8||!Number.isFinite(strength)||strength<0||strength>1)throw new RangeError("LoRA input");
    const a=[[1,2],[3,4]].slice(0,rank),b=[[1,0],[0,1]].map(row=>row.slice(0,rank).map(v=>v*strength));
    const scale=alpha/rank,base=[[1,0],[0,1]],x=[1,2];
    const delta=b.map(row=>[0,1].map(j=>scale*row.reduce((s,v,i)=>s+v*a[i][j],0)));
    const merged=base.map((row,i)=>add(row,delta[i]));
    const adapterOutput=add(base.map(row=>dot(row,x)),b.map(row=>scale*dot(row,a.map(r=>dot(r,x)))));
    return {rank,alpha,strength,a,b,scale,delta,merged,adapterOutput,mergedOutput:merged.map(row=>dot(row,x)),trainable:rank*(12+10),full:120};
  }
  if(typeof module!=="undefined"&&module.exports)module.exports={attention,transformer,grpo,bpe,rope,kvCache,lora};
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
      }else if(el.dataset.coreAi==="bpe"){
        const sample=el.querySelector("[data-bpe-sample]").value;
        const m=bpe(vals[0],sample);
        if(m.history.length)visual.append(matrix("训练合并记录：左 ID / 右 ID / 新 ID / 频次 / 合并前后 token 数",m.history.map(r=>[...r.pair,r.id,r.count,r.before,r.after])));
        const tokens=document.createElement("div");tokens.className="bpe-tokens";
        m.tokens.forEach(t=>{const s=document.createElement("span");s.textContent="ID "+t.id+" · "+t.bytes.map(b=>b.toString(16).padStart(2,"0")).join(" ");tokens.append(s);});
        visual.append(tokens);
        output.textContent="原始 UTF-8 字节 "+m.original.length+"；编码 token "+m.ids.length+"；解码："+m.decoded;
      }else if(el.dataset.coreAi==="rope"){
        const m=rope(...vals);
        visual.append(matrix("旋转后的 Q / K（两组二维分量）",[m.qr,m.kr]));
        const ns="http://www.w3.org/2000/svg",svg=document.createElementNS(ns,"svg");
        svg.setAttribute("viewBox","0 0 300 220");svg.setAttribute("role","img");svg.setAttribute("aria-label","第一组二维 Q K 旋转向量");
        const shape=(tag,attrs)=>{const e=document.createElementNS(ns,tag);Object.entries(attrs).forEach(([k,v])=>e.setAttribute(k,v));svg.append(e);return e;};
        shape("line",{x1:20,y1:110,x2:280,y2:110,stroke:"#849a97"});
        shape("line",{x1:150,y1:10,x2:150,y2:210,stroke:"#849a97"});
        [[m.q,"#176e69",true],[m.k,"#a14b27",true],[m.qr,"#176e69",false],[m.kr,"#a14b27",false]].forEach(([v,color,dash])=>{
          const x=150+v[0]*40,y=110-v[1]*40;
          shape("line",{x1:150,y1:110,x2:x,y2:y,stroke:color,"stroke-width":dash?1.5:3,"stroke-dasharray":dash?"4 4":"none"});
          shape("circle",{cx:x,cy:y,r:dash?2:4,fill:color});
        });
        visual.append(svg);
        const caption=document.createElement("p");caption.textContent="绿色 Q、棕色 K；虚线为原始向量，实线为旋转向量。图仅展示第一对分量，点积使用完整四维。";visual.append(caption);
        output.textContent="位差 n−m="+m.delta+"；旋转点积 "+fmt(m.score)+"；相对旋转点积 "+fmt(m.relative)+"。";
      }else if(el.dataset.coreAi==="kv-cache"){
        const t=vals[0],chunk=Math.min(t,vals[1]);params[1].max=String(t);params[1].value=String(chunk);
        params[1].closest("label").querySelector("output").textContent=String(chunk);
        const m=kvCache(t,chunk,Number(el.querySelector("[data-kv-heads]").value),Number(el.querySelector("[data-kv-bytes]").value));
        visual.append(matrix("矩形因果掩码：1 可见，0 屏蔽",m.mask,true),matrix("分数矩阵元素：完整 / 当前 chunk / 当前可见",[[m.fullScores,m.newScores,m.visibleScores]]));
        output.textContent="历史 offset "+m.offset+"；KV payload "+m.bytes+" B；当前分数矩阵 "+m.chunk+"×"+m.t+"；可见元素 "+m.visibleScores+"。";
      }else if(el.dataset.coreAi==="lora"){
        const m=lora(...vals);
        visual.append(matrix("A（r×2）",m.a),matrix("B（2×r）",m.b),matrix("低秩增量 α/r · BA",m.delta),matrix("合并权重 W₀+ΔW",m.merged),matrix("Adapter 与合并前向",[m.adapterOutput,m.mergedOutput]));
        output.textContent="12→10 层可训练参数 "+m.trainable+" / "+m.full+"；缩放 "+fmt(m.scale)+"；前向最大差 "+fmt(Math.max(...m.adapterOutput.map((v,i)=>Math.abs(v-m.mergedOutput[i]))))+"。";
      }else if(el.dataset.coreAi==="grpo"){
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
    el.querySelector("[data-ai-reset]").addEventListener("click",()=>{params.forEach(p=>{if(el.dataset.coreAi==="kv-cache"&&p===params[1])p.max="32";p.value=p.defaultValue;});el.querySelectorAll("[data-kv-heads],[data-kv-bytes]").forEach(s=>s.selectedIndex=0);if(check)check.checked=check.defaultChecked;if(stage)stage.selectedIndex=0;const sample=el.querySelector("[data-bpe-sample]");if(sample)sample.selectedIndex=0;render();});
    el.querySelector("[data-ai-controls]").hidden=false;render();
  });
})();
