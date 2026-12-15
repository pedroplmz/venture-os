import http.client
import sys
import threading
import unittest
from http.server import ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from workspace_server import Handler


class LocalBoundary(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
        cls.worker = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.worker.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.worker.join()
        cls.server.server_close()

    def request(self, path, method='GET', headers=None, body=None):
        conn = http.client.HTTPConnection(*self.server.server_address)
        try:
            conn.request(method, path, body, headers or {})
            response = conn.getresponse()
            response.read()
            return response.status, response.headers
        finally:
            conn.close()

    def test_static_allowlist_excludes_evaluation_inputs(self):
        self.assertEqual(self.request('/evaluation/truth.csv')[0], 404)
        status, headers = self.request('/')
        self.assertEqual(status, 200)
        self.assertIn("frame-ancestors 'none'", headers['Content-Security-Policy'])

    def test_cross_origin_and_unexpected_host(self):
        self.assertEqual(self.request('/', headers={'Host': 'example.invalid'})[0], 404)
        self.assertEqual(self.request('/investigate', 'POST', {
            'Content-Type': 'application/json', 'Origin': 'http://example.invalid'}, '{}')[0], 403)

    def test_oversize_and_malformed(self):
        for extra, body in (({'Content-Length':'7340033'}, ''), ({}, b'\xff')):
            self.assertEqual(self.request('/profile', 'POST', {
                'Content-Type': 'application/json', **extra}, body)[0], 400)
