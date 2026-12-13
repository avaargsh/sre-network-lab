"use strict";
(function () {
  // Pure model functions are shared with offline Node regression tests.
  const series = (n, fn) => Array.from({length:n}, (_,i) => fn(i));
  const model = (kind, v) => {
    if (!Number.isFinite(v)) throw new TypeError("finite parameter required");
    switch (kind) {
      case "fare": {
        const f = x => 10+2*Math.max(0,x-3);
        return {curves:[series(41,i=>[i/4,f(i/4)])],points:[[v,f(v)]],domain:[0,10,0,26],labels:["km","元"],result:"费用 "+f(v).toFixed(2)+" 元",value:f(v)};
      }
      case "derivative": {
        const slope=((3+v)**2-9)/v;
        return {curves:[series(41,i=>[i/10,(i/10)**2]),[[2,9-slope],[4,9+slope]],[[2,3],[4,15]]],points:[[3,9],[3+v,(3+v)**2]],domain:[2,4,0,17],labels:["x","f(x)"],result:"割线斜率 "+slope.toFixed(4)+"；解析切线 6；误差 "+Math.abs(slope-6).toFixed(4),value:slope};
      }
      case "euler": {
        const y=n=>1-(1-v)**n, values=series(21,n=>[n,y(n)]);
        const bound=Math.max(1, ...values.map(p=>Math.abs(p[1]-1)));
        return {curves:[values,[[0,1],[20,1]]],points:[values[20]],domain:[0,20,1-bound*1.1,1+bound*1.1],labels:["迭代步","y"],result:"第 20 步 y="+y(20).toFixed(4)+"；"+(v<2?"收敛":v===2?"等幅振荡":"发散"),value:y(20)};
      }
      case "bayes": {
        const p=x=>.95*(x/100)/(.95*(x/100)+.05*(1-x/100));
        return {curves:[series(51,i=>[i,100*p(i)])],points:[[v,100*p(v)]],domain:[0,50,0,100],labels:["先验 %","后验 %"],result:"收到告警后故障概率 "+(100*p(v)).toFixed(2)+"%",value:p(v)};
      }
      case "descent": {
        const x=n=>3-3*(1-2*v)**n, values=series(11,n=>[n,x(n)]);
        const bound=Math.max(3,...values.map(p=>Math.abs(p[1]-3)));
        return {curves:[values,[[0,3],[10,3]]],points:[values[10]],domain:[0,10,3-bound*1.1,3+bound*1.1],labels:["迭代步","x"],result:"x₁₀="+x(10).toFixed(4)+"；损失 "+((x(10)-3)**2).toFixed(4)+"；"+(v===.5?"一步到最优":v<.5?"单调收敛":v<1?"振荡收敛":v===1?"等幅振荡":"发散"),value:x(10)};
      }
      case "poles": {
        const a=Math.cbrt(v), real=-1+a/2, imag=a*Math.sqrt(3)/2;
        return {curves:[[[0,-3],[0,3]],[[-4,0],[2,0]]],points:[[-1-a,0],[real,imag],[real,-imag]],domain:[-4,2,-3,3],labels:["Re","Im"],result:"共轭极点实部 "+real.toFixed(4)+"；"+(v<8?"渐近稳定":v===8?"临界":"不稳定"),value:real};
      }
      default: throw new RangeError("unknown math lab");
    }
  };
  if (typeof module !== "undefined" && module.exports) module.exports={model};
  if (typeof document === "undefined") return;
  document.querySelectorAll("[data-derivation]").forEach(el=>{
    const steps=[...el.querySelectorAll("[data-derive-step]")], controls=el.querySelector(".derive-controls");
    const prev=el.querySelector("[data-prev-step]"), next=el.querySelector("[data-next-step]"), count=el.querySelector("[data-step-count]");
    let index=0;
    function show(){
      steps.forEach((s,i)=>{s.hidden=i>index;s.classList.toggle("revealed",i===index);});
      prev.disabled=index===0;next.disabled=index===steps.length-1;
      count.textContent=(index+1)+" / "+steps.length;
    }
    prev.addEventListener("click",()=>{index=Math.max(0,index-1);show();});
    next.addEventListener("click",()=>{index=Math.min(steps.length-1,index+1);show();});
    el.querySelector("[data-reset-step]").addEventListener("click",()=>{index=0;show();});
    controls.hidden=false;show();
  });
  document.querySelectorAll("[data-quiz]").forEach(el=>{
    const button=el.querySelector("[data-check-quiz]"), feedback=el.querySelector("[data-quiz-feedback]");
    button.hidden=false;
    el.addEventListener("change",()=>{feedback.textContent="";});
    button.addEventListener("click",()=>{
      const input=el.querySelector("input:checked");
      feedback.textContent=!input?"请先选择一个答案。":Number(input.value)===Number(el.dataset.correct)?"回答正确，试着解释原因。":"再想一想，或查看参考答案。";
    });
  });
  const NS="http://www.w3.org/2000/svg";
  const append=(g,tag,attrs,label)=>{
    const e=document.createElementNS(NS,tag);
    Object.entries(attrs).forEach(([key,value])=>e.setAttribute(key,String(value)));
    if(label!==undefined)e.textContent=label;
    g.appendChild(e);return e;
  };
  document.querySelectorAll("[data-math-lab]").forEach(el=>{
    const input=el.querySelector("[data-lab-input]"),g=el.querySelector("[data-lab-drawing]");
    const label=el.querySelector("[data-lab-value]"),result=el.querySelector("[data-lab-result]");
    const colors=["#176e69","#a14b27","#375b99"];
    function show(){
      const v=Number(input.value),m=model(el.dataset.mathLab,v),[xmin,xmax,ymin,ymax]=m.domain;
      label.textContent=String(v);result.textContent=m.result;g.replaceChildren();
      const X=x=>58+(x-xmin)/(xmax-xmin)*402, Y=y=>216-(y-ymin)/(ymax-ymin)*186;
      for(let i=0;i<=4;i++){
        const x=xmin+i*(xmax-xmin)/4,y=ymin+i*(ymax-ymin)/4;
        append(g,"line",{x1:X(x),x2:X(x),y1:30,y2:216,stroke:"#dce3df"});
        append(g,"line",{x1:58,x2:460,y1:Y(y),y2:Y(y),stroke:"#dce3df"});
        append(g,"text",{x:X(x),y:234,"text-anchor":"middle"},Number(x.toFixed(2)).toString());
        append(g,"text",{x:50,y:Y(y)+4,"text-anchor":"end"},Number(y.toFixed(2)).toString());
      }
      append(g,"text",{x:260,y:254,"text-anchor":"middle"},m.labels[0]);
      append(g,"text",{x:8,y:16},m.labels[1]);
      const id="math-lab-clip-"+el.dataset.mathLab;
      const defs=append(g,"defs",{}),clip=append(defs,"clipPath",{id});
      append(clip,"rect",{x:58,y:30,width:402,height:186});
      const plots=append(g,"g",{"clip-path":"url(#"+id+")"});
      m.curves.forEach((curve,i)=>append(plots,"polyline",{points:curve.map(([x,y])=>X(x)+","+Y(y)).join(" "),fill:"none",stroke:colors[i%colors.length],"stroke-width":2.7}));
      m.points.forEach(([x,y])=>append(plots,"circle",{cx:X(x),cy:Y(y),r:5,fill:"#a14b27",stroke:"white","stroke-width":1}));
    }
    input.addEventListener("input",show);
    el.querySelector("[data-reset-lab]").addEventListener("click",()=>{input.value=input.defaultValue;show();});
    el.querySelector("[data-lab-controls]").hidden=false;show();
  });
})();
