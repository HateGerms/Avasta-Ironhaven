"""Lettura delle schede (Davide, 27 dicembre 2026): una lettura sola dalla pagina aperta, salvata per
intero in letture/<turno>.json e confrontata col turno prima. Nessun accesso al gioco."""
import json
from pathlib import Path

from check import ORDINE

RADICE = Path(__file__).resolve().parents[1]
CAMPI = {"nome", "salute", "luogo", "zona", "prima", "seconda", "voci", "scene"}


def pulisci(v):
    return [" ".join(s.split()) for s in v if " ".join(s.split())]


def controlla(letture, precedente=None):
    """Errori che impediscono di usare la lettura; avvisi da guardare a mano."""
    errori, avvisi = [], []
    if set(letture) != set(ORDINE):
        errori.append("Mancano personaggi: " + ", ".join(sorted(set(ORDINE) - set(letture))))
    for n in ORDINE:
        s = letture.get(n)
        if not isinstance(s, dict) or CAMPI - set(s):
            errori.append(f"{n}: lettura incompleta")
            continue
        if not s["nome"] or s["nome"].split()[0] != n:
            errori.append(f"{n}: scheda di un altro personaggio ({s['nome']})")
        if not s["voci"]:
            errori.append(f"{n}: Gear vuoto o non caricato")
        if precedente and n in precedente:
            prima = len(precedente[n].get("voci") or [])
            if prima and len(s["voci"]) < prima / 2:
                errori.append(f"{n}: Gear sceso da {prima} a {len(s['voci'])} voci, rileggere la scheda")
        if not s["scene"]:
            avvisi.append(f"{n}: nessuna scena del turno risolto")
    return errori, avvisi


def differenze(precedente, attuale):
    """Per ciascuno: voci entrate e uscite dal Gear rispetto al turno prima."""
    out = {}
    for n in ORDINE:
        a = set(pulisci((precedente.get(n) or {}).get("voci") or []))
        b = set(pulisci((attuale.get(n) or {}).get("voci") or []))
        if a != b:
            out[n] = {"entrate": sorted(b - a), "uscite": sorted(a - b)}
    return out


def salva(turno, letture):
    f = RADICE / "letture" / f"{turno}.json"
    f.parent.mkdir(exist_ok=True)
    f.write_text(json.dumps(letture, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return f


def carica(turno):
    f = RADICE / "letture" / f"{turno}.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else None


def hh(s):
    """Impronta di un testo, uguale a window.__hh di sito.js (unità UTF-16, moltiplicatore 31, 32 bit)."""
    h = 0
    for ch in s:
        o = ord(ch)
        unita = (0xD800 + ((o - 0x10000) >> 10), 0xDC00 + ((o - 0x10000) & 0x3FF)) if o > 0xFFFF else (o,)
        for u in unita:
            h = (h * 31 + u) & 0xFFFFFFFF
    return h


def impronte(letture, testi_prima=None):
    """Come window.__impronte: [voci, impronta in ordine, impronta ordinata, impronta della prima casella]."""
    out = {}
    for n, s in letture.items():
        hv = [hh(v) for v in pulisci(s.get("voci") or [])]
        prima = (testi_prima or {}).get(n, s.get("prima") or "")
        out[n] = [len(hv), hh(",".join(map(str, hv))), hh(",".join(map(str, sorted(hv)))), hh(prima or "")]
    return out

