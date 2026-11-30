"""receiver.py <outfile>: one-shot localhost:8765 POST receiver (CORS open) that writes the body to <outfile> and exits."""
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
class H(BaseHTTPRequestHandler):
    def _h(self):
        self.send_header("Access-Control-Allow-Origin", "*"); self.send_header("Access-Control-Allow-Headers", "*")
        self.send_header("Access-Control-Allow-Private-Network", "true")
    def do_OPTIONS(self): self.send_response(204); self._h(); self.end_headers()
    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0)); open(sys.argv[1], "wb").write(self.rfile.read(n))
        self.send_response(200); self._h(); self.end_headers(); self.wfile.write(b"ok"); raise SystemExit
HTTPServer(("127.0.0.1", 8765), H).serve_forever()
