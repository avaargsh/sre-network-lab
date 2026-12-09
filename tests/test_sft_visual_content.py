"""Compare SFT assistant labels with the original format_chat, and independent CE."""
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
COURSE=ROOT/"courses/math-for-programmers"
NB=ROOT/"courses/post-training/notebooks/01-instruction-data.ipynb"
class SFTTests(unittest.TestCase):
    def test_parity(self):
        script="const m=require(process.argv[1]);const out=[];for(const multi of [0,1])for(let l=4;l<=20;l++)for(let s=0;s<=3;s++)for(const mask of [true,false])out.push(m.sftLab(multi,l,s,mask));console.log(JSON.stringify(out))"
        actual=json.loads(subprocess.check_output(["node","-e",script,str(COURSE/"courseware/core-ai.js")],text=True))
        nb=json.loads(NB.read_text())
        src="\n".join("".join(c["source"]) for c in nb["cells"] if c["cell_type"]=="code")
        extra="""
import json
out=[]
for multi in (0,1):
    messages=[("user",[1,2]),("assistant",[3,4])]
    if multi: messages += [("user",[7]),("assistant",[8])]
    raw=[token for role,body in messages for token in [USER if role=="user" else ASSISTANT,*body,END]]
    for limit in range(4,21):
        try:
            x,y=format_chat(messages,limit)
        except ValueError:
            out.extend([None]*8)
            continue
        targets=(raw+[PAD]*(limit+1-len(raw)))[1:]
        for score in range(4):
            for mask in (True,False):
                labels=y if mask else [t if t!=PAD else IGNORE for t in targets]
                # Four hypothetical logits, independent direct softmax calculation.
                losses=[]
                for original,label in zip(y,labels):
                    if label==IGNORE: losses.append(None)
                    else:
                        z=score if original!=IGNORE else 0
                        losses.append(-math.log(math.exp(z)/(math.exp(z)+3)))
                out.append([x,targets,labels,losses])
print(json.dumps(out))
"""
        expected=json.loads(subprocess.check_output([sys.executable,"-S","-c",src+"\nimport math\n"+extra],text=True).splitlines()[-1])
        self.assertEqual(len(actual),272)
        self.assertEqual(len(expected),len(actual))
        for m,ref in zip(actual,expected):
            if ref is None:
                self.assertTrue(m["rejected"])
                self.assertIsNone(m["loss"])
                continue
            x,targets,labels,losses=ref
            self.assertFalse(m["rejected"])
            self.assertEqual([r["input"] for r in m["rows"]],x)
            self.assertEqual([r["next"] for r in m["rows"]],targets)
            self.assertEqual(m["labels"],labels)
            valid=[l for l in losses if l is not None]
            self.assertEqual(m["valid"],len(valid))
            self.assertAlmostEqual(m["loss"],sum(valid)/len(valid),places=12)
            for row,want in zip(m["rows"],losses):
                if want is None: self.assertIsNone(row["loss"])
                else: self.assertAlmostEqual(row["loss"],want,places=12)
    def test_page(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/"dist"
            subprocess.run([sys.executable,str(COURSE/"courseware/build.py"),"--output",str(out)],check=True,timeout=60)
            page=(out/"post-training-lesson-01.html").read_text()
            self.assertIn('data-core-ai="sft"',page)
            self.assertEqual(page.count("data-derivation"),1)
            self.assertEqual(page.count("data-quiz "),2)
            self.assertIn("data-python-run",page)
            self.assertEqual((out/"course-notebooks/post-training"/NB.name).read_bytes(),NB.read_bytes())
            train=NB.with_name("02-supervised-finetuning.ipynb")
            self.assertEqual((out/"course-notebooks/post-training"/train.name).read_bytes(),train.read_bytes())
            self.assertNotIn("data-python-run",(out/"post-training-lesson-02.html").read_text())
if __name__=="__main__":unittest.main()
