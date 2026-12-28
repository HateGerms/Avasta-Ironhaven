"""Piano semplice del giro (Davide, 27 dicembre 2026): testi degli ordini, cose che scadono,
e spunta delle caselle rilette dal sito. Nessun accesso al gioco.

    python3 strumenti/piano.py scadenze 2026-12-27_06             # righe delle attese dovute: da verificare, da ordinare, scadute
    python3 strumenti/piano.py nuovo 2026-12-27_02 testi.json       # crea piani/<turno risolto>.json, con le righe in italiano
    python3 strumenti/piano.py breve piani/X.json righe.json        # mette o cambia le righe in italiano
    python3 strumenti/piano.py correggi piani/X.json Nyx 1 testo.txt "perché" "riga in italiano"
    python3 strumenti/piano.py segna-tutti piani/X.json impronte.json [--dopo TURNO] [--in-piu Nyx,Iris]   # ciò che dà window.__serverImpronte()
    python3 strumenti/piano.py segna piani/X.json Nyx 1 IMPRONTA LUNGHEZZA [SECONDA IMPRONTA]
    python3 strumenti/piano.py manca piani/X.json [--dopo TURNO]   # che cosa manca per chiudere il piano

testi.json è {nome: [prima, seconda]} oppure {"testi": {...}, "in_breve": {nome: [riga, riga]}}.
Una casella si spunta solo con ciò che il sito restituisce: il testo riletto o la sua impronta, mai col testo
del piano confrontato con sé stesso. La spunta vale per quel testo: se il testo cambia, la casella torna da rileggere.
Ciò che l'ultima rilettura del server ha trovato fuori posto resta scritto nel piano, in `aperti`, finché una
rilettura nuova non lo trova a posto.
"""
import json
import re
import sys
from datetime import datetime, timedelta
from pathlib import Path

from check import ORDINE, TURNI
from gear import impronta_testo as impronta, stessa

RADICE = Path(__file__).resolve().parents[1]
ORE = ("02", "06", "10", "14", "18", "22")
SCADE = re.compile(r"\[scade (\d{4}-\d\d-\d\d_(?:02|06|10|14|18|22))\]")
OGNI_GIRO = re.compile(r"\[ogni giro\]")
OGNI_FASE = re.compile(r"\[ogni (" + "|".join(TURNI) + r")\]")
CHIAVE = re.compile(r"\d{4}-\d\d-\d\d_(?:02|06|10|14|18|22)")
NUOVI_DA = "2026-12-28_22"  # da questo piano in poi ogni spunta porta l'impronta del testo riletto dal server


def storico(p):
    """Un piano di prima delle impronte (fino all'Evening del 28 dicembre 2026): le sue spunte valgono come sono.
    In un piano nuovo una spunta senza la sua impronta non vale, e la casella torna da rileggere."""
    return p["turno"] < NUOVI_DA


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


def perche(riga, dest):
    """Perché una riga delle attese tocca al giro che scrive i turni `dest`. Rende tre liste di motivi:
    verifiche, se l'ultima cella (il da farsi) nomina il turno appena risolto o questo giro («Midnight del 28»,
    «al giro delle 22:35»): prima si legge la cronaca, e ciò che è riuscito si chiude, non si ordina di nuovo;
    ordini, se la riga vale a ogni giro o a questa fase, o se il da farsi nomina un turno da scrivere adesso;
    scadute, se la sua scadenza è arrivata. I nomi dei turni si cercano solo nel da farsi: nelle altre celle sono storia."""
    fasi, ultima = {fase(d) for d in dest}, max(dest)
    risolto = (datetime.strptime(min(dest), "%Y-%m-%d_%H") - timedelta(hours=4)).strftime("%Y-%m-%d_%H")
    da_farsi = re.split(r"(?<!\\)\|", riga.strip().strip("|"))[-1]
    nome = lambda x: f"{fase(x)} del {int(x[8:10])}"
    c_e = lambda n: re.search(re.escape(n) + r"(?!\d)", da_farsi, re.I)
    verifiche = [n for n in (nome(risolto), f"giro delle {risolto[-2:]}:35") if c_e(n)]
    ordini = (["ogni giro"] if OGNI_GIRO.search(riga) else []) + [f"ogni {f}" for f in OGNI_FASE.findall(riga) if f in fasi]
    ordini += [n for n in map(nome, dest) if c_e(n)]
    scadute = [f"scade {x}" for x in SCADE.findall(riga) if x <= ultima]
    return verifiche, ordini, scadute


def scadenze(dest, testo=None):
    """Righe che toccano al giro che scrive i turni di destinazione, nell'ordine del file: vedi perche()."""
    testo = (RADICE / "attese.md").read_text(encoding="utf-8") if testo is None else testo
    return [r for r in righe_attese(testo) if any(perche(r, dest))]


