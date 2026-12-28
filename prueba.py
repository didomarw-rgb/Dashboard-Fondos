"""Prueba temporal: historia semanal y búsqueda de los fondos que faltan."""
import json, time, base64, zlib
import yfinance as yf
F = json.load(open("fondos.json", encoding="utf-8"))
out = {}
def cerrar(h):
    h = h["Close"].dropna()
    return [[d.date().isoformat(), round(float(v), 4)] for d, v in h.items()]
for f in F:
    c = f["codigo"]
    for s in ([c + ".F", c + ".L", c] if c != "4GLD" else ["4GLD.DE"]):
        try:
            t = yf.Ticker(s); h = t.history(period="max", start=None, auto_adjust=False)
            if len(h):
                d = t.dividends
                out[c] = {"s": s, "p": [x for x in cerrar(h) if x[0] >= "2021-05-01"], "div": [[a.date().isoformat(), float(b)] for a, b in d.items()][-8:]}
                break
        except Exception as e:
            pass
        time.sleep(.2)
print("NUM", len(out))
Q = ["Polar Capital Global Technology", "Polar Capital Healthcare Opportunities", "Polar Capital Healthcare Opps", "Polar Capital Biotechnology", "Polar Capital Biotech", "Morgan Stanley US Growth", "MS INVF US Growth", "MS INVF US Growth A", "Rural Tecnologico Renta Variable", "Rural Tecnologico RV", "ES0175738030", "IE00B42N9S52", "IE00B4468526", "IE00B433M743", "IE00B42Z4531", "IE00B3XLHR60", "LU0073232471", "LU0266117414"]
vis = {}
for q in Q:
    try:
        for x in yf.Search(q, max_results=20).quotes: vis[x["symbol"]] = x.get("longname") or x.get("shortname")
    except Exception as e: print("ERRQ", q, str(e)[:80])
    time.sleep(.3)
for s in ["IE00B42N9S52.SG","IE00B4468526.SG","IE00B433M743.SG","ES0175738030.SG","0P00000SGC.F","0P0000OMTD.F","0P0000OMT9.F"]: vis.setdefault(s, "?")
for s, n in vis.items():
    try:
        h = yf.Ticker(s).history(start="2026-08-20", auto_adjust=False)
        g = {a: b for a, b in cerrar(h)}
        print("CAND|", s, "|", n, "|", {k: g.get(k) for k in ("2026-08-21","2026-08-28","2026-09-03","2026-09-04")}, "|", list(g.items())[-1:] )
    except Exception as e: print("CAND|", s, "|", n, "| ERR")
    time.sleep(.2)
b = base64.b64encode(zlib.compress(json.dumps(out).encode(), 9)).decode()
for i in range(0, len(b), 3000): print("DAT|" + b[i:i+3000])
