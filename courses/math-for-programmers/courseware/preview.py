"""Local static preview with the public runtime CORS headers."""
import argparse
import functools
import http.server
from pathlib import Path

class Handler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        if self.path.startswith("/python-runtime/") or self.path=="/python-worker.js":
            self.send_header("Access-Control-Allow-Origin","*")
        super().end_headers()

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--port",type=int,default=8080)
    p.add_argument("--directory",type=Path,default=Path(__file__).resolve().parent.parent/"dist")
    args=p.parse_args()
    with http.server.ThreadingHTTPServer(("127.0.0.1",args.port),functools.partial(Handler,directory=str(args.directory))) as server:
        print(f"Preview http://127.0.0.1:{args.port}",flush=True)
        server.serve_forever()
