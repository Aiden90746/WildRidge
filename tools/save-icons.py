# Saves the little animal pictures. Run this, then open the game once with ?icons
import base64, re, os
from http.server import *
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets')
class H(BaseHTTPRequestHandler):
    def do_POST(self):
        k = re.fullmatch(r'/([a-z]+)', self.path); d = self.rfile.read(int(self.headers['Content-Length'])).decode()
        if k: open(f'{OUT}/icon-{k[1]}.png', 'wb').write(base64.b64decode(d.split(',')[1])); print(k[1], flush=True)
        self.send_response(204); self.end_headers()
HTTPServer(('127.0.0.1', 8467), H).serve_forever()
