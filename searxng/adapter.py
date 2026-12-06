"""DeepSeek Search API (POST /v1/tools/search) -> local SearXNG JSON. Runs in WSL, binds 127.0.0.1 only.
usage: python3 adapter.py <token>   (DSH sends it as Authorization: Bearer <token>)"""
import hmac, json, sys, urllib.parse, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
TOKEN = sys.argv[1]
SEARX = 'http://127.0.0.1:8888/search?'
IMG_WORDS = ('รูป', 'ภาพ', 'image', 'photo', 'picture', 'wallpaper', 'pic ')


class H(BaseHTTPRequestHandler):
    def send(self, code, obj):
        b = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(code); self.send_header('content-type', 'application/json; charset=utf-8'); self.send_header('content-length', str(len(b))); self.end_headers(); self.wfile.write(b)

    def do_POST(self):
        if not hmac.compare_digest(self.headers.get('authorization', '').removeprefix('Bearer ').strip(), TOKEN): return self.send(401, {'error': 'unauthorized'})
        if self.path.split('?')[0] not in ('/search', '/v1/tools/search'): return self.send(404, {'error': 'not found'})
        try: req = json.loads(self.rfile.read(int(self.headers.get('content-length') or 0)))
        except ValueError: return self.send(400, {'error': 'bad json'})
        q = (req.get('query') or '').strip()
        if not q: return self.send(400, {'error': 'empty query'})
        n = max(1, min(int(req.get('count') or 10), 50))
        try:
            with urllib.request.urlopen(SEARX + urllib.parse.urlencode({'q': q, 'format': 'json'}), timeout=25) as r: data = json.load(r)
        except Exception as e:
            return self.send(502, {'error': 'searxng: ' + str(e)[:200]})
        out = []
        if any(k in q.lower() for k in IMG_WORDS):  # image intent: add direct image URLs (img_src) from SearXNG's images category
            try:
                with urllib.request.urlopen(SEARX + urllib.parse.urlencode({'q': q, 'format': 'json', 'categories': 'images'}), timeout=50) as r: imgs = json.load(r).get('results', [])
            except Exception:
                imgs = []
            for i, x in enumerate(imgs[:max(3, n // 2)]):
                src = x.get('img_src') or ''
                if not src: continue
                t = x.get('title') or 'image'
                out.append({'rerank_score': 2.5, 'title': 'IMAGE: ' + t, 'url': x.get('url') or src, 'snippet': ('Direct image URL: ' + src)[:200], 'summary': 'Direct image URL: %s | page: %s | %s' % (src, x.get('url') or '', x.get('resolution') or ''),
                            'content': '', 'site_name': urllib.parse.urlparse(x.get('url') or src).hostname, 'site_icon': None, 'date': None, 'authority': -1})
        for i, x in enumerate(data.get('results', [])[:n]):
            c = (x.get('content') or '').strip()
            d = x.get('publishedDate')
            out.append({'rerank_score': round(max(0.0, 3.0 - i * 0.2), 2), 'title': x.get('title') or '', 'url': x.get('url') or '', 'snippet': c[:200], 'summary': c[:800],
                        'content': '', 'site_name': urllib.parse.urlparse(x.get('url') or '').hostname, 'site_icon': None, 'date': d if d and 'T' in d else None, 'authority': -1})
        self.send(200, {'results': out})

    def log_message(self, *a): pass


ThreadingHTTPServer(('127.0.0.1', 8181), H).serve_forever()
