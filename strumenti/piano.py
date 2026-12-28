"""Piano semplice del giro (Davide, 27 dicembre 2026): testi degli ordini, cose che scadono,
e spunta delle caselle rilette dal sito. Nessun accesso al gioco.

    python3 strumenti/piano.py scadenze 2026-12-27_06             # righe delle attese dovute
    python3 strumenti/piano.py nuovo 2026-12-27_02 testi.json       # crea piani/<turno risolto>.json
    python3 strumenti/piano.py segna-tutti piani/X.json impronte.json   # ciò che dà window.__serverImpronte() nella pagina
    python3 strumenti/piano.py segna piani/X.json Nyx 1 IMPRONTA LUNGHEZZA
    python3 strumenti/piano.py manca piani/X.json                  # che cosa manca per chiudere il piano

Una casella si spunta solo con ciò che il sito restituisce: il testo riletto o la sua impronta, mai col testo
del piano confrontato con sé stesso. La spunta vale per quel testo: se il testo cambia, la casella torna da rileggere.
"""
import json
import re
import sys
from datetime import datetime, timedelta
from pathlib import Path

from check import ORDINE, TURNI
from gear import impronta_testo as impronta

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


def per_il_terminale(riga, n=200):
    """Si accorcia solo la prima cella, che racconta la storia. Ciò che un programma vi scrive da sé (fra <!--x-->
    e <!--/x-->) e le altre celle, con chi, quando e che cosa fare, escono intere."""
    celle = [c.strip() for c in re.split(r"(?<!\\)\|", riga.strip().strip("|"))]
    testa = celle[0]
    if len(testa) > n and not (SCADE.search(testa) or OGNI_GIRO.search(testa) or OGNI_FASE.search(testa)):
        da_solo = " ".join(m.group(2).strip() for m in re.finditer(r"<!--(\w+)-->(.*?)<!--/\1-->", testa, re.S))
        testa = testa[:n].rstrip() + " […]" + (" " + da_solo if da_solo else "")
    return " | ".join([testa] + celle[1:])


def scadenze(dest, testo=None):
    """Righe che chiedono un ordine nei turni di destinazione: ogni giro, la fase, o una scadenza."""
    testo = (RADICE / "attese.md").read_text(encoding="utf-8") if testo is None else testo
    fasi = {fase(d) for d in dest}
    ultima = max(dest)
    return [r for r in righe_attese(testo)
            if OGNI_GIRO.search(r) or set(OGNI_FASE.findall(r)) & fasi
            or any(s <= ultima for s in SCADE.findall(r))]


def nuovo(risolto, testi, note=""):
    """testi = {nome: [prima, seconda o None]}, una voce per ciascuno degli undici. La prima casella c'è sempre."""
    dest = destinazioni(risolto)
    if set(testi) != set(ORDINE):
        raise ValueError("Servono i testi di tutti gli undici")
    for n, t in testi.items():
        if not isinstance(t, list) or len(t) != len(dest) or not all(x is None or isinstance(x, str) for x in t):
            raise ValueError(f"{n}: una voce per casella, {len(dest)} in tutto")
        if not (t[0] or "").strip():
            raise ValueError(f"{n}: manca l'ordine della prima casella")
    return dict(turno=risolto, destinazioni=dest, testi=testi, note=note, riletti={n: [] for n in ORDINE},
                verificati={n: {} for n in ORDINE})


def segna(p, nome, casella, letto=None, impronta_letta=None):
    """Spunta una casella solo se ciò che il sito restituisce è il testo del piano: il testo riletto, oppure la sua
    impronta [impronta, lunghezza] calcolata nella pagina. La spunta resta legata a quel testo."""
    atteso = p["testi"][nome][casella - 1]
    if not atteso:
        raise ValueError(f"{nome} casella {casella}: nel piano non c'è testo")
    if (letto is None) == (impronta_letta is None):
        raise ValueError("Serve il testo riletto dal sito oppure la sua impronta, uno dei due")
    if letto != atteso if letto is not None else list(impronta_letta) != impronta(atteso):
        raise ValueError(f"{nome} casella {casella}: testo sul sito diverso dal piano")
    if casella not in p["riletti"][nome]:
        p["riletti"][nome].append(casella)
    if "verificati" in p:
        p["verificati"].setdefault(nome, {})[str(casella)] = impronta(atteso)
    return p


