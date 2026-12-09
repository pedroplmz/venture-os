"""Launch with python3 prototypes/p002/app.py."""
import argparse
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from investigation import preview, run

ROOT = Path(__file__).resolve().parent
ASSETS = {'/': ('web/index.html','text/html'), '/app.js': ('web/app.js','text/javascript'),
          '/style.css': ('web/style.css','text/css')}
for name in ('expected','observed'):
    ASSETS[f'/samples/{name}.csv'] = (f'samples/{name}.csv','text/csv')


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def reply(self, status, data, mime='application/json'):
        self.send_response(status)
        self.send_header('Content-Type', mime+'; charset=utf-8')
        self.send_header('Content-Length', str(len(data)))
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Content-Security-Policy',"default-src 'self'; object-src 'none'; frame-ancestors 'none'; base-uri 'none'")
        self.end_headers()
        self.wfile.write(data)

    def local(self):
        return self.headers.get('Host') in {f'{h}:{self.server.server_port}' for h in ('localhost','127.0.0.1')}

    def do_GET(self):
        if not self.local() or self.path not in ASSETS:
            return self.reply(404,b'{}')
        path,mime = ASSETS[self.path]
        self.reply(200,(ROOT/path).read_bytes(),mime)

    def do_POST(self):
        origin = self.headers.get('Origin')
        if not self.local() or origin not in (None,'http://'+self.headers['Host']) or self.headers.get_content_type() != 'application/json':
            return self.reply(403,b'{}')
        try:
            length = int(self.headers.get('Content-Length','0'))
            if not 0 < length <= 7*1024*1024:
                raise ValueError('Request exceeds the local import limit.')
            p = json.loads(self.rfile.read(length))
            if self.path == '/preview':
                result = preview(p['csv'])
            elif self.path == '/investigate':
                result = run(p)
            else:
                return self.reply(404,b'{}')
            self.reply(200,json.dumps(result).encode())
        except (ValueError,KeyError,AttributeError,TypeError,OverflowError,RecursionError) as exc:
            self.reply(400,json.dumps({'error': str(exc) or 'Check the input format.'}).encode())


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--port',type=int,default=8765)
    args = parser.parse_args()
    with ThreadingHTTPServer(('127.0.0.1', args.port),Handler) as server:
        print(f'Open http://127.0.0.1:{server.server_port} • Ctrl+C to stop',flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
