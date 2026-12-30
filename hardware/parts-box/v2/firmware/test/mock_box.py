#!/usr/bin/env python3
"""A stand-in for the box, to try the web page without an ESP32: python3 test/mock_box.py [port]
Open http://localhost:8123. It keeps nothing. /turn?to=5 turns the lid."""
import csv, http.server, io, json, os, sys, urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
rows = list(csv.DictReader(open(HERE + '/../../../compartments.csv', newline='')))
for r in rows:
    r['Count'] = r.pop(next(k for k in r if k.startswith('For ')))
S = {'name': 'partsbox', 'position': 14, 'revision': 1, 'find': 0, 'findInner': False, 'learning': False, 'setup': False, 'sensors': [[2100, 900], [40, 880], [1900, 910], [60, 900], [2200, 950]]}


class H(http.server.BaseHTTPRequestHandler):
    def out(self, body, kind='text/plain', code=200):
        b = body.encode()
        self.send_response(code); self.send_header('Content-Type', kind + '; charset=utf-8'); self.send_header('Content-Length', str(len(b))); self.end_headers(); self.wfile.write(b)

    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        if u.path == '/':
            return self.out(open(HERE + '/../web/index.html').read(), 'text/html')
        if u.path == '/turn':
            S['position'] = int(urllib.parse.parse_qs(u.query)['to'][0]); return self.out('ok')
        if u.path == '/api/state':
            return self.out(json.dumps(S), 'application/json')
        if u.path == '/api/catalog':
            return self.out(json.dumps(rows), 'application/json')
        self.out('Not found.', code=404)

    def do_POST(self):
        body = self.rfile.read(int(self.headers['Content-Length'])).decode()
        if 'X-Parts-Box' not in self.headers:
            return self.out('The header X-Parts-Box is missing.', code=403)
        q = {k: v[0] for k, v in urllib.parse.parse_qs(body, keep_blank_values=True).items()}
        if self.path == '/api/cell':
            if q['field'] == 'Count' and q['value'] and not q['value'].isdigit():
                return self.out('The count must be a whole number.', code=400)
            [r for r in rows if r['Position'] == q['position'] and r['Ring'] == q['ring']][0][q['field']] = q['value']; S['revision'] += 1
        elif self.path == '/api/find':
            S['find'], S['findInner'] = int(q['position']), q['ring'] == 'inner'
        elif self.path == '/api/csv':
            rows[:] = csv.DictReader(io.StringIO(body)); S['revision'] += 1
        elif self.path == '/api/learn':
            S['learning'] = q['do'] == 'start'
        self.out('ok')

    def log_message(self, *a):
        pass


http.server.ThreadingHTTPServer(('127.0.0.1', int(sys.argv[1]) if len(sys.argv) > 1 else 8123), H).serve_forever()
