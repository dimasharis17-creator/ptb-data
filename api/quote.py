import json, urllib.request, urllib.parse
from http.server import BaseHTTPRequestHandler

def ambil(sym, interval, rng):
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?interval={interval}&range={rng}"
    req = urllib.request.Request(url, headers={'User-Agent':'Mozilla/5.0'})
    data = json.load(urllib.request.urlopen(req, timeout=15))
    hasil = (data.get('chart') or {}).get('result') or []
    if not hasil:
        return None, []
    r = hasil[0]
    ts = r.get('timestamp') or []
    ind = ((r.get('indicators') or {}).get('quote') or [{}])[0]
    candles = []
    for i in range(len(ts)):
        c = (ind.get('close') or [None]*len(ts))[i]
        if c is None:
            continue
        candles.append({'t':ts[i]*1000,'o':ind['open'][i] or c,'h':ind['high'][i] or c,'l':ind['low'][i] or c,'c':c,'v':(ind.get('volume') or [0]*len(ts))[i] or 0})
    return r.get('meta') or {}, candles

class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
        sym = q.get('symbol',['BBCA'])[0].upper().replace('.JK','') + '.JK'
        interval = q.get('interval',['5m'])[0]
        rng = q.get('range',['1d'])[0]
        try:
            meta, candles = ambil(sym, interval, rng)
            if not candles:
                meta, candles = ambil(sym, '5m', '5d')
            if not candles:
                meta, candles = ambil(sym, '1d', '1mo')
            if not candles:
                raise Exception('data kosong dari sumber, coba lagi sebentar')
            price = (meta or {}).get('regularMarketPrice') or candles[-1]['c']
            prev = (meta or {}).get('chartPreviousClose') or (meta or {}).get('previousClose')
            out = {'symbol':sym[:-3],'price':price,'changePct':(price-prev)/prev*100 if prev else 0,'timestamp':candles[-1]['t'],'candles':candles}
            body, code = json.dumps(out).encode(), 200
        except Exception as e:
            body, code = json.dumps({'error':str(e)}).encode(), 502
        self.send_response(code)
        self.send_header('Content-Type','application/json')
        self.send_header('Access-Control-Allow-Origin','*')
        self.end_headers()
        self.wfile.write(body)
