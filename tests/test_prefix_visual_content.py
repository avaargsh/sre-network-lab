"""Compare the prefix widget to the canonical Notebook Prefix class."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
ROOT=Path(__file__).resolve().parents[1]
COURSE=ROOT/"courses/math-for-programmers"
NB=ROOT/"courses/ai-infra/notebooks/14-sglang-engine.ipynb"

class PrefixTests(unittest.TestCase):
    def test_prefix_parity(self):
        js="const m=require(process.argv[1]);const out=[];for(let t=0;t<2;t++)for(let v=0;v<2;v++)for(let a=0;a<2;a++)for(let q=0;q<6;q++)for(const b of [false,true]){const x=m.prefixLab(t,v,a,q,b);out.push([x.hit,x.miss,x.rate,x.path]);}console.log(JSON.stringify(out))"
        actual=json.loads(subprocess.check_output(["node","-e",js,str(COURSE/"courseware/core-ai.js")],text=True))
        nb=json.loads(NB.read_text())
        src="\n".join("".join(c["source"]) for c in nb["cells"] if c["cell_type"]=="code")
        extra="""
import json
out=[]
queries=[[1,2,3,9],[1,2,8,9],[1,2,3,4],[9,2,3,4],[1,2],[1,9,3,4]]
for tenant in ("tenant-a","tenant-b"):
    for model in ("model-v1","model-v2"):
        for adapter in ("adapter-a","adapter-b"):
            for query in queries:
                for branch in (False,True):
                    p=Prefix()
                    scope=("tenant-a","model-v1","adapter-a")
                    p.add(scope,[1,2,3,4])
                    if branch:
                        p.add(scope,[1,2,8])
                    hit=p.hit((tenant,model,adapter),query)
                    out.append([hit,len(query)-hit,hit/len(query),query[:hit]])
print(json.dumps(out))
"""
        expected=json.loads(subprocess.check_output([sys.executable,"-S","-c",src+"\n"+extra],text=True).splitlines()[-1])
        self.assertEqual(len(actual),96)
        self.assertEqual(actual,expected)
    def test_page(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/"dist"
            subprocess.run([sys.executable,str(COURSE/"courseware/build.py"),"--output",str(out)],check=True,timeout=60)
            page=(out/"ai-infra-lesson-14.html").read_text()
            self.assertIn('data-core-ai="prefix"',page)
            self.assertEqual(page.count("data-derivation"),1)
            self.assertEqual(page.count("data-quiz "),2)
            self.assertIn("data-python-run",page)
            self.assertEqual((out/"course-notebooks/ai-infra"/NB.name).read_bytes(),NB.read_bytes())
if __name__=="__main__":unittest.main()
