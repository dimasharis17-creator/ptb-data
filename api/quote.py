import json, time, urllib.request, urllib.parse
from http.server import BaseHTTPRequestHandler

HEADERS={"User-Agent":"Mozilla/5.0","Accept":"application/json"}

def ambil(sym, interval, rng):
    err=None
    for host in ("query1.finance.yahoo.com","query2.finance.yahoo.com"):
        url=("https://"+host+"/v8/finance/chart/"+sym+".JK?interval="+interval+
             "&range="+rng+"&includePrePost=false&_="+str(int(time.time())))
        try:
            req=urllib.request.Request(url,headers=HEADERS)
            data=json.load(urllib.request.urlopen(req,timeout=15))
            r=data["chart"]["result"][0]
            if r.get("timestamp"):
                return r
        except Exception as e:
            err=e
    raise Exception(str(err))

class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        q=urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
        sym=q.get("symbol",["BBCA"])[0].upper()
        interval=q.get("interval",["5m"])[0]
        rng=q.get("range",["5d"])[0]
        try:
            r=ambil(sym,interval,rng)
            meta=r.get("meta",{})
            ts=r.get("timestamp",[])
            qd=r["indicators"]["quote"][0]
            candles=[]
            for i,t in enumerate(ts):
                o,h,l,c,v=(qd[k][i] for k in ("open","high","low","close","volume"))
                if None in (o,h,l,c):
                    continue
                candles.append({"t":t*1000,"o":o,"h":h,"l":l,"c":c,"v":v or 0})
            if not candles:
                raise Exception("data kosong")
            price=meta.get("regularMarketPrice") or candles[-1]["c"]
            prev=meta.get("chartPreviousClose") or price
            out={"symbol":sym,"price":price,
                 "changePct":(price-prev)/prev*100 if prev else 0,
                 "timestamp":(meta.get("regularMarketTime") or ts[-1])*1000,
                 "candles":candles}
            body,code=json.dumps(out).encode(),200
        except Exception as e:
            body,code=json.dumps({"error":str(e)}).encode(),502
        self.send_response(code)
        self.send_header("Content-Type","application/json")
        self.send_header("Access-Control-Allow-Origin","*")
        self.send_header("Cache-Control","no-store")
        self.end_headers();self.wfile.write(body)