def segna_tutti(p, lette, dopo=None):
    """Spunta le caselle con le impronte rilette dal server: lette = {nome: [prima, seconda]}, ognuna [impronta,
    lunghezza] o None. La prima casella del sito è il primo turno del piano dopo `dopo` (di solito tutti). Rende ciò
    che non torna; le caselle giuste restano spuntate."""
    future = [i for i, d in enumerate(p["destinazioni"], 1) if d > (dopo or p["turno"])]
    guai = []
    for n in ORDINE:
        sul_sito = lette.get(n) or []
        for posto, i in enumerate(future):
            t = p["testi"][n][i - 1]
            letta = sul_sito[posto] if posto < len(sul_sito) else None
            if not t:
                if letta is not None:
                    guai.append(f"{n} casella {i}: sul sito c'è un testo che nel piano non c'è")
                continue
            if letta is None:
                guai.append(f"{n} casella {i}: sul sito è vuota")
            elif list(letta) != impronta(t):
                guai.append(f"{n} casella {i}: sul sito c'è un altro testo ({letta[1]} caratteri, nel piano {impronta(t)[1]})")
            else:
                segna(p, n, i, impronta_letta=letta)
    return guai


def correggi(p, nome, casella, testo, perche, ora):
    """Cambia un ordine già nel piano: il testo di prima resta in `correzioni` e la casella torna da rileggere."""
    prima = p["testi"][nome][casella - 1]
    if not (testo or "").strip() or testo == prima:
        raise ValueError(f"{nome} casella {casella}: serve un testo nuovo")
    p.setdefault("correzioni", []).append(dict(ora=ora, chi=[nome], perche=perche, prima={nome: prima}))
    p["testi"][nome][casella - 1] = testo
    if casella in p["riletti"][nome]:
        p["riletti"][nome].remove(casella)
    p.get("verificati", {}).get(nome, {}).pop(str(casella), None)
    return p


def manca(p):
    """Che cosa manca per chiudere il piano, in parole. Lista vuota: ogni ordine è sul sito, riletto."""
    fuori, verificati = [], p.get("verificati")
    for n in ORDINE:
        testi, riletti = p["testi"][n], p["riletti"].get(n, [])
        if not (testi and (testi[0] or "").strip()):
            fuori.append(f"{n}: manca l'ordine della prima casella")
        for i, t in enumerate(testi, 1):
            if not t:
                if i in riletti:
                    fuori.append(f"{n} casella {i}: spuntata ma senza testo")
            elif i not in riletti:
                fuori.append(f"{n} casella {i}: da rileggere dal sito")
            elif verificati is not None and verificati.get(n, {}).get(str(i)) != impronta(t):
                fuori.append(f"{n} casella {i}: il testo è cambiato dopo la rilettura")
    return fuori


def completo(p):
    return not manca(p)


def _json(argomento):
    """Un file, oppure il JSON stesso; anche scritto due volte, come lo rende lo strumento del browser."""
    v = Path(argomento).read_text(encoding="utf-8") if not argomento.lstrip().startswith(("{", '"')) else argomento
    while isinstance(v, str):
        v = json.loads(v)
    return v


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["scadenze"]:
        for r in scadenze(a[1:] or []):
            print(per_il_terminale(r))
    elif a[:1] == ["nuovo"]:
        p = nuovo(a[1], json.loads(Path(a[2]).read_text(encoding="utf-8")))
        uscita = RADICE / "piani" / f"{a[1]}.json"
        uscita.write_text(json.dumps(p, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(uscita)
    elif a[:1] in (["segna"], ["segna-tutti"], ["manca"]):
        f = Path(a[1]); p = json.loads(f.read_text(encoding="utf-8"))
        guai = []
        if a[0] == "segna":
            if len(a) != 6:
                sys.exit("segna vuole impronta e lunghezza della casella riletta dal sito: piano.py segna FILE NOME CASELLA IMPRONTA LUNGHEZZA")
            segna(p, a[2], int(a[3]), impronta_letta=[int(a[4]), int(a[5])])
        elif a[0] == "segna-tutti":
            guai = segna_tutti(p, _json(a[2]), a[a.index("--dopo") + 1] if "--dopo" in a else None)
        if a[0] != "manca":
            f.write_text(json.dumps(p, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        resto = manca(p)
        print("\n".join(guai + [x for x in resto if x not in guai]) or "completo")
        sys.exit(1 if guai or resto else 0)
    else:
        print(__doc__)
