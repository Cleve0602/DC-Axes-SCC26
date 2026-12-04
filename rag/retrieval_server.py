"""Reconstructed retrieval HTTP service; private cluster only."""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from retrieve import retrieve
class Handler(BaseHTTPRequestHandler):
    def send_json(self, data, status=200):
        body=json.dumps(data).encode(); self.send_response(status)
        self.send_header('Content-Type','application/json'); self.send_header('Content-Length',str(len(body))); self.end_headers(); self.wfile.write(body)
    def do_GET(self):
        if self.path=='/health': self.send_json({'status':'ok','node':'compute5','service':'retrieval'})
        else: self.send_json({'error':'Not found'},404)
    def do_POST(self):
        if self.path!='/retrieve': self.send_json({'error':'Not found'},404); return
        try:
            n=int(self.headers.get('Content-Length',0))
            if not 0<n<=8192: raise ValueError('Invalid request size')
            q=json.loads(self.rfile.read(n))['question']
            if not isinstance(q,str) or not q.strip(): raise ValueError('Question required')
            self.send_json(retrieve(q))
        except (ValueError, KeyError, TypeError): self.send_json({'error':'Invalid request'},400)
        except Exception as e: print(e,flush=True); self.send_json({'error':'Retrieval failed'},500)
if __name__=='__main__': HTTPServer(('10.10.0.104',5001),Handler).serve_forever()
