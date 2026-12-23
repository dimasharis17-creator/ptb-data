import json, urllib.request, urllib.parse
from http.server import BaseHTTPRequestHandler

class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
        sym = q.get('symbol',['BBCA'])[0].upper().replace('.JK','') + '.JK'
        interval = q.get('interval',['5m'])[0]
        rng = q.get('range',['1d'])[0]
        url = f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?interval={interval}&range={rng}"
        try:
            req = urllib.request.Request(url, headers={'User-Agent':'Mozilla/5.0'})
            data = json.load(urllib.request.urlopen(req, timeout=15))
            r = data['chart']['result'][0]
            meta, ts = r['meta'], r.get('timestamp',[])
            ind = r['indicators']['quote'][0]
            candles = [{'t':ts[i]*1000,'o':ind['open'][i],'h':ind['high'][i],'l':ind['low'][i],'c':ind['close'][i],'v':ind['volume'][i] or 0} for i in range(len(ts)) if ind['close'][i] is not None]
            price = meta.get('regularMarketPrice') or candles[-1]['c']
            prev = meta.get('chartPreviousClose') or meta.get('previousClose')
            out = {'symbol':sym[:-3],'price':price,'changePct':(price-prev)/prev*100 if prev else None,'timestamp':candles[-1]['t'],'candles':candles}
            body, code = json.dumps(out).encode(), 200
        except Exception as e:
            body, code = json.dumps({'error':str(e)}).encode(), 502
        self.send_response(code)
        self.send_header('Content-Type','application/json')
        self.send_header('Access-Control-Allow-Origin','*')
        self.end_headers()
        self.wfile.write(body)
