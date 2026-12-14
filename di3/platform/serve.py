"""Local server for Droplet Intelligence v3 (endpoints under /api/v3/, page at /). The v2.1 server and browser
demo are unchanged and run separately (cd package_v2.1 && python -m droplet.serve)."""
import json, argparse
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from .engine import Engine
from .. import ROOT

WEB = ROOT / 'web_v3'

def make_handler(engine):
    class H(BaseHTTPRequestHandler):
        def _send(self, code, obj, ctype='application/json'):
            body = obj if isinstance(obj, bytes) else json.dumps(obj, indent=1).encode()
            self.send_response(code); self.send_header('Content-Type', ctype); self.send_header('Content-Length', str(len(body)))
            self.send_header('X-Content-Type-Options', 'nosniff'); self.end_headers(); self.wfile.write(body)
        def log_message(self, *a): pass
        def do_GET(self):
            if self.path == '/api/v3/health': return self._send(200, {'status': 'ok', 'model_version': engine.b['version']})
            if self.path == '/api/v3/metadata':
                b = engine.b; return self._send(200, {k: b[k] for k in ['version', 'status', 'features', 'support', 'train_phi_range', 'q_fluid', 'evidence', 'code_commit', 'L_sha256', 'data_sha256']}
                                                | {'surfaces': b['surface_descriptors']})
            if self.path == '/api/v3/recommend': return self._send(200, engine.recommend(10))
            if self.path in ('/', '/index.html'): return self._send(200, (WEB / 'index.html').read_bytes(), 'text/html; charset=utf-8')
            return self._send(404, {'error': 'not found'})
        def do_POST(self):
            if self.headers.get('Content-Type', '').split(';')[0] != 'application/json': return self._send(415, {'error': 'Content-Type must be application/json'})
            try:
                n = int(self.headers.get('Content-Length', 0))
                if n > 100_000: raise ValueError('request too large')
                p = json.loads(self.rfile.read(n))
                if self.path == '/api/v3/predict': return self._send(200, engine.predict(p))
                if self.path == '/api/v3/compare': return self._send(200, engine.compare(p['conditions'], p['surfaces'], p.get('objective', 'max'), p.get('target')))
                if self.path == '/api/v3/design': return self._send(200, engine.design(p['fluids'], p['V'], p['D_mm'], p.get('objective', 'min'), p.get('target'), p.get('robust', True))[:10])
                return self._send(404, {'error': 'not found'})
            except (ValueError, KeyError, TypeError, json.JSONDecodeError) as e:
                return self._send(422, {'error': str(e)})
    return H

if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('--port', type=int, default=8001); args = a.parse_args()
    srv = ThreadingHTTPServer(('127.0.0.1', args.port), make_handler(Engine()))
    print(f'Droplet Intelligence v3 at http://127.0.0.1:{args.port}  (v2.1 demo still runs separately: cd package_v2.1 && python -m droplet.serve)'); srv.serve_forever()
