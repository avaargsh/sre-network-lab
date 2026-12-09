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
  function dpo(shift=0,beta=.4){
    if(!Number.isFinite(shift)||Math.abs(shift)>4||!Number.isFinite(beta)||beta<0||beta>2)throw new RangeError("DPO input");
    const reference=[.3,-.4,.1],policy=[.3-shift,-.4+shift,.1];
    const ref=softmax(reference),p=softmax(policy);
    const margin=Math.log(p[1]/ref[1])-Math.log(p[0]/ref[0]);
    const z=-beta*margin,loss=Math.max(z,0)+Math.log1p(Math.exp(-Math.abs(z)));
    return {margin,loss,chosen:p[1],rejected:p[0],other:p[2],referenceChosen:ref[1],reference:ref,policy:p};
  }
  function ppo(ratio=1.5,advantage=2,eps=.2,gamma=.9,lam=.8){
    if(![ratio,advantage,eps,gamma,lam].every(Number.isFinite)||ratio<=0||ratio>3||Math.abs(advantage)>2||eps<0||eps>1||gamma<0||gamma>1||lam<0||lam>1)throw new RangeError("PPO input");
    const clipped=Math.min(Math.max(ratio,1-eps),1+eps);
    const raw=ratio*advantage,bounded=clipped*advantage,objective=Math.min(raw,bounded);
    const deltas=[gamma*.4-.2,1-.4],gae=[deltas[0]+gamma*lam*deltas[1],deltas[1]];
    return {ratio,advantage,eps,clipped,raw,bounded,objective,actorLoss:-objective,deltas,gae};
  }
  function rooflineLab(m=1024,n=1024,k=1024,b=2,peak=100,bw=1000){
    if(![m,n,k].every(v=>Number.isSafeInteger(v)&&v>=1&&v<=4096)||![2,4].includes(b)||![peak,bw].every(v=>Number.isFinite(v)&&v>0&&v<=4000))throw new RangeError("GEMM budget");
    const flops=2*m*n*k,traffic=(m*k+k*n+m*n)*b,intensity=flops/traffic,ridge=peak*1000/bw,bandwidthTF=bw*intensity/1000;
    return {flops,traffic,intensity,ridge,peak,bw,bandwidthTF,boundTF:Math.min(peak,bandwidthTF),limit:intensity<ridge?"bandwidth":intensity>ridge?"compute":"ridge",unfused:5*1024*4,fused:3*1024*4};
  }
  function memoryLab(billions=7,gradBytes=2,master=true,activation=0,workspace=0,capacity=64){
    if(!Number.isFinite(billions)||billions<0||billions>32||!Number.isSafeInteger(billions*1e9)||![2,4].includes(gradBytes)||typeof master!=="boolean"||![activation,workspace,capacity].every(v=>Number.isFinite(v)&&v>=0&&v<=256))throw new RangeError("memory budget");
    const p=billions*1e9,gib=2**30;
    const parts={weights:2*p,gradients:gradBytes*p,master:master?4*p:0,adam_m:4*p,adam_v:4*p,activations:activation*gib,workspace:workspace*gib};
    const persistent=parts.weights+parts.gradients+parts.master+parts.adam_m+parts.adam_v,total=Object.values(parts).reduce((s,v)=>s+v,0),headroom=capacity*gib-total;
    return {parts,persistent,total,headroom,fits:headroom>=0,capacityBytes:capacity*gib};
  }
  function batchingLab(slots=2,prompt=4,count=5){
    if(!Number.isInteger(slots)||slots<1||slots>4||!Number.isInteger(prompt)||prompt<1||prompt>8||!Number.isInteger(count)||count<1||count>10)throw new RangeError("batching dimensions");
    const trace=[["A",0,prompt,count],["B",0,1,1],["C",1,1,2],["D",2,1,1]];
    function schedule(continuous){
      const pending=trace.map(([id,arrival,p,g])=>({id,arrival,p,g,count:g,first:null,admitted:null}));
      const waiting=[],active=[],metrics={},frames=[];
      let clock=0;
      while(pending.length||waiting.length||active.length){
        while(pending.length&&pending[0].arrival<=clock)waiting.push(pending.shift());
        if(continuous||!active.length){
          while(waiting.length&&active.length<slots){const req=waiting.shift();req.admitted=clock;active.push(req);}
        }
        const frame={};
        for(const [id,arrival] of trace)frame[id]=clock<arrival?"not-arrived":metrics[id]?"done":"waiting";
        for(const req of [...active]){
          if(req.p>0){frame[req.id]="prefill";req.p--;}
          else{
            frame[req.id]="decode";req.g--;
            if(req.first===null)req.first=clock+1;
            if(req.g===0){
              const end=clock+1;
              metrics[req.id]={ttft:req.first-req.arrival,e2e:end-req.arrival,tpot:req.count>1?(end-req.first)/(req.count-1):null,admitted:req.admitted,first:req.first,end};
              active.splice(active.indexOf(req),1);
            }
          }
        }
        frames.push(frame);clock++;
      }
      return {metrics,frames,makespan:clock,meanTTFT:Object.values(metrics).reduce((s,v)=>s+v.ttft,0)/trace.length,utilization:frames.reduce((s,f)=>s+Object.values(f).filter(v=>v==="prefill"||v==="decode").length,0)/(clock*slots)};
    }
    return {trace,slots,static:schedule(false),continuous:schedule(true)};
  }
  function ddpLab(split=1,w=1){
    if(![1,2,3].includes(split)||!Number.isFinite(w)||w<0||w>2)throw new RangeError("DDP input");
    const rows=[[1,3],[2,0],[3,1],[4,2]],ranks=[rows.slice(0,split),rows.slice(split)],counts=ranks.map(r=>r.length);
    const grad=([x,y])=>2*x*(w*x-y),sums=ranks.map(r=>r.reduce((s,row)=>s+grad(row),0)),means=sums.map((s,i)=>s/counts[i]);
    const total=counts.reduce((s,n)=>s+n,0),world=counts.length,serial=rows.reduce((s,row)=>s+grad(row),0)/total,wrong=means.reduce((s,v)=>s+v,0)/world,scaled=sums.map(s=>s*world/total),correct=scaled.reduce((s,v)=>s+v,0)/world;
    return {ranks,counts,sums,means,scaled,serial,wrong,correct,updatedWrong:w-.01*wrong,updatedCorrect:w-.01*correct};
  }
  function tpLab(split=2,mode="column",bias=true){
    if(![1,2,3].includes(split)||!["row","column"].includes(mode)||typeof bias!=="boolean")throw new RangeError("TP input");
    const x=[[1,2,3,4],[4,3,2,1]],w=[[1,2,3,4],[2,3,4,5],[3,4,5,6],[4,5,6,7]],b=[1,2,3,4];
    const mm=(a,c)=>a.map(row=>c[0].map((_,j)=>row.reduce((s,v,i)=>s+v*c[i][j],0)));
    const full=mm(x,w);
    const inputs=mode==="column"?[x,x]:[x.map(r=>r.slice(0,split)),x.map(r=>r.slice(split))];
    const weights=mode==="column"?[w.map(r=>r.slice(0,split)),w.map(r=>r.slice(split))]:[w.slice(0,split),w.slice(split)];
    const local=inputs.map((a,i)=>mm(a,weights[i]));
    const combined=local[0].map((row,i)=>mode==="column"?row.concat(local[1][i]):row.map((v,j)=>v+local[1][i][j]));
    const output=combined.map(row=>row.map((v,j)=>v+(bias?b[j]:0)));
    const duplicatedBias=mode==="row"?combined.map(row=>row.map((v,j)=>v+(bias?2*b[j]:0))):null;
    return {x,w,b,mode,split,inputs,weights,local,full,combined,output,duplicatedBias};
  }
  function ppLab(p=4,m=8){
    if(!Number.isInteger(p)||p<1||p>8||!Number.isInteger(m)||m<1||m>32)throw new RangeError("PP input");
    const makespan=p+m-1,frames=Array.from({length:p},(_,s)=>Array.from({length:makespan},(_,t)=>t>=s&&t-s<m?t-s:null));
    const busy=frames.flat().filter(v=>v!==null).length,slots=p*makespan,utilization=busy/slots;
    return {p,m,makespan,frames,busy,slots,idle:slots-busy,utilization,bubble:1-utilization};
  }
  function ringLab(p=4,chunkBytes=256){
    if(!Number.isInteger(p)||p<2||p>8||!Number.isInteger(chunkBytes)||chunkBytes<128||chunkBytes>1024||chunkBytes%128)throw new RangeError("ring input");
    const rows=Array.from({length:p},(_,r)=>Array.from({length:2*p},(_,i)=>(r===0?1:r*10)*(i+1)));
    const reduced=rows[0].map((_,i)=>rows.reduce((s,row)=>s+row[i],0));
    const copy=c=>({values:[...c.values],contributors:[...c.contributors]});
    let cells=rows.map((row,r)=>Array.from({length:p},(_,k)=>({values:row.slice(2*k,2*k+2),contributors:[r]})));
    const frames=[{phase:"initial",cells,moves:[]}],mod=x=>(x%p+p)%p;
    for(const phase of ["reduce-scatter","all-gather"]){
      for(let step=0;step<p-1;step++){
        const next=cells.map(row=>row.map(copy)),moves=[];
        for(let from=0;from<p;from++){
          const to=(from+1)%p,k=mod(from-step-(phase==="reduce-scatter"?1:0)),src=cells[from][k],dst=cells[to][k];
          next[to][k]=phase==="reduce-scatter"?{values:src.values.map((v,i)=>v+dst.values[i]),contributors:src.contributors.concat(dst.contributors)}:copy(src);
          moves.push({from,to,chunk:k});
        }
        cells=next;frames.push({phase,cells,moves});
      }
    }
    return {p,chunkBytes,payload:p*chunkBytes,sentBytes:2*(p-1)*chunkBytes,rows,reduced,frames};
  }
  function zeroLab(n=8,world=8,layer=1,activation=4,workspace=0,capacity=24){
    if(![n,world,layer,activation,workspace,capacity].every(Number.isFinite)||!Number.isInteger(n)||n<1||n>16||![1,2,4,8,16].includes(world)||layer<0||layer>n||activation<0||activation>32||workspace<0||workspace>32||capacity<8||capacity>192)throw new RangeError("ZeRO input");
    const params=n*1e9,stages=Array.from({length:4},(_,stage)=>{
      const parts={weights:2*params/(stage>=3?world:1),gradients:2*params/(stage>=2?world:1),optimizer:12*params/(stage>=1?world:1)};
      const persistent=Object.values(parts).reduce((a,b)=>a+b,0),gather=stage===3&&world>1?2*layer*1e9:0;
      const total=persistent+gather+(activation+workspace)*1e9,headroom=capacity*1e9-total;
      return {stage,parts,persistent,gather,total,headroom,fits:headroom>=0};
    });
    return {n,world,layer,activation,workspace,capacity,stages};
  }
  function pagedLab(n=8,a=33,b=80,c=1,retry=48,reserve=0){
    if(![n,a,b,c,retry,reserve].every(Number.isInteger)||n<2||n>16||![a,b,c,retry].every(v=>v>=1&&v<=128)||reserve<0||reserve>32)throw new RangeError("paged input");
    const perToken=2*32*8*128*2,block=16,blockBytes=block*perToken;
    const held={},frames=[];
    function snapshot(status,message){
      const state=Object.fromEntries(Object.entries(held).map(([k,v])=>[k,{tokens:v.tokens,blocks:[...v.blocks]}]));
      const used=Object.values(state).reduce((s,r)=>s+r.blocks.length,0),tokens=Object.values(state).reduce((s,r)=>s+r.tokens,0);
      frames.push({status,message,held:state,free:n-used,unused:used*block-tokens,allocatedBytes:used*blockBytes,payloadBytes:tokens*perToken});
    }
    function admit(key,tokens){
      if(held[key]){snapshot("skipped",key+" 已持有分片，不重复接纳");return;}
      const occupied=new Set(Object.values(held).flatMap(r=>r.blocks)),free=Array.from({length:n},(_,i)=>i).filter(i=>!occupied.has(i)),need=Math.ceil(tokens/block);
      if(need>free.length){snapshot("rejected",key+" 需 "+need+" 块，可用 "+free.length+" 块：未接纳");return;}
      held[key]={tokens,blocks:free.slice(0,need)};snapshot("admitted",key+" 接纳 "+need+" 块");
    }
    snapshot("initial","初始空池");admit("a",a+reserve);admit("b",b+reserve);admit("c",c+reserve);
    if(held.a){delete held.a;snapshot("released","释放 a 的全部块");}else snapshot("skipped","a 未被接纳，无块可释放");
    admit("c",retry+reserve);
    return {n,perToken,block,blockBytes,frames};
  }
  function prefixLab(tenant=0,model=0,adapter=0,q=0,branch=true){
    if(![tenant,model,adapter].every(v=>v===0||v===1)||!Number.isInteger(q)||q<0||q>5||typeof branch!=="boolean")throw new RangeError("prefix input");
    const queries=[[1,2,3,9],[1,2,8,9],[1,2,3,4],[9,2,3,4],[1,2],[1,9,3,4]];
    const query=queries[q],scope=["tenant-"+(tenant?"b":"a"),"model-v"+(model+1),"adapter-"+(adapter?"b":"a")];
    const roots=new Map(),cachedScope=JSON.stringify(["tenant-a","model-v1","adapter-a"]);
    const root=new Map();roots.set(cachedScope,root);
    for(const seq of branch?[[1,2,3,4],[1,2,8]]:[[1,2,3,4]]){
      let node=root;for(const token of seq){if(!node.has(token))node.set(token,new Map());node=node.get(token);}
    }
    const visible=roots.get(JSON.stringify(scope))??new Map();
    let node=visible,hit=0;
    for(const token of query){if(!node.has(token))break;hit++;node=node.get(token);}
    const path=query.slice(0,hit),nodes=[];
    function walk(tree,prev=[]){for(const [token,children] of tree){const next=[...prev,token];nodes.push({token,path:next,matched:next.length<=hit&&next.every((v,i)=>v===query[i])});walk(children,next);}}
    walk(visible);
    return {scope,query,hit,miss:query.length-hit,rate:hit/query.length,path,nodes};
  }
  function servingLab(pool=5,slots=2,cache=true,compatible=false){
    if(!Number.isInteger(pool)||pool<2||pool>12||!Number.isInteger(slots)||slots<1||slots>4||typeof cache!=="boolean"||typeof compatible!=="boolean")throw new RangeError("serving input");
    const pinned=cache?1:0;
    const trace=[["A",0,8,4,true],["B",0,6,2,true],["C",1,8,2,compatible],["D",2,4,1,true]];
    const requests=trace.map(([id,arrival,prompt,gen,same])=>{const hit=cache&&same?4:0,blocks=Math.ceil((prompt+gen-hit)/4);return {id,arrival,prompt,gen,same,hit,blocks,rejected:blocks+pinned>pool,admitted:null,first:null,end:null,ttft:null};});
    const waiting=[],active=[],frames=[];let clock=0,peakBlocks=pinned;
    while(requests.some(r=>!r.rejected&&r.end===null)||clock<=Math.max(...requests.map(r=>r.arrival))){
      for(const r of requests)if(!r.rejected&&r.arrival===clock)waiting.push(r);
      let privateBlocks=active.reduce((s,r)=>s+r.blocks,0);
      while(waiting.length&&active.length<slots&&privateBlocks+waiting[0].blocks+pinned<=pool){
        const r=waiting.shift();r.admitted=clock;active.push(r);privateBlocks+=r.blocks;
      }
      const states={};for(const r of requests)states[r.id]=clock<r.arrival?"not-arrived":r.rejected?"rejected":r.end!==null?"done":r.admitted===null?"waiting":"prefill";
      for(const r of active){const age=clock-r.admitted;if(age>=r.prompt-r.hit){states[r.id]="decode";if(r.first===null){r.first=clock+1;r.ttft=r.first-r.arrival;}if(age===r.prompt-r.hit+r.gen-1)r.end=clock+1;}}
      const used=pinned+privateBlocks;peakBlocks=Math.max(peakBlocks,used);
      frames.push({states,used,privateBlocks,active:active.length});for(let i=active.length-1;i>=0;i--)if(active[i].end!==null)active.splice(i,1);
      clock++;
    }
    return {pool,slots,cache,compatible,pinned,requests,frames,makespan:clock,peakBlocks};
  }
  function sftLab(multi=1,limit=16,score=0,mask=true){
    if(![0,1].includes(multi)||!Number.isInteger(limit)||limit<4||limit>20||!Number.isInteger(score)||score<0||score>3||typeof mask!=="boolean")throw new RangeError("SFT input");
    const turns=[["user",[1,2]],["assistant",[3,4]],...(multi?[["user",[7]],["assistant",[8]]]:[])];
    const ids=[],supervised=[],roles=[];
    for(const [role,body] of turns){
      ids.push(role==="user"?90:91,...body,92);
      supervised.push(false,...Array(body.length+1).fill(role==="assistant"));
      roles.push("role",...Array(body.length).fill(role),role+" EOS");
    }
    const required=ids.length-1;
    if(required>limit)return {rejected:true,required,rows:[],labels:[],valid:0,loss:null};
    while(ids.length<limit+1){ids.push(93);supervised.push(false);roles.push("padding");}
    const rows=ids.slice(0,-1).map((input,i)=>{
      const next=ids[i+1],assistant=supervised[i+1],keep=mask?assistant:next!==93;
      const targetScore=assistant?score:0,loss=keep?Math.log1p(3*Math.exp(-targetScore)):null;
      return {input,next,role:roles[i+1],label:keep?next:-100,loss};
    });
    const labels=rows.map(r=>r.label),valid=labels.filter(v=>v!==-100).length;
    return {rejected:false,required,rows,labels,valid,loss:rows.reduce((s,r)=>s+(r.loss??0),0)/valid};
  }
  function qloraLab(group=7,factor=1,zero=false){
    if(!Number.isInteger(group)||group<1||group>7||!Number.isInteger(factor)||factor<0||factor>5||typeof zero!=="boolean")throw new RangeError("INT4 input");
    const values=zero?Array(7).fill(0):[-1.2,-.3,0,.26,1,1.4*factor,-.9],groups=[];
    // Python round() uses nearest-even at exact ties, not JavaScript Math.round().
    const roundEven=x=>{const a=Math.abs(x),low=Math.floor(a),fraction=a-low;return Math.sign(x)*(fraction===.5?(low%2===0?low:low+1):Math.round(a));};
    for(let i=0;i<values.length;i+=group){
      const v=values.slice(i,i+group),scale=Math.max(...v.map(Math.abs))/7||1;
      const codes=v.map(x=>Math.max(-7,Math.min(7,roundEven(x/scale)))+7),packed=[];
      for(let j=0;j<codes.length;j+=2)packed.push((codes[j]<<4)|(codes[j+1]??7));
      const decoded=packed.flatMap(byte=>[byte>>4,byte&15]).slice(0,v.length);
      const restored=decoded.map(c=>(c-7)*scale),error=Math.max(...v.map((x,j)=>Math.abs(x-restored[j])));
      groups.push({values:v,scale,codes,packed,restored,error});
    }
    const restored=groups.flatMap(g=>g.restored),packedBytes=groups.reduce((s,g)=>s+g.packed.length,0),scaleBytes=groups.length*4,rawBytes=values.length*4;
    return {values,groups,restored,packedBytes,scaleBytes,rawBytes,totalBytes:packedBytes+scaleBytes,maxError:Math.max(...groups.map(g=>g.error))};
  }
  function rewardLab(quality=2,length=0,bias=0){
    if(![quality,length,bias].every(Number.isInteger)||quality<-2||quality>4||length<-2||length>2||bias<-5||bias>5)throw new RangeError("reward input");
    const score=([q,l])=>quality*q+length*l+bias;
    function evaluate(chosen,rejected){
      const pairs=chosen.map((a,i)=>{
        const b=rejected[i],plus=score(a),minus=score(b),delta=plus-minus;
        const prob=1/(1+Math.exp(-delta)),reverseProb=1/(1+Math.exp(delta));
        const loss=Math.max(0,-delta)+Math.log1p(Math.exp(-Math.abs(delta)));
        return {a,b,plus,minus,delta,prob,reverseProb,loss};
      });
      return {pairs,loss:pairs.reduce((s,p)=>s+p.loss,0)/pairs.length,correct:pairs.filter(p=>p.delta>0).length,ties:pairs.filter(p=>p.delta===0).length};
    }
    return {quality,length,bias,train:evaluate([[1,0],[1,2],[1,-1],[1,1]],[[0,2],[0,-1],[0,1],[0,0]]),held:evaluate([[1,3],[1,-3]],[[0,-3],[0,3]])};
  }
  function reinforceLab(theta=.7,b=0){
    if(!Number.isFinite(theta)||theta< -3||theta>3||!Number.isFinite(b)||b<-.5||b>1.5)throw new RangeError("REINFORCE input");
    const p=1/(1+Math.exp(-theta)),exact=p*(1-p),estimates=[b*p,(1-b)*(1-p)],expected=(1-p)*estimates[0]+p*estimates[1],variance=p*(1-p)*(estimates[1]-estimates[0])**2;
    return {p,exact,expected,estimates,variance,optimal:1-p,without:p*(1-p)**3};
  }
  if(typeof module!=="undefined"&&module.exports)module.exports={attention,transformer,grpo,bpe,rope,kvCache,lora,dpo,ppo,rooflineLab,memoryLab,batchingLab,ddpLab,tpLab,ppLab,ringLab,zeroLab,pagedLab,prefixLab,servingLab,sftLab,qloraLab,rewardLab,reinforceLab};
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
      }else if(el.dataset.coreAi==="dpo"){
        const m=dpo(...vals);
        visual.append(matrix("三种响应概率：第 1 行 reference，第 2 行 policy；列为 rejected / chosen / other",[m.reference,m.policy],true));
        const bars=document.createElement("div");bars.className="ai-bars";
        [["参考 chosen",m.referenceChosen],["当前 chosen",m.chosen],["当前 rejected",m.rejected]].forEach(([name,value])=>{
          const row=document.createElement("div"),label=document.createElement("span"),track=document.createElement("div"),bar=document.createElement("span");
          label.textContent=name+"："+fmt(value);track.className="ai-prob-track";bar.style.width=(100*value)+"%";track.append(bar);row.append(label,track);bars.append(row);
        });
        visual.append(bars);
        output.textContent="相对偏好 margin "+fmt(m.margin)+"；DPO loss "+fmt(m.loss)+"；参考 chosen "+fmt(m.referenceChosen)+"；当前 chosen "+fmt(m.chosen)+"。";
      }else if(el.dataset.coreAi==="ppo"){
        const m=ppo(...vals);
        const ns="http://www.w3.org/2000/svg",svg=document.createElementNS(ns,"svg");
        svg.setAttribute("viewBox","0 0 340 210");svg.setAttribute("role","img");svg.setAttribute("aria-label","PPO 裁剪代理目标曲线与当前概率比");
        const shape=(tag,attrs)=>{const e=document.createElementNS(ns,tag);Object.entries(attrs).forEach(([k,v])=>e.setAttribute(k,v));svg.append(e);return e;};
        const X=x=>35+x*94,Y=y=>100-y*14;
        shape("rect",{x:X(1-m.eps),y:12,width:188*m.eps,height:176,fill:"#27966b",opacity:.09});
        shape("line",{x1:35,y1:100,x2:317,y2:100,stroke:"#849a97"});
        shape("line",{x1:35,y1:12,x2:35,y2:188,stroke:"#849a97"});
        [0,1,2,3].forEach(x=>{const e=shape("text",{x:X(x),y:203,"text-anchor":"middle",fill:"currentColor","font-size":10});e.textContent=String(x);});
        [-6,0,6].forEach(y=>{const e=shape("text",{x:29,y:Y(y)+3,"text-anchor":"end",fill:"currentColor","font-size":10});e.textContent=String(y);});
        const samples=Array.from({length:301},(_,i)=>i/100);
        const path=fn=>samples.map((x,i)=>(i?"L":"M")+X(x).toFixed(2)+" "+Y(fn(x)).toFixed(2)).join(" ");
        shape("path",{d:path(x=>x*m.advantage),stroke:"#a14b27","stroke-width":1.5,"stroke-dasharray":"4 3",fill:"none"});
        shape("path",{d:path(x=>Math.min(x*m.advantage,Math.min(Math.max(x,1-m.eps),1+m.eps)*m.advantage)),stroke:"#176e69","stroke-width":2.5,fill:"none"});
        shape("circle",{cx:X(m.ratio),cy:Y(m.objective),r:4,fill:"#176e69"});
        visual.append(svg);
        const legend=document.createElement("p");legend.textContent="横轴概率比 ρ；纵轴代理目标。棕色虚线：未裁剪；绿色实线：取 min 后的目标；浅绿区域为裁剪区间。";visual.append(legend);
        visual.append(matrix("两步 TD residual 与 GAE：[t=0,t=1]",[m.deltas,m.gae]));
        output.textContent="未裁剪 "+fmt(m.raw)+"；裁剪分支 "+fmt(m.bounded)+"；代理目标 "+fmt(m.objective)+"；actor loss "+fmt(m.actorLoss)+"；GAE ["+m.gae.map(fmt).join(", ")+"]。";
      }else if(el.dataset.coreAi==="roofline"){
        const m=rooflineLab(...vals);
        const ns="http://www.w3.org/2000/svg",svg=document.createElementNS(ns,"svg");
        svg.setAttribute("viewBox","0 0 360 238");svg.setAttribute("role","img");svg.setAttribute("aria-label","Roofline 双对数理论吞吐上界");
        const shape=(tag,attrs)=>{const e=document.createElementNS(ns,tag);Object.entries(attrs).forEach(([k,v])=>e.setAttribute(k,v));svg.append(e);return e;};
        const label=(x,y,t,align="middle")=>{const e=shape("text",{x,y,"text-anchor":align,fill:"currentColor","font-size":10});e.textContent=t;};
        const X=x=>45+(Math.log10(x)+1)/5*290,Y=y=>200-(Math.log10(y)+2)/5*178;
        for(const x of [.1,1,10,100,1000,10000]){shape("line",{x1:X(x),x2:X(x),y1:22,y2:200,stroke:"#849a97",opacity:.22});label(X(x),215,String(x));}
        for(const y of [.01,.1,1,10,100,1000]){shape("line",{x1:45,x2:335,y1:Y(y),y2:Y(y),stroke:"#849a97",opacity:.22});label(38,Y(y)+3,String(y),"end");}
        const curve=[.1,m.ridge,10000].filter(x=>x>=.1&&x<=10000).sort((a,b)=>a-b);
        shape("path",{d:curve.map((x,i)=>(i?"L":"M")+X(x)+" "+Y(Math.min(m.peak,m.bw*x/1000))).join(" "),stroke:"#176e69","stroke-width":3,fill:"none"});
        shape("line",{x1:X(m.ridge),x2:X(m.ridge),y1:22,y2:200,stroke:"#a14b27","stroke-dasharray":"4 3"});
        shape("circle",{cx:X(m.intensity),cy:Y(m.boundTF),r:4.5,fill:"#a14b27"});
        label(190,232,"算术强度 FLOPs/B");label(45,13,"TFLOP/s","start");
        visual.append(svg);
        visual.append(matrix("独立 FP32 1024 元素 add+ReLU：未融合 / 融合流量（B）",[[m.unfused,m.fused]]));
        const kind={bandwidth:"带宽受限",compute:"计算受限",ridge:"理论交点"}[m.limit];
        output.textContent="FLOPs "+m.flops+"；流量 "+m.traffic+" B；AI "+fmt(m.intensity)+" FLOPs/B；交点 "+fmt(m.ridge)+"；理论上界 "+fmt(m.boundTF)+" TFLOP/s；"+kind+"。";
      }else if(el.dataset.coreAi==="training-memory"){
        const m=memoryLab(vals[0],vals[1],check.checked,vals[2],vals[3],vals[4]),gib=2**30;
        const names={weights:"BF16 权重",gradients:"梯度",master:"FP32 master",adam_m:"Adam m",adam_v:"Adam v",activations:"激活",workspace:"workspace / 通信 / 余量"};
        const colors=["#176e69","#375b99","#a14b27","#8465a7","#c27b42","#557d8b","#849a97"];
        const track=document.createElement("div");track.className="memory-track";track.setAttribute("role","img");track.setAttribute("aria-label","分项理论显存与设备容量");
        const scale=Math.max(m.total,m.capacityBytes,1);
        Object.entries(m.parts).forEach(([key,value],i)=>{const bar=document.createElement("span");bar.style.width=(value/scale*100)+"%";bar.style.backgroundColor=colors[i];bar.title=names[key]+"："+(value/gib).toFixed(2)+" GiB";track.append(bar);});
        const marker=document.createElement("span");marker.className="memory-capacity";marker.style.left=(m.capacityBytes/scale*100)+"%";track.append(marker);visual.append(track);
        const list=document.createElement("dl");list.className="memory-parts";
        Object.entries(m.parts).forEach(([key,value],i)=>{const dt=document.createElement("dt"),dd=document.createElement("dd"),dot=document.createElement("span");dot.style.backgroundColor=colors[i];dt.append(dot,document.createTextNode(names[key]));dd.textContent=(value/gib).toFixed(2)+" GiB";list.append(dt,dd);});
        visual.append(list);
        const note=document.createElement("p");note.textContent="竖线表示设备容量；超出竖线的分项不是实际分配结果。";visual.append(note);
        output.textContent="持久账本 "+(m.persistent/gib).toFixed(2)+" GiB；总预算 "+(m.total/gib).toFixed(2)+" GiB；剩余 "+(m.headroom/gib).toFixed(2)+" GiB；"+(m.fits?"理论预算内":"理论预算不足")+"。";
      }else if(el.dataset.coreAi==="batching"){
        const m=batchingLab(...vals),horizon=Math.max(m.static.makespan,m.continuous.makespan);
        const stateNames={"not-arrived":"未到达",waiting:"排队",prefill:"Prefill",decode:"Decode",done:"完成"};
        const stateShort={"not-arrived":"·",waiting:"W",prefill:"P",decode:"D",done:"✓"};
        function timeline(policy,name){
          const fig=document.createElement("figure"),cap=document.createElement("figcaption"),scroll=document.createElement("div"),table=document.createElement("table");
          fig.className="batch-timeline";cap.textContent=name+" · "+policy.makespan+" ticks";fig.append(cap);scroll.className="batch-scroll";table.setAttribute("aria-label",name+"请求时间轴");
          const head=table.createTHead().insertRow();const corner=document.createElement("th");corner.textContent="请求";head.append(corner);
          for(let t=0;t<horizon;t++){const th=document.createElement("th");th.scope="col";th.textContent=String(t);head.append(th);}
          const body=table.createTBody();
          for(const [id] of m.trace){
            const row=body.insertRow(),th=document.createElement("th");th.scope="row";th.textContent=id;row.append(th);
            for(let t=0;t<horizon;t++){const state=policy.frames[t]?.[id]??"done",td=row.insertCell();td.dataset.state=state;td.textContent=stateShort[state];td.title="请求 "+id+"，tick "+t+"："+stateNames[state];td.setAttribute("aria-label",td.title);}
          }
          scroll.append(table);fig.append(scroll);
          const summary=document.createElement("p");summary.textContent="平均 TTFT "+fmt(policy.meanTTFT)+" ticks；槽位工作利用率 "+(policy.utilization*100).toFixed(1)+"%。";fig.append(summary);
          const metrics=document.createElement("table");metrics.className="batch-metrics";metrics.setAttribute("aria-label",name+"请求时延");
          const h=metrics.createTHead().insertRow();["请求","TTFT","E2E","TPOT"].forEach(v=>{const th=document.createElement("th");th.scope="col";th.textContent=v;h.append(th);});
          const mb=metrics.createTBody();m.trace.forEach(([id])=>{const row=mb.insertRow(),v=policy.metrics[id];[id,v.ttft,v.e2e,v.tpot===null?"未定义":fmt(v.tpot)].forEach(x=>{row.insertCell().textContent=String(x);});});
          fig.append(metrics);return fig;
        }
        const legend=document.createElement("p");legend.textContent="W 排队 · P Prefill · D Decode · ✓ 完成 · · 未到达。每格表示 [tick, tick+1)，首 token 在 Decode 格结束时产生。";
        visual.append(legend,timeline(m.static,"静态批处理"),timeline(m.continuous,"连续批处理"));
        output.textContent="静态 "+m.static.makespan+" ticks；连续 "+m.continuous.makespan+" ticks；C 请求 TTFT "+m.static.metrics.C.ttft+" → "+m.continuous.metrics.C.ttft+" ticks。";
      }else if(el.dataset.coreAi==="ddp"){
        const m=ddpLab(...vals);
        const rankNames=["rank 0","rank 1"];
        for(let i=0;i<2;i++){
          visual.append(matrix(rankNames[i]+" 的样本 (x,y)",m.ranks[i]),matrix(rankNames[i]+"：样本数 / 梯度和 / 局部均值 / 修正后的局部梯度",[[m.counts[i],m.sums[i],m.means[i],m.scaled[i]]]));
        }
        const label=document.createElement("p");label.textContent="AllReduce SUM 后除以 world size=2；局部 loss sum 乘以 2/全局样本数。";visual.append(label);
        visual.append(matrix("错误 rank 等权 / 单进程全局均值 / 修正 DDP",[[m.wrong,m.serial,m.correct]]),matrix("学习率 0.01：错误 / 正确更新后的 w",[[m.updatedWrong,m.updatedCorrect]]));
        output.textContent="错误梯度 "+fmt(m.wrong)+"；全局梯度 "+fmt(m.serial)+"；修正 DDP "+fmt(m.correct)+"；更新权重 "+fmt(m.updatedWrong)+" / "+fmt(m.updatedCorrect)+"。";
      }else if(el.dataset.coreAi==="tp"){
        const m=tpLab(vals[0],el.querySelector("[data-tp-mode]").value,check.checked);
        const dim=a=>a.length+"×"+a[0].length;
        visual.append(matrix("完整输入 X",m.x),matrix("完整权重 W",m.w));
        for(let i=0;i<2;i++){
          const heading=document.createElement("h4");heading.textContent="Rank "+i+"：("+dim(m.inputs[i])+") × ("+dim(m.weights[i])+") → "+dim(m.local[i]);visual.append(heading);
          visual.append(matrix("局部 X",m.inputs[i]),matrix("局部 W",m.weights[i]),matrix("局部计算结果",m.local[i]));
        }
        const note=document.createElement("p");note.textContent=m.mode==="column"?"输出维 concat：按原顺序拼接不同输出特征。若后续保持切分布局，不一定立即 all-gather。":"输入维 sum：相同输出位置的部分和相加。若需要完整复制结果，可用 all-reduce；其他布局可能采用 reduce-scatter。";visual.append(note);
        visual.append(matrix("归并结果（不含 bias）",m.combined),matrix("完整矩阵参考（不含 bias）",m.full),matrix("最终输出（bias 只加一次）",m.output));
        if(m.duplicatedBias)visual.append(matrix("反例：每个部分和都加入完整 bias",m.duplicatedBias));
        const err=Math.max(...m.combined.flatMap((r,i)=>r.map((v,j)=>Math.abs(v-m.full[i][j]))));
        output.textContent=(m.mode==="column"?"列切分 / concat":"行切分 / sum")+"；局部结果 "+dim(m.local[0])+" 和 "+dim(m.local[1])+"；归并 "+dim(m.combined)+"；与完整矩阵最大差 "+fmt(err)+"；"+(check.checked?"bias 已加一次":"未加 bias")+"。";
      }else if(el.dataset.coreAi==="pp"){
        const m=ppLab(...vals);
        const fig=document.createElement("figure"),cap=document.createElement("figcaption"),scroll=document.createElement("div"),table=document.createElement("table");
        fig.className="batch-timeline";cap.textContent="等时长前向流水线：P="+m.p+"，M="+m.m;fig.append(cap);scroll.className="batch-scroll";
        table.setAttribute("aria-label","前向流水线微批次时间轴");
        const head=table.createTHead().insertRow(),corner=document.createElement("th");corner.textContent="Stage";head.append(corner);
        for(let t=0;t<m.makespan;t++){const th=document.createElement("th");th.scope="col";th.textContent=String(t);head.append(th);}
        const body=table.createTBody(),colors=["#dce8f3","#b8ded3","#f5e5cc","#e5d9ed"];
        m.frames.forEach((frame,s)=>{
          const row=body.insertRow(),th=document.createElement("th");th.scope="row";th.textContent=String(s);row.append(th);
          frame.forEach((v,t)=>{const td=row.insertCell();td.dataset.state=v===null?"idle":"busy";td.textContent=v===null?"·":String(v+1);
            td.style.backgroundColor=v===null?"":colors[v%colors.length];td.style.color=v===null?"":"#24333b";
            td.title="Stage "+s+"，tick "+t+"："+(v===null?"空闲":"微批次 "+(v+1));td.setAttribute("aria-label",td.title);});
        });
        scroll.append(table);fig.append(scroll);visual.append(fig);
        const note=document.createElement("p");note.textContent="数字是微批次编号，空点是空闲时隙。每个微批次沿对角线逐 stage 前进；本图不含反向传播。";visual.append(note);
        const track=document.createElement("div");track.className="memory-track";track.setAttribute("role","img");track.setAttribute("aria-label","忙碌时隙与空闲气泡比例");
        const active=document.createElement("span");active.style.width=(m.utilization*100)+"%";active.style.backgroundColor="#176e69";track.append(active);visual.append(track);
        output.textContent="总时长 "+m.makespan+" ticks；忙碌 "+m.busy+" / "+m.slots+" 槽位时隙；空闲 "+m.idle+"；利用率 "+(m.utilization*100).toFixed(2)+"%；气泡率 "+(m.bubble*100).toFixed(2)+"%。";
      }else if(el.dataset.coreAi==="ring"){
        const m=ringLab(vals[0],vals[1]),step=Math.min(vals[2],m.frames.length-1),f=m.frames[step];
        params[2].value=String(step);params[2].max=String(m.frames.length-1);
        params[2].closest("label").querySelector("output").textContent=String(step);
        const phaseNames={initial:"初始", "reduce-scatter":"ReduceScatter", "all-gather":"AllGather"};
        const fig=document.createElement("figure"),cap=document.createElement("figcaption"),scroll=document.createElement("div"),table=document.createElement("table");
        fig.className="batch-timeline";cap.textContent=phaseNames[f.phase]+" · 第 "+step+" / "+(m.frames.length-1)+" 轮";fig.append(cap);scroll.className="batch-scroll";
        table.setAttribute("aria-label","Ring 各 rank 的分片状态");
        const head=table.createTHead().insertRow(),corner=document.createElement("th");corner.textContent="Rank";head.append(corner);
        for(let k=0;k<m.p;k++){const th=document.createElement("th");th.scope="col";th.textContent="C"+k;head.append(th);}
        const body=table.createTBody();
        f.cells.forEach((row,r)=>{const tr=body.insertRow(),th=document.createElement("th");th.scope="row";th.textContent=String(r);tr.append(th);
          row.forEach((c,k)=>{const td=tr.insertCell();td.dataset.complete=String(c.contributors.length===m.p);td.textContent=c.values.join(", ")+" ("+c.contributors.length+"/"+m.p+")";
            td.title="Rank "+r+" 分片 "+k+"；贡献 rank: "+c.contributors.join(", ");td.setAttribute("aria-label",td.title+"；数值 "+c.values.join(", "));});
        });
        scroll.append(table);fig.append(scroll);visual.append(fig);
        const note=document.createElement("p");note.textContent="每格显示两个教学数值及贡献 rank 数；绿色表示已完整归约。ReduceScatter 结束时只取 rank r 的 C_r，其他格为演示保留的旧中间值。";visual.append(note);
        if(f.moves.length){visual.append(matrix("本轮发送：源 rank / 目标 rank / 分片 ID",f.moves.map(v=>[v.from,v.to,v.chunk])));}
        const result=document.createElement("p");result.textContent="全局 SUM 参考："+m.reduced.join(", ")+"。";visual.append(result);
        output.textContent=phaseNames[f.phase]+"；轮次 "+step+" / "+(m.frames.length-1)+"；每 rank payload "+m.payload+" B；每 rank 总发送 "+m.sentBytes+" B，接收相同。已完成 "+f.cells.flat().filter(c=>c.contributors.length===m.p).length+" / "+(m.p*m.p)+" 分片副本。";
      }else if(el.dataset.coreAi==="zero"){
        const n=vals[0],layer=Math.min(n,vals[2]);params[2].max=String(n);params[2].value=String(layer);
        params[2].closest("label").querySelector("output").textContent=String(layer);
        const m=zeroLab(n,2**vals[1],layer,vals[3],vals[4],vals[5]),gb=1e9;
        params[1].closest("label").querySelector("output").textContent=String(m.world)+" ranks";
        const names=["DDP / ZeRO-0","ZeRO-1","ZeRO-2","ZeRO-3 / FULL_SHARD 概念"];
        const colors=["#176e69","#375b99","#a14b27","#8465a7","#557d8b","#849a97"];
        const scale=Math.max(m.capacity,...m.stages.map(s=>s.total/gb));
        for(const s of m.stages){
          const heading=document.createElement("h4");heading.textContent=names[s.stage]+" · "+fmt(s.total/gb)+" GB";visual.append(heading);
          const track=document.createElement("div");track.className="memory-track";track.setAttribute("role","img");track.setAttribute("aria-label",names[s.stage]+" 分项预算");
          const parts=[s.parts.weights/gb,s.parts.gradients/gb,s.parts.optimizer/gb,s.gather/gb,m.activation,m.workspace];
          const labels=["权重","梯度","master + Adam","额外完整层","激活","额外空间"];
          parts.forEach((v,i)=>{const bar=document.createElement("span");bar.style.width=(100*v/scale)+"%";bar.style.backgroundColor=colors[i];bar.title=labels[i]+" "+fmt(v)+" GB";track.append(bar);});
          const marker=document.createElement("span");marker.className="memory-capacity";marker.style.left=(100*m.capacity/scale)+"%";track.append(marker);visual.append(track);
          const list=document.createElement("dl");list.className="memory-parts";
          parts.forEach((v,i)=>{const dt=document.createElement("dt"),dd=document.createElement("dd"),dot=document.createElement("span");dot.style.backgroundColor=colors[i];dt.append(dot,document.createTextNode(labels[i]));dd.textContent=fmt(v)+" GB";list.append(dt,dd);});visual.append(list);
          const note=document.createElement("p");note.textContent="持久 "+fmt(s.persistent/gb)+" GB；剩余 "+fmt(s.headroom/gb)+" GB；"+(s.fits?"理论预算内":"理论预算不足");visual.append(note);
        }
        output.textContent="持久 GB ["+m.stages.map(s=>fmt(s.persistent/gb)).join(", ")+"]；ZeRO-3 保守总预算 "+fmt(m.stages[3].total/gb)+" GB；"+(m.stages[3].fits?"理论预算内":"理论预算不足")+"。";
      }else if(el.dataset.coreAi==="paged"){
        const m=pagedLab(vals[0],vals[1],vals[2],vals[3],vals[4],vals[5]),f=m.frames[vals[6]];
        const events=document.createElement("ol");events.className="paged-events";
        m.frames.forEach((event,i)=>{const li=document.createElement("li");li.textContent=event.message;if(i===vals[6])li.setAttribute("aria-current","step");events.append(li);});visual.append(events);
        const pool=document.createElement("div");pool.className="paged-blocks";pool.setAttribute("aria-label","物理 KV 块池");
        for(let i=0;i<m.n;i++){
          const item=document.createElement("div"),entry=Object.entries(f.held).find(([,r])=>r.blocks.includes(i));
          item.className="paged-block";item.dataset.owner=entry?entry[0]:"free";
          let slots=0;if(entry){const r=entry[1];slots=Math.min(m.block,r.tokens-r.blocks.indexOf(i)*m.block);}
          const label=document.createElement("strong");label.textContent="P"+i+" · "+(entry?entry[0].toUpperCase():"空闲");
          const detail=document.createElement("span");detail.textContent=slots+"/"+m.block+" 预算槽";
          const bar=document.createElement("div"),fill=document.createElement("span");bar.className="paged-fill";fill.style.width=100*slots/m.block+"%";bar.append(fill);
          item.append(label,detail,bar);pool.append(item);
        }
        visual.append(pool);
        const map=document.createElement("ul");Object.entries(f.held).forEach(([key,r])=>{const li=document.createElement("li");li.textContent=key.toUpperCase()+" 逻辑块 → "+r.blocks.map(id=>"P"+id).join(", ")+"；预算 "+r.tokens+" tokens";map.append(li);});visual.append(map);
        output.textContent="第 "+vals[6]+" 步："+f.message+"；已分配 "+(m.n-f.free)+" / "+m.n+" 块；空闲 "+f.free+"；尾部未用 "+f.unused+" token 槽；分配 "+fmt(f.allocatedBytes/2**20)+" MiB；每 token "+m.perToken/1024+" KiB。";
      }else if(el.dataset.coreAi==="prefix"){
        const m=prefixLab(vals[0],vals[1],vals[2],Number(stage.value),check.checked);
        const scope=document.createElement("p");scope.textContent="当前缓存命名空间："+m.scope.join(" / ");visual.append(scope);
        const query=document.createElement("div");query.className="prefix-query";query.setAttribute("aria-label","查询 token 与命中状态");
        m.query.forEach((token,i)=>{const item=document.createElement("span");item.dataset.hit=String(i<m.hit);item.textContent=token+" · "+(i<m.hit?"命中":"需计算");query.append(item);});visual.append(query);
        const tree=document.createElement("ul");tree.className="prefix-tree";tree.setAttribute("aria-label","当前命名空间的 token trie");
        const root=document.createElement("li");root.textContent="ROOT";tree.append(root);
        function children(parent,path){
          const rows=m.nodes.filter(n=>n.path.length===path.length+1&&path.every((v,i)=>n.path[i]===v));
          if(!rows.length)return;
          const list=document.createElement("ul");
          rows.forEach(n=>{const li=document.createElement("li"),label=document.createElement("span");label.dataset.prefixMatch=String(n.matched);label.textContent=String(n.token)+(n.matched?" · 命中":"");li.append(label);children(li,n.path);list.append(li);});parent.append(list);
        }
        children(root,[]);visual.append(tree);
        if(!m.nodes.length){const p=document.createElement("p");p.textContent="当前命名空间无缓存；不会显示其他命名空间的 token。";visual.append(p);}
        output.textContent="最长前缀命中 "+m.hit+" / "+m.query.length+" tokens；未命中 "+m.miss+"；本请求 token 命中率 "+(100*m.rate).toFixed(1)+"%；缓存 token 节点 "+m.nodes.length+"。";
      }else if(el.dataset.coreAi==="serving"){
        const m=servingLab(vals[0],vals[1],check.checked,Number(stage.value)===1),tick=Math.min(vals[2],m.makespan);
        params[2].max=String(m.makespan);params[2].value=String(tick);params[2].closest("label").querySelector("output").textContent=String(tick);
        const names={"not-arrived":"·",waiting:"W",prefill:"P",decode:"D",done:"✓",rejected:"×"};
        const figure=document.createElement("figure"),caption=document.createElement("figcaption"),scroll=document.createElement("div"),table=document.createElement("table");
        figure.className="batch-timeline";caption.textContent="请求调度时间轴（离散 tick；P=Prefill，D=Decode，W=排队，×=无法接纳）";figure.append(caption);scroll.className="batch-scroll";
        table.setAttribute("aria-label","综合推理调度时间轴");
        const head=table.createTHead().insertRow(),corner=document.createElement("th");corner.textContent="请求";head.append(corner);
        m.frames.forEach((f,i)=>{const th=document.createElement("th");th.textContent=String(i);th.scope="col";head.append(th);});
        const body=table.createTBody();
        m.requests.forEach(r=>{const row=body.insertRow(),th=document.createElement("th");th.scope="row";th.textContent=r.id;row.append(th);m.frames.forEach((f,i)=>{const td=row.insertCell(),state=f.states[r.id];td.dataset.state=state;td.textContent=i<tick?names[state]:"·";td.title=r.id+" tick "+i+" "+state;td.setAttribute("aria-label",i<tick?td.title:"尚未回放");if(i>=tick)td.style.opacity=".15";});});
        scroll.append(table);figure.append(scroll);visual.append(figure);
        const ledger=document.createElement("div");ledger.className="paged-blocks";ledger.setAttribute("aria-label","当前时隙 KV 容量");
        const f=tick?m.frames[tick-1]:{privateBlocks:0,used:m.pinned};
        for(let i=0;i<m.pool;i++){const box=document.createElement("div");box.className="paged-block";box.dataset.owner=i<m.pinned?"shared":i<f.used?"private":"free";box.textContent=i<m.pinned?"共享常驻":i<f.used?"私有预留":"空闲";ledger.append(box);}visual.append(ledger);
        const cap=document.createElement("p");cap.textContent="块池："+f.used+"/"+m.pool+"（共享常驻 "+m.pinned+"；私有预留 "+f.privateBlocks+"）；此图是容量账本，不是物理地址映射。";visual.append(cap);
        const results=document.createElement("table");results.className="batch-metrics";results.setAttribute("aria-label","各请求最终指标");const hr=results.createTHead().insertRow();
        ["请求","命中","私有块","接纳","TTFT","E2E"].forEach(v=>{const th=document.createElement("th");th.scope="col";th.textContent=v;hr.append(th);});
        const rb=results.createTBody();m.requests.forEach(r=>{const tr=rb.insertRow();[r.id,r.hit,r.blocks,r.rejected?"拒绝":r.admitted,r.ttft??"—",r.end===null?"—":r.end-r.arrival].forEach(v=>{tr.insertCell().textContent=String(v);});});visual.append(results);
        const hits=m.requests.filter(r=>!r.rejected).reduce((s,r)=>s+r.hit,0),prompt=m.requests.filter(r=>!r.rejected).reduce((s,r)=>s+r.prompt,0);
        output.textContent="总时长 "+m.makespan+" ticks；峰值 "+m.peakBlocks+"/"+m.pool+" 块；完成 "+m.requests.filter(r=>r.end!==null).length+" / "+m.requests.length+"；已接纳请求 prompt 命中 "+hits+" / "+prompt+" tokens。";
      }else if(el.dataset.coreAi==="sft"){
        const m=sftLab(vals[0],vals[1],vals[2],check.checked);
        if(m.rejected){
          output.textContent="拒绝截断：至少需要 "+m.required+" 个预测位置；有效标签 0；loss 未定义。";
        }else{
          const table=document.createElement("table");table.className="batch-metrics";table.setAttribute("aria-label","因果位移后的监督标签");
          const head=table.createTHead().insertRow();
          ["位置","输入","下一 token","目标角色","label","CE"].forEach(v=>{const th=document.createElement("th");th.textContent=v;th.scope="col";head.append(th);});
          const body=table.createTBody();
          m.rows.forEach((r,i)=>{const tr=body.insertRow();tr.dataset.supervised=String(r.label!==-100);
            [i,r.input,r.next,r.role,r.label,r.loss===null?"—":fmt(r.loss)].forEach(v=>{const td=tr.insertCell();td.textContent=String(v);});});
          const scroll=document.createElement("div");scroll.className="batch-scroll";scroll.append(table);visual.append(scroll);
          const note=document.createElement("p");note.textContent="90=USER、91=ASSISTANT、92=EOS、93=PAD。CE 使用独立四候选教学分布：目标 logit 为滑块值（仅助手目标），其余三个为0。此分布不是原 GRU 的输出。";visual.append(note);
          output.textContent="有效标签 "+m.valid+" / "+m.rows.length+"；平均 CE "+fmt(m.loss)+"；标签序列 ["+m.labels.filter(v=>v!==-100).join(", ")+"]。";
        }
      }else if(el.dataset.coreAi==="qlora"){
        const m=qloraLab(vals[0],vals[1],check.checked);
        const legend=document.createElement("p");legend.textContent="对称均匀 INT4：signed=-7..7，code=signed+7；每组独立 scale。两枚 nibble 拼为一个字节，奇数尾部低 nibble=7（零）。";visual.append(legend);
        m.groups.forEach((g,i)=>{
          const h=document.createElement("h4");h.textContent="分组 "+(i+1)+" · scale "+g.scale.toPrecision(6);visual.append(h);
          visual.append(matrix("原始权重 / 反量化权重 / 绝对误差",[g.values,g.restored,g.values.map((x,j)=>Math.abs(x-g.restored[j]))]));
          const p=document.createElement("p");p.textContent="codes: "+g.codes.join(", ")+"；packed hex: "+g.packed.map(v=>v.toString(16).padStart(2,"0")).join(" ")+"；组内最大误差 "+fmt(g.error);visual.append(p);
        });
        const scale=Math.max(m.rawBytes,m.totalBytes);
        for(const [label,parts] of [["FP32 原始存储",[m.rawBytes,0]],["INT4 packed + FP32 scales",[m.packedBytes,m.scaleBytes]]]){
          const h=document.createElement("h4");h.textContent=label+" · "+(parts[0]+parts[1])+" B";visual.append(h);
          const track=document.createElement("div");track.className="memory-track";
          parts.forEach((v,i)=>{const bar=document.createElement("span");bar.style.width=100*v/scale+"%";bar.style.backgroundColor=i?"#c99d52":"#176e69";track.append(bar);});visual.append(track);
        }
        output.textContent="原始 "+m.rawBytes+" B；packed "+m.packedBytes+" B；scale "+m.scaleBytes+" B；合计 "+m.totalBytes+" B（未计长度/布局等元数据）；最大误差 "+fmt(m.maxError)+"。";
      }else if(el.dataset.coreAi==="reward"){
        const m=rewardLab(...vals);
        const intro=document.createElement("p");intro.textContent="r(q,l)=w_quality×q+w_length×l+b。使用原 Notebook 的训练四对和留出两对，手动调权重，不执行训练。";visual.append(intro);
        for(const [name,set] of [["训练偏好对",m.train],["独立留出偏好对",m.held]]){
          const h=document.createElement("h4");h.textContent=name+" · 严格排序 "+set.correct+"/"+set.pairs.length+"；平局 "+set.ties+"；平均 loss "+fmt(set.loss);visual.append(h);
          const table=document.createElement("table");table.className="batch-metrics";table.setAttribute("aria-label",name);
          const head=table.createTHead().insertRow();["chosen(q,l)","rejected(q,l)","r+","r−","Δr","P(chosen)","NLL"].forEach(v=>{const th=document.createElement("th");th.scope="col";th.textContent=v;head.append(th);});
          const body=table.createTBody();
          set.pairs.forEach(p=>{const tr=body.insertRow();tr.dataset.order=p.delta>0?"correct":p.delta===0?"tie":"wrong";
            [p.a.join(","),p.b.join(","),p.plus,p.minus,p.delta,(100*p.prob).toFixed(2)+"%",fmt(p.loss)].forEach(v=>{tr.insertCell().textContent=String(v);});});
          const scroll=document.createElement("div");scroll.className="batch-scroll";scroll.append(table);visual.append(scroll);
        }
        const p=document.createElement("p");p.textContent="共同 bias 改变两侧绝对 reward，但不改变 Δr、偏好概率、NLL。严格排序要求 Δr>0；Δr=0 记录平局，不计正确。";visual.append(p);
        output.textContent="训练排序 "+m.train.correct+"/4；留出排序 "+m.held.correct+"/2；留出平局 "+m.held.ties+"；训练 NLL "+fmt(m.train.loss)+"；留出 NLL "+fmt(m.held.loss)+"。";
      }else if(el.dataset.coreAi==="reinforce"){
        const m=reinforceLab(...vals);
        const show=v=>v.toFixed(6);
        visual.append(matrix("动作 / 概率 / 奖励 / 梯度估计",[[0,1-m.p,0,m.estimates[0]],[1,m.p,1,m.estimates[1]]]));
        visual.append(matrix("解析梯度 / 估计期望 / 当前方差 / 无基线方差",[[m.exact,m.expected,m.variance,m.without]]));
        const note=document.createElement("p");note.textContent="最优动作无关基线 b*=1−p="+show(m.optimal)+"；仅在此两动作算例中可使两个动作的梯度估计相等。";visual.append(note);
        const compare=document.createElement("p");compare.textContent=m.variance>m.without+1e-12?"当前基线使方差增大":m.variance<m.without-1e-12?"当前基线使方差减小":"当前方差与无基线相同";visual.append(compare);
        output.textContent="p="+show(m.p)+"；解析梯度 "+show(m.exact)+"；估计期望 "+show(m.expected)+"；方差 "+show(m.variance)+"；无基线方差 "+show(m.without)+"。";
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
    el.querySelector("[data-ai-reset]").addEventListener("click",()=>{params.forEach(p=>{if(el.dataset.coreAi==="kv-cache"&&p===params[1])p.max="32";if(el.dataset.coreAi==="ring"&&p===params[2])p.max="14";if(el.dataset.coreAi==="zero"&&p===params[2])p.max="16";if(el.dataset.coreAi==="serving"&&p===params[2])p.max="40";p.value=p.defaultValue;});el.querySelectorAll("[data-kv-heads],[data-kv-bytes],[data-tp-mode]").forEach(s=>s.selectedIndex=0);if(check)check.checked=check.defaultChecked;if(stage)stage.selectedIndex=0;const sample=el.querySelector("[data-bpe-sample]");if(sample)sample.selectedIndex=0;render();});
    el.querySelector("[data-ai-controls]").hidden=false;render();
  });
})();
