"use strict";
// RUNTIME is supplied by the opaque frame. One run per disposable worker.
let output=0;
const limit=32000;
function emit(type,text){
  text=String(text);
  if(output>=limit)return;
  const chunk=text.slice(0,limit-output);
  output+=chunk.length;
  postMessage({type,text:chunk});
  if(output>=limit)postMessage({type:"stderr",text:"\n[输出达到上限，已截断]"});
}
self.onmessage=async event=>{
  try{
    importScripts(RUNTIME+"pyodide.js");
    const py=await loadPyodide({indexURL:RUNTIME,stdout:s=>emit("stdout",s+"\n"),stderr:s=>emit("stderr",s+"\n")});
    postMessage({type:"ready"});
    // Only finite numeric arrays cross into the presentation layer.
    py.registerJsModule("_mathstudio_plot",{
      show:(payload)=>{if(typeof payload==="string"&&payload.length<64000)postMessage({type:"plot",text:payload});}
    });
    py.runPython(`import json as _plot_json
import math as _plot_math
from _mathstudio_plot import show as _emit_plot
def show_plot(xs, ys, title="Python plot"):
    xs, ys = list(xs), list(ys)
    if not 2 <= len(xs) <= 1000 or len(xs) != len(ys):
        raise ValueError("plot requires 2–1000 paired points")
    values = [[float(x), float(y)] for x, y in zip(xs, ys)]
    if not all(_plot_math.isfinite(v) for pair in values for v in pair):
        raise ValueError("plot values must be finite")
    _emit_plot(_plot_json.dumps({"title": str(title)[:120], "points": values}))
`);
    // Do not auto-install user imports or download arbitrary packages.
    const result=await py.runPythonAsync(event.data.code);
    if(result!==undefined&&result!==null){emit("stdout",String(result)+"\n");result.destroy?.();}
    postMessage({type:"done"});
  }catch(error){postMessage({type:"error",text:String(error).slice(0,4000)});}
};
