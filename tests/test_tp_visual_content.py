"""All TP widget settings compared with canonical Notebook mm()."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
COURSE=ROOT/"courses/math-for-programmers"
NB=ROOT/"courses/ai-infra/notebooks/08-tensor-parallel.ipynb"

class TPVisualTests(unittest.TestCase):
    def test_parity(self):
        script="const m=require(process.argv[1]);const out=[];for(let s=1;s<=3;s++)for(const mode of ['column','row'])for(const b of [false,true])out.push(m.tpLab(s,mode,b));console.log(JSON.stringify(out))"
        actual=json.loads(subprocess.check_output(["node","-e",script,str(COURSE/"courseware/core-ai.js")],text=True))
        nb=json.loads(NB.read_text())
        src="\n".join("".join(c["source"]) for c in nb["cells"] if c["cell_type"]=="code")
        extra="""
import json
out=[]
for s in range(1,4):
    for mode in ("column","row"):
        for include_bias in (False,True):
            if mode=="column":
                inputs=[x,x]
                weights=[[r[:s] for r in w],[r[s:] for r in w]]
            else:
                inputs=[[r[:s] for r in x],[r[s:] for r in x]]
                weights=[w[:s],w[s:]]
            local=[mm(a,b) for a,b in zip(inputs,weights)]
            combined=[a+b for a,b in zip(*local)] if mode=="column" else [[a+b for a,b in zip(u,v)] for u,v in zip(*local)]
            output=[[a+(b if include_bias else 0) for a,b in zip(row,bias)] for row in combined]
            duplicate=[[a+(2*b if include_bias else 0) for a,b in zip(row,bias)] for row in combined] if mode=="row" else None
            out.append([inputs,weights,local,combined,full,output,duplicate])
print(json.dumps(out))
"""
        expected=json.loads(subprocess.check_output([sys.executable,"-S","-c",src+"\n"+extra],text=True).splitlines()[-1])
        self.assertEqual(len(actual),12)
        for m,reference in zip(actual,expected):
            self.assertEqual([m[k] for k in ("inputs","weights","local","combined","full","output","duplicatedBias")],reference)
    def test_page(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/"dist"
            subprocess.run([sys.executable,str(COURSE/"courseware/build.py"),"--output",str(out)],check=True,timeout=60)
            page=(out/"ai-infra-lesson-08.html").read_text()
            self.assertIn('data-core-ai="tp"',page)
            self.assertEqual(page.count("data-derivation"),1)
            self.assertEqual(page.count("data-quiz "),2)
            self.assertIn("data-python-run",page)
            self.assertEqual((out/"course-notebooks/ai-infra"/NB.name).read_bytes(),NB.read_bytes())
if __name__=="__main__":unittest.main()
