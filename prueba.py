"""Comprueba qué fondos de fondos.json se encuentran en Yahoo Finance."""
import json, time
import yfinance as yf
SUF = [".F", ".L", ".TO", ".SW", ".PA", ".MI", ".DE", ".SI", ".HK", ".BC", ".AX", ".ST", ""]
def hist(sym):
    try:
        h = yf.Ticker(sym).history(period="2y", auto_adjust=False)
        return h if len(h) else None
    except Exception:
        return None
def buscar(q):
    try:
        return [(x.get("symbol"), x.get("longname") or x.get("shortname"), x.get("quoteType")) for x in yf.Search(q, max_results=6).quotes]
    except Exception as e:
        return [("ERR", str(e)[:80], "")]
ok = 0
for f in json.load(open("fondos.json", encoding="utf-8")):
    c = f["codigo"]; r = buscar(c)
    cand = (["4GLD.DE"] if c == "4GLD" else []) + [x[0] for x in r if x[0] and x[0].startswith(c)] + [c + s for s in SUF]
    done = None
    for sym in dict.fromkeys(cand):
        h = hist(sym)
        if h is not None:
            done = sym; break
        time.sleep(.2)
    if done:
        ok += 1
        try: i = yf.Ticker(done).get_info(); nom = i.get("longName") or i.get("shortName"); cur = i.get("currency")
        except Exception: nom = cur = "?"
        print("OK|", f["nombre"], "|", done, "|", nom, "|", cur, "|", len(h), "|", h.index[0].date(), "|", h.index[-1].date(), "|", round(float(h["Close"].iloc[-1]), 4))
    else:
        print("NO|", f["nombre"], "|", c, "|", r, "|", buscar(f["nombre"])[:4])
    time.sleep(.3)
print("TOTAL", ok)
