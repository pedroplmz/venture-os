"""Serve the investigation workspace on loopback, without storing uploads."""
import argparse
import json
import sys
from http.server import ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / 'p002'))
from app import Handler as P002Handler

ROLES = ('invoices', 'payments', 'events')
ASSETS = {
    '/': ('web/index.html', 'text/html'),
    **{f'/samples/routing/{role}.csv': (f'samples/routing/{role}.csv', 'text/csv') for role in ROLES},
    '/report.js': ('web/report.js', 'text/javascript'),
    '/app.js': ('web/app.js', 'text/javascript'),
    '/style.css': ('web/style.css', 'text/css'),
    **{f'/samples/{role}.csv': (f'samples/{role}.csv', 'text/csv') for role in ROLES},
}


def dispatch(path, payload):
    if path not in ('/profile', '/investigate', '/relationship', '/headers'):
        raise KeyError('Unknown endpoint.')
    if not isinstance(payload, dict):
        raise ValueError('Expected a JSON object.')
    if path == '/investigate' and payload.get('confirmed') is not True:
        raise ValueError('Confirm both relationships before investigating.')
    from profile_data import prepare_import, profile, read_csv, relationship
    if path == '/headers':
        return {'headers': read_csv(payload.get('csv'))[0]}
    tables, source_mapping, originals = prepare_import(payload.get('files'), payload.get('mapping', {}))
    if path == '/profile':
        return dict(profile(tables), source_mapping=source_mapping)
    if path == '/relationship':
        return relationship(tables, payload.get('role'), payload.get('left'), payload.get('right'))
    keys = payload.get('keys')
    if not isinstance(keys, dict) or set(keys) != {'payments', 'events'}:
        raise ValueError('Select both relationships.')
    for role, pair in keys.items():
        if (not isinstance(pair, list) or len(pair) != 2 or
                pair[0] not in tables['invoices'][0] or pair[1] not in tables[role][0]):
            raise ValueError(f'Select valid columns for {role}.')
    from analysis import analyze
    return dict(analyze(tables, keys), source_records=originals, source_mapping=source_mapping)


class Handler(P002Handler):
    def do_GET(self):
        if not self.local() or self.path not in ASSETS:
            return self.reply(404, b'{}')
        path, mime = ASSETS[self.path]
        self.reply(200, (ROOT / path).read_bytes(), mime)

    def do_POST(self):
        if (not self.local() or self.headers.get('Origin') not in (None, 'http://' + self.headers['Host'])
                or self.headers.get_content_type() != 'application/json'):
            return self.reply(403, b'{}')
        if self.path not in ('/profile', '/investigate', '/relationship', '/headers'):
            return self.reply(404, b'{}')
        try:
            length = int(self.headers.get('Content-Length', '0'))
            if not 0 < length <= 7 * 1024 * 1024:
                raise ValueError('Request exceeds the local import limit.')
            result = dispatch(self.path, json.loads(self.rfile.read(length)))
            self.reply(200, json.dumps(result, allow_nan=False).encode())
        except (KeyError, TypeError, ValueError, RecursionError, OverflowError) as exc:
            self.reply(400, json.dumps({'error': str(exc)}).encode())


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--port', type=int, default=8766)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--open-browser', action='store_true')
    mode.add_argument('--check', action='store_true', help='Check local startup and exit')
    args = parser.parse_args()
    with ThreadingHTTPServer(('127.0.0.1', args.port), Handler) as server:
        url = f'http://127.0.0.1:{server.server_port}/'
        if args.check:
            for path, _ in ASSETS.values():
                if not (ROOT / path).is_file():
                    parser.error(f'Missing asset: {path}')
            print(f'Ready {url}')
            sys.exit(0)
        print(f'Open {url} - Ctrl+C to stop', flush=True)
        if args.open_browser:
            import webbrowser
            if not webbrowser.open(url):
                print('Open the address above in your browser.')
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
