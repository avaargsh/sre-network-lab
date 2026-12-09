"""Cross-language parity with canonical BPE and RoPE notebooks."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
ROOT=Path(__file__).resolve().parents[1]
COURSE=ROOT/"courses/math-for-programmers"
LLM=ROOT/"courses/llm-studio/notebooks"
def run_nb(name,extra):
    nb=json.loads((LLM/name).read_text())
    src="\n".join("".join(c["source"]) for c in nb["cells"] if c["cell_type"]=="code")
    return json.loads(subprocess.check_output([sys.executable,"-S","-c",src+"\nimport json\n"+extra],text=True).splitlines()[-1])
class LLMVisualTests(unittest.TestCase):
    def test_parity(self):
        js=COURSE/"courseware/core-ai.js"
        code="const m=require(process.argv[1]);console.log(JSON.stringify([m.bpe(8),m.bpe(8,'低🧠'),m.rope(0,5),m.rope(100,105)]))"
        a,b,c,d=json.loads(subprocess.check_output(["node","-e",code,str(js)],text=True))
        want=run_nb("02-byte-pair-encoding.ipynb",'print(json.dumps([merges,encode("low lower"),encode("低🧠")]))')
        self.assertEqual(a["merges"],want[0]);self.assertEqual(a["ids"],want[1]);self.assertEqual(b["ids"],want[2])
        scores=run_nb("05-rotary-position.ipynb","print(json.dumps([dot(rotate(q,m),rotate(k,n)) for m,n in [(0,5),(100,105)]]))")
        self.assertAlmostEqual(c["score"],scores[0],places=10)
        self.assertAlmostEqual(d["score"],scores[1],places=10)
    def test_generated_pages(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/"dist"
            subprocess.run([sys.executable,str(COURSE/"courseware/build.py"),"--output",str(out)],check=True,timeout=60)
            for n,kind in [(2,"bpe"),(5,"rope")]:
                html=(out/f"llm-studio-lesson-{n:02d}.html").read_text()
                self.assertIn(f'data-core-ai="{kind}"',html)
                self.assertEqual(html.count("data-derivation"),1)
                self.assertEqual(html.count("data-quiz "),2)
                self.assertIn("手算",html)
if __name__=="__main__": unittest.main()
