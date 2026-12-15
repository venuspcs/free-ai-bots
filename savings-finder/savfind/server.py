import json, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from .page import render


def serve(engine, port):
    class H(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def send(self, code, body, ctype='text/html; charset=utf-8'):
            b = body.encode('utf-8') if isinstance(body, str) else body
            self.send_response(code); self.send_header('Content-Type', ctype); self.send_header('Content-Length', str(len(b)))
            self.send_header('Cache-Control', 'no-store'); self.send_header('X-Content-Type-Options', 'nosniff'); self.end_headers(); self.wfile.write(b)

        def host_ok(self):
            h = (self.headers.get('Host') or '').split(':')[0]
            return h in ('127.0.0.1', 'localhost')

        def do_GET(self):
            if not self.host_ok():
                return self.send(403, 'Forbidden')
            p = self.path.split('?')[0]
            if p == '/':
                if engine.settings.get('refresh_on_reload', True):
                    engine.request_refresh(min_age=300)
                return self.send(200, render(engine))
            if p == '/api/status':
                return self.send(200, json.dumps(engine.status()), 'application/json')
            self.send(404, 'Not found')

        def do_POST(self):
            if not self.host_ok() or (self.headers.get('Origin') not in (None, f'http://127.0.0.1:{engine.port}', f'http://localhost:{engine.port}')):
                return self.send(403, 'Forbidden')
            if self.path == '/api/refresh':
                engine.request_refresh(min_age=30)
                return self.send(200, '{"ok":true}', 'application/json')
            if self.path == '/api/picks':
                try:
                    n = min(int(self.headers.get('Content-Length') or 0), 4096)
                    data = json.loads(self.rfile.read(n) or b'{}')
                    engine.edit_picks(str(data.get('action')), data)
                except Exception:
                    return self.send(400, '{"ok":false}', 'application/json')
                return self.send(200, '{"ok":true}', 'application/json')
            self.send(404, 'Not found')

    last = None
    for p in range(port, port + 20):
        try:
            httpd = ThreadingHTTPServer(('127.0.0.1', p), H)
            threading.Thread(target=httpd.serve_forever, daemon=True).start()
            return p
        except OSError as e:
            last = e
    raise last
