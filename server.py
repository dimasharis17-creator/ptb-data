
import os, json, urllib.request, urllib.parse
from http.server import BaseHTTPRequestHandler, HTTPServer
class H(BaseHTTPRequestHandler):
    def do_GET(self):
        u = urllib.parse.urlparse(self.path); q = urllib.parse.parse_qs(u.query)
        if u.path == '/api/quote':
            sym = (q.get('symbol',['BBCA'])[0]).upper().replace('.JK','') + '.JK'
            interval = q.get('interval',['5m'])[0]; rng = q.get('range',['1d'])[0]
            url = "https://query1.finance.yahoo.com/v8/finance/chart/%s?interval=%s&range=%s&includePrePost=false" % (sym, interval, rng)
            try:
                req = urllib.request.Request(url, headers={'User-Agent':'Mozilla/5.0'})
                data = json.load(urllib.request.urlopen(req, timeout=15))
                r = data['chart']['result'][0]; meta = r['meta']; ts = r.get('timestamp',[])
                ind = r['indicators']['quote'][0]
                candles = [{'t':ts[i]*1000,'o':ind['open'][i],'h':ind['high'][i],'l':ind['low'][i],'c':ind['close'][i],'v':ind['volume'][i] or 0} for i in range(len(ts)) if ind['close'][i] is not None]
                price = meta.get('regularMarketPrice') or (candles[-1]['c'] if candles else None)
                prev = meta.get('chartPreviousClose') or meta.get('previousClose')
                out = {'symbol':sym.replace('.JK',''),'price':price,'changePct':((price-prev)/prev*100 if price and prev else None),'timestamp':(candles[-1]['t'] if candles else None),'candles':candles,'source':'Yahoo Finance delay'}
                body = json.dumps(out).encode(); code=200
            except Exception as e:
                body = json.dumps({'error':str(e)}).encode(); code=502
            self.send_response(code); self.send_header('Content-Type','application/json')
            self.send_header('Access-Control-Allow-Origin','*'); self.end_headers(); self.wfile.write(body); return
        self.send_response(200); self.send_header('Content-Type','text/html; charset=utf-8'); self.end_headers()
        self.wfile.write("<h1>API Data Delay Saham BEI</h1><p>Coba: /api/quote?symbol=BBCA</p>".encode())
    def log_message(self,*a): pass
if __name__ == '__main__':
    HTTPServer(('0.0.0.0', int(os.environ.get('PORT',8000))), H).serve_forever()