GRUPPI = (("VERIFICARE nella cronaca del turno risolto, prima di ordinare. Ciò che è riuscito si chiude o si aggiorna: non si ordina di nuovo.", lambda v, o, x: v),
          ("ORDINARE in questo giro, dentro un lavoro che produce.", lambda v, o, x: o and not v),
          ("SCADUTE: si fa ciò che dice la riga, oppure la si chiude se è già fatto.", lambda v, o, x: x and not v and not o))


def dovute(dest, testo=None):
    """Le stesse righe divise per che cosa chiedono: [(titolo, [(motivi, riga)])]. Ogni riga sta in un gruppo solo,
    il primo che la riguarda, e porta tutti i suoi motivi."""
    righe = [(perche(r, dest), r) for r in scadenze(dest, testo)]
    return [(titolo, [(v + o + x, r) for (v, o, x), r in righe if sua(v, o, x)]) for titolo, sua in GRUPPI]


def nuovo(risolto, testi, note="", brevi=None):
    """testi = {nome: [prima, seconda o None]}, una voce per ciascuno degli undici. La prima casella c'è sempre.
    brevi = {nome: [riga, riga]}: le righe in italiano per Davide, una per ogni casella che ha un ordine."""
    dest = destinazioni(risolto)
    if set(testi) != set(ORDINE):
        raise ValueError("Servono i testi di tutti gli undici")
    for n, t in testi.items():
        if not isinstance(t, list) or len(t) != len(dest) or not all(x is None or isinstance(x, str) for x in t):
            raise ValueError(f"{n}: una voce per casella, {len(dest)} in tutto")
        if not (t[0] or "").strip():
            raise ValueError(f"{n}: manca l'ordine della prima casella")
    p = dict(turno=risolto, destinazioni=dest, testi=testi, note=note, riletti={n: [] for n in ORDINE},
             verificati={n: {} for n in ORDINE})
    return metti_brevi(p, brevi) if brevi is not None else p


def _breve(p, nome, casella, riga):
    """La riga in italiano di una casella, legata al testo di cui parla: se il testo cambia, la riga non vale più."""
    righe = p.setdefault("in_breve", {}).setdefault(nome, [])
    di = p.setdefault("breve_di", {}).setdefault(nome, [])
    for lista, vuoto in ((righe, ""), (di, None)):
        lista += [vuoto] * (casella - len(lista))
    riga = " ".join((riga or "").split())
    righe[casella - 1], di[casella - 1] = riga, impronta(p["testi"][nome][casella - 1]) if riga else None


def metti_brevi(p, brevi):
    """Mette le righe in italiano: brevi = {nome: [riga, riga]}. Ogni casella che ha un ordine vuole la sua."""
    if not isinstance(brevi, dict) or set(brevi) - set(ORDINE):
        raise ValueError("Le righe in italiano sono {nome: [riga, riga]}, coi nomi degli undici")
    for n, righe in brevi.items():
        if not isinstance(righe, list) or len(righe) > len(p["destinazioni"]):
            raise ValueError(f"{n}: le righe in italiano sono una per casella, al massimo {len(p['destinazioni'])}")
        for i, riga in enumerate(righe, 1):
            if (riga or "").strip() and not p["testi"][n][i - 1]:
                raise ValueError(f"{n} casella {i}: c'è la riga in italiano ma non l'ordine")
            if p["testi"][n][i - 1]:
                _breve(p, n, i, riga)
    return p


def brevi_mancanti(p, dopo=None):
    """Le righe in italiano che mancano o che parlano di un testo di prima, per le caselle che devono ancora girare."""
    fuori = []
    for n in ORDINE:
        righe, di = (p.get("in_breve") or {}).get(n) or [], (p.get("breve_di") or {}).get(n) or []
        for i in _future(p, dopo):
            t = p["testi"][n][i - 1] if i <= len(p["testi"][n]) else None
            if not t:
                continue
            if not (righe[i - 1] if i <= len(righe) else "").strip():
                fuori.append(f"{n} casella {i}: manca la riga in italiano")
            elif i <= len(di) and di[i - 1] is not None and not stessa(di[i - 1], impronta(t)):
                fuori.append(f"{n} casella {i}: la riga in italiano parla del testo di prima")
    return fuori


