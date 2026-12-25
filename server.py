# Serves the game and relays room messages (phones on mobile data cannot reach each other directly).
# GET /events?room=&id=  -> stream of messages (Server-Sent Events)
# POST /create?room=      -> 409 if the room already has a host
# POST /send?room=&id=&to=host|*  -> 404 if the room has no host
import json, os, queue, sys, threading
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

rooms = {}  # room -> {player id: message queue}
lock = threading.Lock()
ONLINE = bool(os.environ.get('ONLINE'))  # Game Center: relay only, behind /api/, no files


class H(SimpleHTTPRequestHandler):
    timeout = 40  # a dead phone must not keep its line open

    def args(self):
        u = urlparse(self.path)
        a = {k: v[0] for k, v in parse_qs(u.query).items()}
        return u.path.removeprefix('/api'), a.get('room', '')[:8], a.get('id', '')[:40], a.get('to', '')[:40]

    def put(self, box, msg):
        try:
            box.put_nowait(msg)
        except queue.Full:
            pass  # this player stopped listening; its line times out

    def do_GET(self):
        path, room, me, _ = self.args()
        if path != '/events':
            return self.send_error(404) if ONLINE else super().do_GET()
        box = queue.Queue(500)
        with lock:
            if sum(map(len, rooms.values())) >= 300 or len(rooms.get(room, {})) >= 6:
                return self.send_error(503)  # full: keeps the small container safe
            rooms.setdefault(room, {})[me] = box
        self.send_response(200)
        self.send_header('Content-Type', 'text/event-stream')
        self.end_headers()
        try:
            self.wfile.write(b': hi\n\n')
            self.wfile.flush()
            while True:
                try:
                    msg = box.get(timeout=15)
                except queue.Empty:
                    msg = None
                self.wfile.write(b': ping\n\n' if msg is None else b'data: ' + msg + b'\n\n')
                self.wfile.flush()
        except OSError:
            pass
        finally:
            with lock:
                r = rooms.get(room, {})
                if r.get(me) is box:  # not replaced by a reconnect
                    del r[me]
                    bye = json.dumps({'from': me, 'data': {'t': 'hostleft' if me == 'host' else 'leave'}}).encode()
                    for b in r.values():
                        self.put(b, bye)
                    if not r:
                        rooms.pop(room, None)

    def do_POST(self):
        path, room, me, to = self.args()
        body = self.rfile.read(min(int(self.headers.get('Content-Length') or 0), 65536))
        with lock:
            r = rooms.get(room, {})
            if path == '/create':
                code = 409 if 'host' in r else 200
            elif path != '/send' or 'host' not in r:
                code = 404
            else:
                try:
                    msg, code = json.dumps({'from': me, 'data': json.loads(body)}).encode(), 200
                except ValueError:
                    code = 400
                if code == 200:
                    for i, b in r.items():
                        if i == to or (to == '*' and i != me):
                            self.put(b, msg)
        self.send_response(code)
        self.send_header('Content-Length', '0')
        self.end_headers()

    def end_headers(self):
        self.send_header('Access-Control-Allow-Origin', '*')  # the hub page lives on another address
        self.send_header('Cache-Control', 'no-cache')  # phones must not keep an old version of the game
        super().end_headers()

    def log_message(self, *a):
        pass


ThreadingHTTPServer((os.environ.get('HOST', '127.0.0.1'), int(sys.argv[1]) if len(sys.argv) > 1 else 8765), H).serve_forever()
