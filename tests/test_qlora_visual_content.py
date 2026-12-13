"""Canonical Notebook INT4 quantization and grouped reconstruction parity."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
COURSE=ROOT/"courses/math-for-programmers"
NB=ROOT/"courses/post-training/notebooks/04-qlora-concepts.ipynb"

class QLoRATests(unittest.TestCase):
    def test_parity(self):
        script="const m=require(process.argv[1]);const out=[];for(let g=1;g<=7;g++)for(let f=0;f<=5;f++)for(const z of [false,true])out.push(m.qloraLab(g,f,z));console.log(JSON.stringify(out))"
        actual=json.loads(subprocess.check_output(["node","-e",script,str(COURSE/"courseware/core-ai.js")],text=True))
        nb=json.loads(NB.read_text())
        src="\n".join("".join(c["source"]) for c in nb["cells"] if c["cell_type"]=="code")
        extra="""
import json
out=[]
for g in range(1,8):
    for f in range(6):
        for z in (False,True):
            vector=[0.]*7 if z else [-1.2,-.3,0.,.26,1.,1.4*f,-.9]
            groups=[]
            for start in range(0,len(vector),g):
                v=vector[start:start+g]
                packed,scale,n=quantize(v)
                restored=dequantize(packed,scale,n)
                codes=[c for byte in packed for c in (byte>>4,byte&15)][:n]
                groups.append(dict(values=v,scale=scale,codes=codes,packed=list(packed),restored=restored,error=max(abs(a-b) for a,b in zip(v,restored))))
            out.append(groups)
print(json.dumps(out))
"""
        expected=json.loads(subprocess.check_output([sys.executable,"-S","-c",src+"\n"+extra],text=True).splitlines()[-1])
        self.assertEqual(len(actual),84)
        self.assertEqual(len(actual),len(expected))
        for m,groups in zip(actual,expected):
            self.assertEqual(m["groups"],groups)
            self.assertEqual(m["restored"],[v for g in groups for v in g["restored"]])
            self.assertEqual(m["packedBytes"],sum(len(g["packed"]) for g in groups))
            self.assertEqual(m["scaleBytes"],4*len(groups))
            self.assertEqual(m["totalBytes"],m["packedBytes"]+m["scaleBytes"])
            self.assertEqual(m["rawBytes"],28)
            self.assertEqual(m["maxError"],max(g["error"] for g in groups))
    def test_page(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/"dist"
            subprocess.run([sys.executable,str(COURSE/"courseware/build.py"),"--output",str(out)],check=True,timeout=60)
            page=(out/"post-training-lesson-04.html").read_text()
            self.assertIn('data-core-ai="qlora"',page)
            self.assertEqual(page.count("data-derivation"),1)
            self.assertEqual(page.count("data-quiz "),2)
            self.assertIn("data-python-run",page)
            self.assertEqual((out/"course-notebooks/post-training"/NB.name).read_bytes(),NB.read_bytes())
if __name__=="__main__":unittest.main()