def salva_nuovo(risolto, testi, sostituisci=False, radice=None, brevi=None):
    """Scrive piani/<turno risolto>.json. Un piano già salvato porta le sue spunte e `in_breve`: non si sovrascrive,
    e un giro interrotto riparte da lì."""
    uscita = Path(radice or RADICE) / "piani" / f"{risolto}.json"
    if uscita.exists() and not sostituisci:
        raise FileExistsError(f"{uscita} esiste già, con le sue spunte: un giro interrotto riparte da lì. Per rifarlo da capo: --sostituisci")
    uscita.write_text(json.dumps(nuovo(risolto, testi, brevi=brevi), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return uscita


def _future(p, dopo=None):
    """Le caselle del piano che devono ancora girare: tutte, oppure quelle dopo `dopo`, il turno appena risolto.
    Un `dopo` che non è un turno, che viene prima del piano o dopo il quale il piano non ha più niente è un errore:
    di un piano così non si può dire che è completo."""
    if dopo is not None and not (isinstance(dopo, str) and CHIAVE.fullmatch(dopo) and dopo >= p["turno"]):
        raise ValueError(f"--dopo vuole un turno da {p['turno']} in poi, non «{dopo}»")
    future = [i for i, d in enumerate(p["destinazioni"], 1) if d > (dopo or p["turno"])]
    if not future:
        raise ValueError(f"Nessuna casella di questo piano viene dopo {dopo}: i suoi turni sono {', '.join(p['destinazioni'])}")
    return future


def segna(p, nome, casella, letto=None, impronta_letta=None):
    """Spunta una casella solo se ciò che il sito restituisce è il testo del piano: il testo riletto, oppure la sua
    impronta [impronta, lunghezza] calcolata nella pagina. La spunta resta legata a quel testo."""
    atteso = p["testi"][nome][casella - 1]
    if not atteso:
        raise ValueError(f"{nome} casella {casella}: nel piano non c'è testo")
    if (letto is None) == (impronta_letta is None):
        raise ValueError("Serve il testo riletto dal sito oppure la sua impronta, uno dei due")
    if letto != atteso if letto is not None else not stessa(impronta_letta, impronta(atteso)):
        togli_spunta(p, nome, casella)  # ciò che il sito smentisce non resta spuntato, nemmeno se lo era
        raise ValueError(f"{nome} casella {casella}: testo sul sito diverso dal piano, la casella torna da rileggere")
    if casella not in p["riletti"][nome]:
        p["riletti"][nome].append(casella)
    p.setdefault("verificati", {}).setdefault(nome, {})[str(casella)] = impronta(atteso)
    return p


def togli_spunta(p, nome, casella):
    """Una spunta smentita o superata non vale più."""
    if casella in p["riletti"].get(nome, []):
        p["riletti"][nome].remove(casella)
    (p.get("verificati") or {}).get(nome, {}).pop(str(casella), None)


def segna_tutti(p, lette, dopo=None, in_piu=()):
    """Spunta le caselle con le impronte rilette dal server: lette = {nome: [prima, seconda]}, ognuna un'impronta
    o None. La prima casella del sito è il primo turno del piano dopo `dopo` (di solito tutti; al giro del
    Pre-dawn, `dopo` è il Pre-dawn e la prima casella del sito è il Morning). Rende ciò che non torna: una casella
    che il server smentisce perde la spunta che aveva; le caselle giuste restano spuntate. Ciò che non è una
    casella da rispuntare (un personaggio non riletto, un testo che il piano non ha, una casella in più) resta in
    `aperti` e il piano non è completo finché una rilettura non lo trova a posto. `in_piu`: i personaggi la cui
    casella in più è voluta, scritta a mano da Davide; vale per quel testo."""
    future = _future(p, dopo)
    if not isinstance(lette, dict):
        raise ValueError("Le caselle rilette sono {nome: [prima, seconda]}, come le dà window.__serverImpronte()")
    guai, aperti, tenute = [], [], p.setdefault("in_piu", {})
    for n in ORDINE:
        if not isinstance(lette.get(n), (list, tuple)):
            aperti.append(f"{n}: il server non l'ha riletto")  # le sue spunte restano com'erano
            continue
        sul_sito = list(lette[n])
        for posto, i in enumerate(future):
            t = p["testi"][n][i - 1]
            letta = sul_sito[posto] if posto < len(sul_sito) else None
            if not t:
                if letta is not None:
                    aperti.append(f"{n} casella {i}: sul sito c'è un testo che nel piano non c'è")
                continue
            if letta is not None and stessa(letta, impronta(t)):
                segna(p, n, i, impronta_letta=letta)
                continue
            togli_spunta(p, n, i)
            guai.append(f"{n} casella {i}: sul sito è vuota" if letta is None else
                        f"{n} casella {i}: sul sito c'è un altro testo ({letta[1]} caratteri, nel piano {impronta(t)[1]})")
        oltre = [x for x in sul_sito[len(future):] if x is not None]
        if oltre and n in in_piu:
            tenute[n] = list(oltre[0])
        if oltre and not stessa(tenute.get(n), oltre[0]):
            aperti.append(f"{n}: sul sito c'è una casella in più, che questo piano non prevede")
    p["aperti"] = aperti
    return guai + aperti


def correggi(p, nome, casella, testo, perche, ora, breve=None):
    """Cambia un ordine già nel piano: il testo di prima resta in `correzioni` e la casella torna da rileggere.
    La riga in italiano parlava dell'ordine di prima: prende quella nuova, `breve`, oppure resta vuota e la pagina
    non si aggiorna finché non la si scrive."""
    prima = p["testi"][nome][casella - 1]
    if not (testo or "").strip() or testo == prima:
        raise ValueError(f"{nome} casella {casella}: serve un testo nuovo")
    p.setdefault("correzioni", []).append(dict(ora=ora, chi=[nome], perche=perche, prima={nome: prima}))
    p["testi"][nome][casella - 1] = testo
    togli_spunta(p, nome, casella)
    _breve(p, nome, casella, breve)
    return p


def manca(p, dopo=None):
    """Che cosa manca per chiudere il piano, in parole. Lista vuota: ogni ordine è sul sito, riletto dal server.
    Ogni turno del piano vuole il suo ordine, il Morning scritto alla Midnight compreso. Con `dopo`, i turni già
    girati non si guardano più: sul sito non si possono rileggere. Resta ciò che l'ultima rilettura ha lasciato aperto."""
    future, fuori, verificati = _future(p, dopo), [], p.get("verificati") or {}
    for n in ORDINE:
        testi, riletti = p["testi"][n], p["riletti"].get(n, [])
        for i in future:
            t = testi[i - 1] if i <= len(testi) else None
            presa = (verificati.get(n) or {}).get(str(i))
            if not (t or "").strip():
                fuori.append(f"{n}: manca l'ordine della casella {i} ({fase(p['destinazioni'][i - 1])})")
            elif i not in riletti or (presa is None and not storico(p)):
                fuori.append(f"{n} casella {i}: da rileggere dal sito")
            elif presa is not None and not stessa(presa, impronta(t)):
                fuori.append(f"{n} casella {i}: il testo è cambiato dopo la rilettura")
    return fuori + [x for x in p.get("aperti") or [] if x not in fuori]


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
    opzione = lambda nome: a[a.index(nome) + 1] if nome in a and a.index(nome) + 1 < len(a) else None
    if a[:1] == ["scadenze"]:
        for titolo, righe in dovute(a[1:] or []):
            if righe:
                print(titolo)
                for motivi, r in righe:
                    print(f"- [{' · '.join(motivi)}] {per_il_terminale(r)}")
    elif a[:1] == ["nuovo"]:
        try:
            dati = json.loads(Path(a[2]).read_text(encoding="utf-8"))
            insieme = isinstance(dati.get("testi"), dict)
            print(salva_nuovo(a[1], dati["testi"] if insieme else dati, "--sostituisci" in a, brevi=dati.get("in_breve") if insieme else None))
        except (FileExistsError, ValueError) as errore:
            sys.exit(str(errore))
    elif a[:1] in (["segna"], ["segna-tutti"], ["manca"], ["breve"], ["correggi"]):
        f = Path(a[1]); p = json.loads(f.read_text(encoding="utf-8"))
        guai, dopo = [], opzione("--dopo")
        try:
            if a[0] == "segna":
                if len(a) not in (6, 7):
                    sys.exit("segna vuole l'impronta della casella riletta dal sito: piano.py segna FILE NOME CASELLA IMPRONTA LUNGHEZZA [SECONDA IMPRONTA]")
                try:
                    segna(p, a[2], int(a[3]), impronta_letta=[int(x) for x in a[4:]])
                except ValueError as errore:
                    guai = [str(errore)]
            elif a[0] == "segna-tutti":
                guai = segna_tutti(p, _json(a[2]), dopo, [n for n in (opzione("--in-piu") or "").split(",") if n])
            elif a[0] == "breve":
                metti_brevi(p, _json(a[2]))
            elif a[0] == "correggi":
                if len(a) != 7 or a[2] not in ORDINE:
                    sys.exit('piano.py correggi FILE NOME CASELLA testo.txt "perché" "riga in italiano"')
                testo = Path(a[4]).read_text(encoding="utf-8").strip() if Path(a[4]).is_file() else a[4]
                correggi(p, a[2], int(a[3]), testo, a[5], datetime.now().astimezone().isoformat(timespec="minutes"), a[6])
            if a[0] != "manca":
                f.write_text(json.dumps(p, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
            resto = manca(p, dopo) + brevi_mancanti(p, dopo)  # «completo»: ordini riletti e righe in italiano a posto
        except ValueError as errore:
            sys.exit(str(errore))
        print("\n".join(guai + [x for x in resto if x not in guai]) or "completo")
        sys.exit(1 if guai or resto else 0)
    else:
        print(__doc__)
