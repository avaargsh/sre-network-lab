"""Stage a version-pinned Pyodide npm core into the Cloudflare static output."""
import argparse
import json
from pathlib import Path
import subprocess
import tarfile
import tempfile

VERSION="0.29.3"
FILES=("pyodide.js","pyodide.asm.js","pyodide.asm.wasm","python_stdlib.zip","pyodide-lock.json","package.json","README.md")
MAX_ASSET=25*1024*1024

def stage(destination):
    out=destination/"python-runtime"
    out.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        command=["npm","pack","--ignore-scripts","--json","--pack-destination",tmp,f"pyodide@{VERSION}"]
        result=json.loads(subprocess.check_output(command,text=True,timeout=180))
        meta=result[0]
        if meta["version"]!=VERSION or meta["name"]!="pyodide":
            raise ValueError("Unexpected package")
        with tarfile.open(Path(tmp)/meta["filename"],"r:gz") as archive:
            for name in FILES:
                member=archive.getmember("package/"+name)
                if not member.isfile() or not 0<member.size<=MAX_ASSET:
                    raise ValueError(f"Invalid asset: {name}")
                (out/name).write_bytes(archive.extractfile(member).read())
        (out/"build-manifest.json").write_text(json.dumps({"version":VERSION,"npm_integrity":meta.get("integrity"),"files":list(FILES)},indent=2)+"\n")
    print(f"Staged Pyodide {VERSION}, {sum(p.stat().st_size for p in out.iterdir())} bytes")

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--output",type=Path,required=True)
    stage(parser.parse_args().output)
