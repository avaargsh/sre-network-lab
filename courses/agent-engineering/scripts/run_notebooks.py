"""Validate and execute every committed notebook without saving cell outputs."""
import argparse
import subprocess
import sys
from pathlib import Path
import nbformat

ROOT=Path(__file__).resolve().parents[1]

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--python-cells",action="store_true",
        help="Execute plain Python cells in one fresh process per notebook; not a Jupyter kernel test")
    args=parser.parse_args()
    paths=sorted((ROOT/"notebooks").glob("*.ipynb"))
    if [p.stem for p in paths]!=[p.stem for p in sorted((ROOT/"lessons").glob("*.md"))]:
        raise SystemExit("Notebook coverage does not match lessons")
    for path in paths:
        notebook=nbformat.read(path,as_version=4)
        nbformat.validate(notebook)
        code=[c for c in notebook.cells if c.cell_type=="code"]
        if not code or any(c.outputs or c.execution_count is not None for c in code):
            raise SystemExit(f"Missing code or committed outputs in {path.name}")
        if args.python_cells:
            # No IPython magics; same notebook cells executed sequentially from notebooks/.
            subprocess.run([sys.executable,"-c","\n\n".join(c.source for c in code)],
                           cwd=path.parent,check=True,timeout=90)
        else:
            from nbclient import NotebookClient
            NotebookClient(notebook,kernel_name="agent-engineering",timeout=90,
                           resources={"metadata":{"path":str(path.parent)}}).execute()
        print(f"PASS {path.name}",flush=True)
    print(f"{'Python-cell' if args.python_cells else 'Jupyter-kernel'} execution: {len(paths)}/{len(paths)}")
if __name__=="__main__":
    main()
