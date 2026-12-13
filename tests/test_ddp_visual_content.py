"""Compare all DDP widget configurations with canonical Python math."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
COURSE=ROOT/"courses/math-for-programmers"
NB=ROOT/"courses/ai-infra/notebooks/07-data-parallel.ipynb"

class DDPVisualTests(unittest.TestCase):
    def test_parity(self):
        script="const m=require(process.argv[1]);const out=[];for(let s=1;s<=3;s++)for(let i=0;i<=8;i++)out.push(m.ddpLab(s,i/4));console.log(JSON.stringify(out))"
        actual=json.loads(subprocess.check_output(["node","-e",script,str(COURSE/"courseware/core-ai.js")],text=True))
        nb=json.loads(NB.read_text())
        src="\n".join("".join(c["source"]) for c in nb["cells"] if c["cell_type"]=="code")
        extra="""
import json
out=[]
rows=[row for rank in ranks for row in rank]
for split in range(1,4):
    for i in range(9):
        weight=i/4
        groups=[rows[:split],rows[split:]]
        ns=list(map(len,groups))
        ss=[grad_sum(weight,r) for r in groups]
        serial=grad_sum(weight,rows)/sum(ns)
        wrong=sum(s/n for s,n in zip(ss,ns))/len(ns)
        correct=sum(s*len(ns)/sum(ns) for s in ss)/len(ns)
        out.append([ns,ss,serial,wrong,correct,weight-.01*wrong,weight-.01*correct])
print(json.dumps(out))
"""
        expected=json.loads(subprocess.check_output([sys.executable,"-S","-c",src+"\n"+extra],text=True).splitlines()[-1])
        self.assertEqual(len(actual),27)
        for m,(ns,ss,serial,wrong,correct,uw,uc) in zip(actual,expected):
            self.assertEqual(m["counts"],ns)
            self.assertEqual(m["sums"],ss)
            for k,v in [("serial",serial),("wrong",wrong),("correct",correct),("updatedWrong",uw),("updatedCorrect",uc)]:
                self.assertAlmostEqual(m[k],v,places=12)
    def test_page(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/"dist"
            subprocess.run([sys.executable,str(COURSE/"courseware/build.py"),"--output",str(out)],check=True,timeout=60)
            page=(out/"ai-infra-lesson-07.html").read_text()
            self.assertIn('data-core-ai="ddp"',page)
            self.assertEqual(page.count("data-derivation"),1)
            self.assertEqual(page.count("data-quiz "),2)
            self.assertIn("data-python-run",page)
            self.assertEqual((out/"course-notebooks/ai-infra"/NB.name).read_bytes(),NB.read_bytes())
if __name__=="__main__":unittest.main()
