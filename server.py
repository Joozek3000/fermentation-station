# py server.py   Serves the site at http://127.0.0.1:8137 and takes demo orders. Standard library only.
# POST /api/orders  {"items": [{"id": "kimchi", "qty": 2}, ...]}  ->  201 {"order": "FS-1001", "total": 18, ...} or 4xx {"error": "..."}
# Names and prices come from the data-add buttons in index.html, so they live in one place and the browser can't set them.
# Nothing is charged or sent anywhere: each order is one JSON line in orders.jsonl, which git ignores.
import json, re, threading, time
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ORDERS = ROOT / 'orders.jsonl'
CATALOG = {k: {'name': n, 'price': int(p)} for k, n, p in re.findall(
    r'data-add="([^"]+)" data-name="([^"]+)" data-price="(\d+)"', (ROOT / 'index.html').read_text(encoding='utf-8'))}
LOCK = threading.Lock()

def place(body):
    """Checks a basket and saves it as an order. Raises ValueError with a message for the shopper."""
    items = body.get('items') if isinstance(body, dict) else None
    if not isinstance(items, list) or not items: raise ValueError('The basket is empty.')
    qty = {}
    for it in items:
        k, n = (it.get('id'), it.get('qty')) if isinstance(it, dict) else (None, None)
        if k not in CATALOG: raise ValueError('Something in the basket is not on the counter any more.')
        if type(n) is not int or n < 1: raise ValueError('Each line needs a whole number of jars.')
        qty[k] = qty.get(k, 0) + n
        if qty[k] > 99: raise ValueError('That is a lot of ' + CATALOG[k]['name'] + '. 99 is the most per order.')
    lines = [{'id': k, 'name': CATALOG[k]['name'], 'qty': n, 'price': CATALOG[k]['price']} for k, n in qty.items()]
    with LOCK:  # ponytail: counts the file's lines for each order number, fine for a demo's few hundred orders
        count = sum(1 for _ in ORDERS.open(encoding='utf-8')) if ORDERS.exists() else 0
        order = {'order': f'FS-{1001 + count}', 'placed': time.strftime('%Y-%m-%dT%H:%M:%S%z'),
                 'items': lines, 'total': sum(l['qty'] * l['price'] for l in lines)}
        with ORDERS.open('a', encoding='utf-8') as f: f.write(json.dumps(order) + '\n')
    return order

class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw): super().__init__(*a, directory=str(ROOT), **kw)

    def reply(self, code, data):
        b = json.dumps(data).encode()
        self.send_response(code)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def do_POST(self):
        if self.path != '/api/orders': return self.reply(404, {'error': 'There is nothing to post to here.'})
        # JSON only: another site's page can't send that without a CORS preflight, which this server never allows
        if self.headers.get_content_type() != 'application/json': return self.reply(415, {'error': 'Send the basket as JSON.'})
        try: size = int(self.headers.get('Content-Length', ''))
        except ValueError: return self.reply(411, {'error': 'The basket arrived without a length.'})
        if not 0 < size <= 10_000: return self.reply(413, {'error': 'That basket is too big to send.'})
        try: body = json.loads(self.rfile.read(size))
        except ValueError: return self.reply(400, {'error': 'The basket arrived garbled.'})
        try: self.reply(201, place(body))
        except ValueError as e: self.reply(400, {'error': str(e)})
        except OSError as e:
            self.log_error('could not save an order to %s: %s', ORDERS, e)
            self.reply(500, {'error': 'The order could not be saved. Try again in a moment.'})

if __name__ == '__main__':
    if not CATALOG: raise SystemExit('No data-add buttons with a data-price found in index.html, so there is nothing to sell.')
    srv = ThreadingHTTPServer(('127.0.0.1', 8137), Handler)
    print(f'Fermentation Station at http://127.0.0.1:8137 ({len(CATALOG)} things on the counter). Orders go to {ORDERS.name}. Ctrl+C stops it.')
    try: srv.serve_forever()
    except KeyboardInterrupt: pass
