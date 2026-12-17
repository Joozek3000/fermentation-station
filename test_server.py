# py test_server.py   Checks the demo order API in server.py against a throwaway orders file.
import json, tempfile, threading, unittest, urllib.request, urllib.error
from http.server import ThreadingHTTPServer
from pathlib import Path
import server

class Orders(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory(); server.ORDERS = Path(cls.tmp.name) / 'orders.jsonl'
        cls.srv = ThreadingHTTPServer(('127.0.0.1', 0), server.Handler)
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()
        cls.url = f'http://127.0.0.1:{cls.srv.server_port}/api/orders'

    @classmethod
    def tearDownClass(cls): cls.srv.shutdown(); cls.srv.server_close(); cls.tmp.cleanup()

    def post(self, body, kind='application/json'):
        req = urllib.request.Request(self.url, json.dumps(body).encode(), {'Content-Type': kind})
        try:
            with urllib.request.urlopen(req) as r: return r.status, json.load(r)
        except urllib.error.HTTPError as e: return e.code, json.load(e)

    def test_order(self):
        code, o = self.post({'items': [{'id': 'kimchi', 'qty': 2}, {'id': 'sampler', 'qty': 1}, {'id': 'kimchi', 'qty': 1}]})
        self.assertEqual(code, 201)
        self.assertEqual(o['total'], 3 * 9 + 32)                       # prices come from index.html, not the request
        self.assertRegex(o['order'], r'^FS-\d{4}$')
        _, again = self.post({'items': [{'id': 'kvas', 'qty': 1}]})
        self.assertEqual(int(again['order'][3:]), int(o['order'][3:]) + 1)
        self.assertEqual(len(server.ORDERS.read_text(encoding='utf-8').splitlines()), 2)

    def test_refusals(self):
        for body in ({'items': []}, {'items': [{'id': 'caviar', 'qty': 1}]}, {'items': [{'id': 'kimchi', 'qty': 0}]},
                     {'items': [{'id': 'kimchi', 'qty': 1.5}]}, {'items': [{'id': 'kimchi', 'qty': True}]},
                     {'items': [{'id': 'kimchi', 'qty': 100}]}, [1, 2], 'kimchi'):
            code, o = self.post(body)
            self.assertEqual(code, 400, body); self.assertIn('error', o)
        self.assertEqual(self.post({'items': [{'id': 'kimchi', 'qty': 1}]}, 'text/plain')[0], 415)

if __name__ == '__main__': unittest.main()
