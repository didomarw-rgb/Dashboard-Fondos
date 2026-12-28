"""Prueba temporal: historia semanal y búsqueda de los fondos que faltan."""
import json, time, base64, zlib
import yfinance as yf
F = json.load(open("fondos.json", encoding="utf-8"))
out = {}
def cerrar(h):
    h = h["Close"].dropna()
    return [[d.date().isoformat(), round(float(v), 4)] for d, v in h.items()]
SY=["0P00000D1D.F","0P0001LLAM.F","0P00000BN2","0P0001OXZL.F","0P0001JDIB","0P0000A7Z3","0P0001FLLE.F","0P0000ZVJH","0P0000ZVG5","EURUSD=X","GBPUSD=X","PO41.MU","PO43.MU"]
vis={}
for q in ["Polar Capital Global Technology R","Polar Capital Global Tech","Polar Capital Global Tech R Inc","Polar Capital Global Tech I","Polar Capital Global Technology I EUR","Polar Capital Global Tech R EUR","Polar Capital Funds","Polar Capital Healthcare Opports R","Polar Capital Healthcare Opports R EUR","Polar Capital Biotech R EUR","Polar Capital Biotech I EUR","MS INVF US Growth A Acc EUR"]:
    try:
        for x in yf.Search(q, max_results=30).quotes: vis[x["symbol"]]=x.get("longname") or x.get("shortname")
    except Exception as e: print("ERRQ",q)
    time.sleep(.3)
print("VIS",vis)
import string
for ch in string.digits+string.ascii_uppercase:
    for b0 in ("0P0000OMT","0P0000ZVJ"):
        for suf in (".F","",".L"): vis.setdefault(b0+ch+suf,"?")
for s,nn in vis.items():
    try:
        g=dict(cerrar(yf.Ticker(s).history(start="2026-08-10",end="2026-09-10",auto_adjust=False)))
        if g: print("CAND|",s,"|",nn,"|",{k:g.get(k) for k in ("2026-08-14","2026-08-21","2026-08-28")})
    except Exception: pass
    time.sleep(.1)
for s in SY+[k for k,v in vis.items() if v and "Polar" in str(v)]:
    try:
        h=yf.Ticker(s).history(period="max",auto_adjust=False)
        if len(h): out[s]={"s":s,"p":[x for x in cerrar(h) if x[0]>="2021-05-01"]}
    except Exception: pass
    time.sleep(.2)
b = base64.b64encode(zlib.compress(json.dumps(out).encode(), 9)).decode()
for i in range(0, len(b), 3000): print("DAT|" + b[i:i+3000])
