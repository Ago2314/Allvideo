"""Testi italiani predefiniti per i modelli cas e controllo dei numeri (niente "NaN")."""
import math

def righe(testo, n, larg):
    """Prime parole del copione, in al massimo n righe di circa larg caratteri."""
    out = [""]
    for w in testo.split():
        t = (out[-1] + " " + w).strip()
        if len(t) <= larg or not out[-1]:
            out[-1] = t
        elif len(out) < n:
            out.append(w)
        else:
            break
    return [r.rstrip(",;:") for r in out if r] or ["Guarda"]

def numero(v, chiave):
    try:
        x = float(str(v).strip().replace(",", ".")) if not isinstance(v, bool) else math.nan
    except ValueError:
        x = math.nan
    if not math.isfinite(x) or x < 0:
        raise RuntimeError(f"{chiave}: serve un numero valido, ricevuto {v!r}")
    return int(x) if x.is_integer() else x

def spec(stile, s, testo):
    s = {k: v for k, v in s.items() if not (k == "lines" and not any(str(x).strip() for x in v))}
    d = {}
    if stile in ("dan-koe", "minimalistic-graphics"): d = {"lines": righe(testo, 2, 28)}
    elif stile == "low-poly": d = {"lines": righe(testo, 2, 24)}
    elif stile == "minecraft": d = {"lines": righe(testo, 1, 15)}
    elif stile == "sims": d = {"lines": righe(testo, 2, 18), "needs": ["Fame", "Svago", "Comfort", "Energia"]}
    elif stile == "anthropic": d = {"title": righe(testo, 1, 15)[0]}
    elif stile == "kurzgesagt": d = {"lines": ["Ci stanno tutti i pianeti", "tra la Terra e la Luna?", "Alla massima distanza, sì."], "tag": "Ci stanno!"}
    elif stile == "roblox": d = {"lines": ["il pavimento", "è", "LAVA"], "oof": "ahi", "board": ["VIETATO", "CORRERE"]}
    elif stile == "ps2": d = {"title": "MISSIONE OK", "sub": "a casa per cena", "prompt": "Premi ✕", "plate": "NONNA"}
    elif stile == "vox": d = {"title": ["Perché si evita", "il Tibet"], "highlight": "Tibet", "label": "media 4.500 m", "region": "TIBET", "from": "EUROPA", "to": "ASIA EST"}
    elif stile == "graph": d = {"label": righe(testo, 1, 24)[0]}
    elif stile == "map-route": d = {"places": ["Porto Nord", "Orto Botanico", "Mercato", "Parco degli Olmi", "Il Canale"]}
    elif stile == "breakdown": d = {"title": "Telefono", "subtitle": "Vista esplosa", "date": "Sabato 1 novembre", "labels": [
        ["Vetro frontale", "temprato · 0,6 mm"], ["Schermo OLED", "6,3 pollici · 120 Hz"], ["Telaio in titanio", "grado 5 · 7,8 mm"],
        ["Scheda madre", "chip 3 nm · 8 GB"], ["Batteria", "3.582 mAh"], ["Vetro posteriore", "opaco · magnetico"]]}
    s = {**d, **s}
    if stile == "map-route":
        for k in ("minutes", "distance"):
            s[k] = numero(s.get(k), k)
        if not str(s.get("destination") or "").strip():
            raise RuntimeError("destination: manca il nome della destinazione")
    if stile == "graph":
        if not isinstance(s.get("values"), list) or len(s["values"]) < 2:
            raise RuntimeError("values: servono almeno 2 numeri")
        s["values"] = [numero(v, "values") for v in s["values"]]
    return s

TRADUZIONI = {
    "map-route": [["'Arrived'", "'Arrivato'"], [" to go`", " mancanti`"], [".replace(/\\.0$/, '')}", ".replace(/\\.0$/, '').replace('.', ',')}"]],
    "kurzgesagt": [[">Earth<", ">Terra<"], ["Moon, 406,700 km away", "Luna, a 406.700 km"], ["km spare", "km liberi"], [">18,600 ", ">18.600 "],
                   ["Mercury, Venus, Mars", "Mercurio, Venere, Marte"], ["tg.textContent = name;", "tg.textContent = {Jupiter:'Giove',Saturn:'Saturno',Uranus:'Urano',Neptune:'Nettuno'}[name];"]],
    "breakdown": [["fillText('3,582 mAh'", "fillText('3.582 mAh'"], ["13.9 Wh  3.88 V", "13,9 Wh  3,88 V"]],
    "ps2": [["fillText('POLICE'", "fillText('POLIZIA'"]],
}
