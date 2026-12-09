"""Canonical Notebook parity for Roofline and training memory; exact downloadable sources."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
COURSE=ROOT/"courses/math-for-programmers"
INFRA=ROOT/"courses/ai-infra/notebooks"

def notebook(name,extra):
    nb=json.loads((INFRA/name).read_text())
    src="\n".join("".join(c["source"]) for c in nb["cells"] if c["cell_type"]=="code")
    return json.loads(subprocess.check_output([sys.executable,"-S","-c",src+"\nimport json\n"+extra],text=True).splitlines()[-1])

class InfraVisualTests(unittest.TestCase):
    def test_notebook_parity(self):
        script="const m=require(process.argv[1]);console.log(JSON.stringify([[1024,1024,1024,2,100,1000],[1,1024,1024,2,100,1000],[512,256,1024,4,80,800]].map(v=>m.rooflineLab(...v)).concat([[7,2,true,0,0,64],[1,2,true,2,1,24]].map(v=>m.memoryLab(...v)))))"
        actual=json.loads(subprocess.check_output(["node","-e",script,str(COURSE/"courseware/core-ai.js")],text=True))
        expected=notebook("04-gemm-roofline.ipynb","print(json.dumps([[gemm_budget(m,n,k,b),roofline(gemm_budget(m,n,k,b)[2],p*1e12,w*1e9)/1e12] for m,n,k,b,p,w in [(1024,1024,1024,2,100,1000),(1,1024,1024,2,100,1000),(512,256,1024,4,80,800)]]))")
        for m,((f,q,i),bound) in zip(actual[:3],expected):
            self.assertEqual(m["flops"],f)
            self.assertEqual(m["traffic"],q)
            self.assertAlmostEqual(m["intensity"],i,places=10)
            self.assertAlmostEqual(m["boundTF"],bound,places=10)
        expected=notebook("06-training-memory.ipynb","print(json.dumps([ledger(7_000_000_000,0,0,64*GIB),ledger(1_000_000_000,2*GIB,GIB,24*GIB)]))")
        for m,(parts,total,headroom) in zip(actual[3:],expected):
            self.assertEqual(m["parts"],parts)
            self.assertEqual(m["total"],total)
            self.assertEqual(m["headroom"],headroom)
    def test_generated_pages(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/"dist"
            subprocess.run([sys.executable,str(COURSE/"courseware/build.py"),"--output",str(out)],check=True,timeout=60)
            for n,kind,name in [(4,"roofline","04-gemm-roofline.ipynb"),(6,"training-memory","06-training-memory.ipynb")]:
                page=(out/f"ai-infra-lesson-{n:02d}.html").read_text()
                self.assertIn(f'data-core-ai="{kind}"',page)
                self.assertEqual(page.count("data-derivation"),1)
                self.assertEqual(page.count("data-quiz "),2)
                self.assertIn("data-python-run",page)
                self.assertEqual((out/"course-notebooks/ai-infra"/name).read_bytes(),(INFRA/name).read_bytes())
if __name__=="__main__":unittest.main()
