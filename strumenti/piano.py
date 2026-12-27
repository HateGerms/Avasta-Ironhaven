"""Piano semplice del giro (Davide, 27 dicembre 2026): testi degli ordini, cose che scadono,
e spunta delle caselle rilette dal sito. Nessun accesso al gioco.

    python3 strumenti/piano.py scadenze 2026-12-27_06            # righe delle attese dovute
    python3 strumenti/piano.py nuovo 2026-12-27_02 testi.json      # crea piani/<turno risolto>.json
    python3 strumenti/piano.py segna piani/X.json Nyx 1           # casella riletta dal sito
"""
import json
import re
import sys
from datetime import datetime, timedelta
from pathlib import Path

from check import ORDINE, TURNI

RADICE = Path(__file__).resolve().parents[1]
ORE = ("02", "06", "10", "14", "18", "22")
SCADE = re.compile(r"\[scade (\d{4}-\d\d-\d\d_(?:02|06|10|14|18|22))\]")
OGNI_GIRO = re.compile(r"\[ogni giro\]")
OGNI_FASE = re.compile(r"\[ogni (" + "|".join(TURNI) + r")\]")
CHIAVE = re.compile(r"\d{4}-\d\d-\d\d_(?:02|06|10|14|18|22)")


def fase(chiave):
    if not CHIAVE.fullmatch(chiave):
        raise ValueError(f"Chiave di turno non valida: {chiave}")
    return TURNI[ORE.index(chiave[-2:])]


def destinazioni(risolto):
    """Turni da scrivere dopo il turno risolto: due dopo la Midnight, uno negli altri casi."""
    fase(risolto)
    t = datetime.strptime(risolto, "%Y-%m-%d_%H")
    passi = (4, 8) if t.hour == 22 else (4,)
    return [(t + timedelta(hours=h)).strftime("%Y-%m-%d_%H") for h in passi]


def righe_attese(testo):
    """Righe delle tabelle di attese.md, quelle con la prima colonna «Cosa»."""
    dentro, viste = False, 0
    for riga in map(str.strip, testo.splitlines()):
        if not riga.startswith("|"):
            dentro = False
            continue
        celle = [c.strip() for c in re.split(r"(?<!\\)\|", riga.strip("|"))]
        if not dentro:
            dentro, viste = celle[0] == "Cosa", 0
            continue
        viste += 1
        if viste > 1 and celle[0]:
            yield riga


def scadenze(dest, testo=None):
    """Righe che chiedono un ordine nei turni di destinazione: ogni giro, la fase, o una scadenza."""
    testo = (RADICE / "attese.md").read_text(encoding="utf-8") if testo is None else testo
    fasi = {fase(d) for d in dest}
    ultima = max(dest)
    return [r for r in righe_attese(testo)
            if OGNI_GIRO.search(r) or set(OGNI_FASE.findall(r)) & fasi
            or any(s <= ultima for s in SCADE.findall(r))]


def nuovo(risolto, testi, note=""):
    """testi = {nome: [prima, seconda o None]}, una voce per ciascuno degli undici."""
    dest = destinazioni(risolto)
    if set(testi) != set(ORDINE):
        raise ValueError("Servono i testi di tutti gli undici")
    for n, t in testi.items():
        if not isinstance(t, list) or len(t) != len(dest) or not all(x is None or isinstance(x, str) for x in t):
            raise ValueError(f"{n}: una voce per casella, {len(dest)} in tutto")
    return dict(turno=risolto, destinazioni=dest, testi=testi, note=note, riletti={n: [] for n in ORDINE})


def segna(p, nome, casella, letto):
    """Spunta una casella solo se il testo riletto dal sito è identico a quello del piano."""
    atteso = p["testi"][nome][casella - 1]
    if letto != atteso:
        raise ValueError(f"{nome} casella {casella}: testo sul sito diverso dal piano")
    if casella not in p["riletti"][nome]:
        p["riletti"][nome].append(casella)
    return p


def completo(p):
    return all(sorted(p["riletti"][n]) == [i + 1 for i, t in enumerate(p["testi"][n]) if t]
               for n in ORDINE)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["scadenze"]:
        for r in scadenze(a[1:] or []):
            print(r[:300])
    elif a[:1] == ["nuovo"]:
        p = nuovo(a[1], json.loads(Path(a[2]).read_text(encoding="utf-8")))
        uscita = RADICE / "piani" / f"{a[1]}.json"
        uscita.write_text(json.dumps(p, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(uscita)
    elif a[:1] == ["segna"]:
        f = Path(a[1]); p = json.loads(f.read_text(encoding="utf-8"))
        segna(p, a[2], int(a[3]), p["testi"][a[2]][int(a[3]) - 1])
        f.write_text(json.dumps(p, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print("completo" if completo(p) else "in corso")
    else:
        print(__doc__)
