"""Piano semplice del giro (Davide, 27 dicembre 2026): testi degli ordini, cose che scadono,
e spunta delle caselle rilette dal sito. Nessun accesso al gioco.

    python3 strumenti/piano.py scadenze 2026-12-27_06             # righe delle attese dovute
    python3 strumenti/piano.py nuovo 2026-12-27_02 testi.json       # crea piani/<turno risolto>.json
    python3 strumenti/piano.py segna-tutti piani/X.json impronte.json [--dopo TURNO]   # ciò che dà window.__serverImpronte()
    python3 strumenti/piano.py segna piani/X.json Nyx 1 IMPRONTA LUNGHEZZA
    python3 strumenti/piano.py manca piani/X.json [--dopo TURNO]   # che cosa manca per chiudere il piano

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
    """Righe che chiedono un ordine o una verifica nel giro che scrive i turni di destinazione: ogni giro, la fase,
    una scadenza arrivata, oppure una riga che nomina questo giro («al giro delle 22:35») o uno dei suoi turni
    («Midnight del 28», «Pre-dawn del 29»), anche se la sua scadenza è più avanti."""
    testo = (RADICE / "attese.md").read_text(encoding="utf-8") if testo is None else testo
    fasi = {fase(d) for d in dest}
    ultima = max(dest)
    risolto = (datetime.strptime(min(dest), "%Y-%m-%d_%H") - timedelta(hours=4)).strftime("%Y-%m-%d_%H")
    nomi = [f"{fase(x)} del {int(x[8:10])}" for x in [risolto, *dest]] + [f"giro delle {risolto[-2:]}:35"]
    return [r for r in righe_attese(testo)
            if OGNI_GIRO.search(r) or set(OGNI_FASE.findall(r)) & fasi
            or any(s <= ultima for s in SCADE.findall(r))
            or any(re.search(re.escape(n) + r"(?!\d)", r, re.I) for n in nomi)]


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


def salva_nuovo(risolto, testi, sostituisci=False, radice=None):
    """Scrive piani/<turno risolto>.json. Un piano già salvato porta le sue spunte e `in_breve`: non si sovrascrive,
    e un giro interrotto riparte da lì."""
    uscita = Path(radice or RADICE) / "piani" / f"{risolto}.json"
    if uscita.exists() and not sostituisci:
        raise FileExistsError(f"{uscita} esiste già, con le sue spunte: un giro interrotto riparte da lì. Per rifarlo da capo: --sostituisci")
    uscita.write_text(json.dumps(nuovo(risolto, testi), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return uscita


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
    p.setdefault("verificati", {}).setdefault(nome, {})[str(casella)] = impronta(atteso)
    return p


def togli_spunta(p, nome, casella):
    """Una spunta smentita o superata non vale più."""
    if casella in p["riletti"].get(nome, []):
        p["riletti"][nome].remove(casella)
    p.get("verificati", {}).get(nome, {}).pop(str(casella), None)


def segna_tutti(p, lette, dopo=None):
    """Spunta le caselle con le impronte rilette dal server: lette = {nome: [prima, seconda]}, ognuna [impronta,
    lunghezza] o None. La prima casella del sito è il primo turno del piano dopo `dopo` (di solito tutti; al giro del
    Pre-dawn, `dopo` è il Pre-dawn e la prima casella del sito è il Morning). Rende ciò che non torna: una casella
    che il server smentisce perde la spunta che aveva; le caselle giuste restano spuntate."""
    if dopo is not None and not (CHIAVE.fullmatch(dopo) and dopo >= p["turno"]):
        raise ValueError(f"--dopo vuole un turno da {p['turno']} in poi, non «{dopo}»")
    future = [i for i, d in enumerate(p["destinazioni"], 1) if d > (dopo or p["turno"])]
    if not future:
        raise ValueError(f"Nessuna casella di questo piano viene dopo {dopo}: i suoi turni sono {', '.join(p['destinazioni'])}")
    guai = []
    for n in ORDINE:
        sul_sito = list(lette.get(n) or [])
        if n not in lette:
            guai.append(f"{n}: il server non l'ha riletto")
        for posto, i in enumerate(future):
            t = p["testi"][n][i - 1]
            letta = sul_sito[posto] if posto < len(sul_sito) else None
            if not t:
                if letta is not None:
                    guai.append(f"{n} casella {i}: sul sito c'è un testo che nel piano non c'è")
                continue
            if letta is not None and list(letta) == impronta(t):
                segna(p, n, i, impronta_letta=letta)
                continue
            togli_spunta(p, n, i)
            guai.append(f"{n} casella {i}: sul sito è vuota" if letta is None else
                        f"{n} casella {i}: sul sito c'è un altro testo ({letta[1]} caratteri, nel piano {impronta(t)[1]})")
        if any(x is not None for x in sul_sito[len(future):]):
            guai.append(f"{n}: sul sito c'è una casella in più, che questo piano non prevede")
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


def manca(p, dopo=None):
    """Che cosa manca per chiudere il piano, in parole. Lista vuota: ogni ordine è sul sito, riletto dal server.
    Ogni turno del piano vuole il suo ordine, il Morning scritto alla Midnight compreso. Con `dopo`, i turni già
    girati non si guardano più: sul sito non si possono rileggere."""
    fuori, verificati = [], p.get("verificati") or {}
    for n in ORDINE:
        testi, riletti = p["testi"][n], p["riletti"].get(n, [])
        for i, d in enumerate(p["destinazioni"], 1):
            if dopo is not None and d <= dopo:
                continue
            t = testi[i - 1] if i <= len(testi) else None
            presa = verificati.get(n, {}).get(str(i))
            if not (t or "").strip():
                fuori.append(f"{n}: manca l'ordine della casella {i} ({fase(d)})")
            elif i not in riletti:
                fuori.append(f"{n} casella {i}: da rileggere dal sito")
            elif presa is not None and presa != impronta(t):
                fuori.append(f"{n} casella {i}: il testo è cambiato dopo la rilettura")
    return fuori


def completo(p, dopo=None):
    return not manca(p, dopo)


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
        try:
            print(salva_nuovo(a[1], json.loads(Path(a[2]).read_text(encoding="utf-8")), "--sostituisci" in a))
        except FileExistsError as errore:
            sys.exit(str(errore))
    elif a[:1] in (["segna"], ["segna-tutti"], ["manca"]):
        f = Path(a[1]); p = json.loads(f.read_text(encoding="utf-8"))
        guai, dopo = [], a[a.index("--dopo") + 1] if "--dopo" in a else None
        if a[0] == "segna":
            if len(a) != 6:
                sys.exit("segna vuole impronta e lunghezza della casella riletta dal sito: piano.py segna FILE NOME CASELLA IMPRONTA LUNGHEZZA")
            segna(p, a[2], int(a[3]), impronta_letta=[int(a[4]), int(a[5])])
        elif a[0] == "segna-tutti":
            try:
                guai = segna_tutti(p, _json(a[2]), dopo)
            except ValueError as errore:
                sys.exit(str(errore))
        if a[0] != "manca":
            f.write_text(json.dumps(p, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        resto = manca(p, dopo)
        print("\n".join(guai + [x for x in resto if x not in guai]) or "completo")
        sys.exit(1 if guai or resto else 0)
    else:
        print(__doc__)
