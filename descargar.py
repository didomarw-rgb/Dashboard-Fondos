#!/usr/bin/env python3
"""
Descarga los valores liquidativos de fondos.json y los guarda en valores.json.
Un valor por semana: el último publicado, con fecha del domingo en que empieza
la semana (igual que los archivos semanales de Investing).

fondos.json: "yahoo"  = símbolo en Yahoo Finance
             "divisa" = par con el que se divide (clases en dólares pasadas a euros)
             "factor" = multiplicador fijo (otra clase del mismo fondo)
"""
import datetime as dt, json, os, sys, time

DESDE = "2021-05-10"
SALTO = 0.25      # un cambio mayor en un día se trata como error de la fuente
MIN_OK = 0.6      # si se descargan menos fondos, se avisa con un fallo


def domingo(fecha):
    d = dt.date.fromisoformat(fecha)
    return (d - dt.timedelta(days=(d.weekday() + 1) % 7)).isoformat()


def limpiar(serie):
    """Quita valores imposibles: picos sueltos y un último dato que salta demasiado."""
    serie = [(d, v) for d, v in serie if v and v > 0 and v == v]
    fuera, ok = [], []
    for i, (d, v) in enumerate(serie):
        ant = ok[-1][1] if ok else None
        sig = serie[i + 1][1] if i + 1 < len(serie) else None
        if ant and abs(v / ant - 1) > SALTO and (sig is None or abs(sig / v - 1) > SALTO):
            fuera.append((d, v)); continue
        ok.append((d, v))
    return ok, fuera


def convertir(serie, f, cambio):
    if f.get("factor"):
        serie = [(d, v * f["factor"]) for d, v in serie]
    if f.get("divisa"):
        fechas = sorted(cambio); res = []; j = 0; ult = None
        for d, v in serie:
            while j < len(fechas) and fechas[j] <= d:
                ult = cambio[fechas[j]]; j += 1
            if ult:
                res.append((d, v / ult))
        serie = res
    return serie


def semanal(serie):
    sem = {}
    for d, v in serie:
        sem[domingo(d)] = round(v, 4)
    return sem


def bajar(simbolo, intentos=3):
    import yfinance as yf
    for n in range(intentos):
        try:
            h = yf.Ticker(simbolo).history(start=DESDE, auto_adjust=False)["Close"].dropna()
            if len(h):
                return [(i.date().isoformat(), float(v)) for i, v in h.items()]
        except Exception as e:
            print(f"  ! {simbolo}: {type(e).__name__}")
        time.sleep(2 * (n + 1))
    return []


def main():
    fondos = json.load(open("fondos.json", encoding="utf-8"))
    previo = json.load(open("valores.json", encoding="utf-8"))["fondos"] if os.path.exists("valores.json") else {}
    cambios = {p: dict(bajar(p)) for p in {f["divisa"] for f in fondos if f.get("divisa")}}
    salida, bien = {}, 0
    for f in fondos:
        c, viejo = f["codigo"], previo.get(f["codigo"])
        serie, fuera = limpiar(convertir(bajar(f["yahoo"]), f, cambios.get(f.get("divisa"), {})))
        for d, v in fuera:
            print(f"  [DESCARTADO] {f['nombre']} {d}: {v:.4f}")
        if serie:
            bien += 1
            sem = dict(viejo["semanas"]) if viejo else {}
            sem.update(semanal(serie))
            salida[c] = {"nombre": f["nombre"], "ultimo": serie[-1][0], "semanas": sorted(sem.items())}
            if f.get("aprox"):
                salida[c]["aprox"] = True
        elif viejo:
            print(f"  [SIN DATOS HOY] {f['nombre']}: conservo lo anterior ({viejo['ultimo']})")
            salida[c] = viejo
        else:
            print(f"  [FALTA] {f['nombre']}")
        time.sleep(.3)
    json.dump({"generado": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "fondos": salida},
              open("valores.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print(f"{bien} de {len(fondos)} fondos descargados.")
    if bien < len(fondos) * MIN_OK:
        sys.exit("Demasiados fondos sin descargar: revisa la fuente.")


if __name__ == "__main__":
    main()
