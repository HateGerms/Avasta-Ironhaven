"""Piano semplice del giro (Davide, 27 dicembre 2026): testi degli ordini, cose che scadono,
e spunta delle caselle rilette dal sito. Nessun accesso al gioco.

    python3 strumenti/piano.py scadenze 2026-12-27_06             # righe delle attese dovute: da verificare, da ordinare, scadute, a condizione
    python3 strumenti/piano.py nuovo 2026-12-27_02 testi.json       # crea piani/<turno risolto>.json, con le righe brevi
    python3 strumenti/piano.py breve piani/X.json righe.json        # mette o cambia le righe brevi
    python3 strumenti/piano.py correggi piani/X.json Nyx 1 testo.txt "perché" "riga breve"
    python3 strumenti/piano.py segna-tutti piani/X.json impronte.json [--dopo TURNO] [--in-piu Nyx,Iris]   # ciò che dà window.__serverImpronte()
    python3 strumenti/piano.py segna piani/X.json Nyx 1 IMPRONTA LUNGHEZZA [SECONDA IMPRONTA]
    python3 strumenti/piano.py manca piani/X.json [--dopo TURNO]   # che cosa manca per chiudere il piano

testi.json è {nome: [prima, seconda]} oppure {"testi": {...}, "in_breve": {nome: [riga, riga]}}. Fra le righe brevi ci
sono anche quelle degli abitanti a cui un ordine dà un incarico: {"Lollino": ["Shapes and fires new jars", null]}.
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

from check import ORDINE, RIPIEGO, TURNI
from gear import impronta_testo as impronta, stessa

RADICE = Path(__file__).resolve().parents[1]
ORE = ("02", "06", "10", "14", "18", "22")
SCADE = re.compile(r"\[scade (\d{4}-\d\d-\d\d_(?:02|06|10|14|18|22))\]")
OGNI_GIRO = re.compile(r"\[ogni giro\]")
OGNI_FASE = re.compile(r"\[ogni (" + "|".join(TURNI) + r")\]")
SE = re.compile(r"^\[se [^\]]+\]")
CHIAVE = re.compile(r"\d{4}-\d\d-\d\d_(?:02|06|10|14|18|22)")
# Come si nomina un turno in ciò che i programmi leggono: «Midnight of Dec 28», sempre col mese (Davide, 29 dicembre 2026:
# la pagina è in inglese). È la sola forma, e sta solo qui: chi la cerca e chi la scrive passano da queste righe.
MESI = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")
NOMINATO = re.compile(r"\b(" + "|".join(TURNI) + r") of (" + "|".join(MESI) + r") (\d{1,2})(?!\d)")
# Lo stesso turno scritto in un altro modo («Midnight del 28», «Midnight of 28», «Midnight of December 28»): nessun
# programma lo vedrebbe, e ciò che dice non arriverebbe dove deve.
STORTO = re.compile(r"\b(?:" + "|".join(TURNI) + r")(?: del(?:l')? ?\d{1,2}[°º]?|,? (?:of|on) (?:the )?\d{1,2}(?:st|nd|rd|th)?\b(?!:\d)|,? (?:of |on )?(?:"
                    + "|".join(MESI) + r")[a-z]+ \d{1,2}|,? (?:on )?(?:" + "|".join(MESI) + r") \d{1,2})(?!\d)")
# Parole che l'inglese non ha: bastano a vedere una riga rimasta in italiano. Minuscole, perché «Al» o «Il» possono
# essere altro; «per», «come», «in», «a» sono anche inglesi e non ci sono.
ITALIANO = re.compile(r"[àèéìòù]|\b(?:il|lo|la|le|gli|un|che|di|del|dello|della|dei|degli|delle|nel|nello|nella|nei|nelle|sul|sulla|sui|sulle|al|allo|alla|ai|alle|"
                      r"dal|dalla|dai|dalle|una|uno|con|sono|dopo|anche|ancora|poi|ogni|senza|questo|questa|quello|quella|altri|altre|tre|quattro|"
                      r"cinque|vasi|mattoni|lingotti|libbre|carichi|turno|fatto|fatti|finito|finiti|manca|resta|porta|prende|dorme)\b")
# Gli abitanti che si leggono su Atlas Today, ognuno con ciò che gli si è delegato (Davide, 31 dicembre 2026).
RESIDENTI = ("Kacia", "Lollino", "Fabbro", "Arzazi", "Aron")
RESIDENTI_DA = "2026-12-30_22"  # da questo piano in poi la riga di un abitante con un incarico è obbligatoria
NUOVI_DA = "2026-12-28_22"  # da questo piano in poi ogni spunta porta l'impronta del testo riletto dal server


def storico(p):
    """Un piano di prima delle impronte (fino all'Evening del 28 dicembre 2026): le sue spunte valgono come sono.
    In un piano nuovo una spunta senza la sua impronta non vale, e la casella torna da rileggere."""
    return p["turno"] < NUOVI_DA


def fase(chiave):
    """La fase di un turno. La chiave dev'essere un turno vero: giorno che esiste e una delle sei ore."""
    try:
        if not (isinstance(chiave, str) and CHIAVE.fullmatch(chiave)):
            raise ValueError
        datetime.strptime(chiave, "%Y-%m-%d_%H")
    except ValueError:
        raise ValueError(f"Chiave di turno non valida: {chiave}") from None
    return TURNI[ORE.index(chiave[-2:])]


# --- prima di usare o toccare un piano: ciò che arriva storto si rifiuta qui, in un punto solo ---

def controlla_piano(p):
    """Un piano ha la forma giusta: le destinazioni sono i turni che seguono il suo (due dopo la Midnight) e ognuno
    degli undici ha una voce per casella. Un piano storto non si usa e non si tocca."""
    try:
        attese = destinazioni(p["turno"])
    except (KeyError, TypeError, ValueError):
        raise ValueError("Piano senza un turno valido") from None
    if p.get("destinazioni") != attese:
        raise ValueError(f"Piano {p['turno']}: le destinazioni sono {p.get('destinazioni')}, devono essere {attese}")
    testi = p.get("testi")
    if not isinstance(testi, dict) or set(testi) != set(ORDINE) or any(not isinstance(testi[n], list) or len(testi[n]) != len(attese) for n in ORDINE):
        raise ValueError(f"Piano {p['turno']}: servono i testi di tutti gli undici, una voce per casella, {len(attese)} a testa")
    if not isinstance(p.get("riletti"), dict):
        raise ValueError(f"Piano {p['turno']}: manca la voce delle caselle rilette")
    return attese


def _casella(p, nome, casella):
    """Il personaggio è uno degli undici e la casella una di quelle del piano, contate da 1. Uno 0 o un numero
    negativo in Python prenderebbero una casella dal fondo: qui si fermano."""
    quante = len(controlla_piano(p))
    if nome not in ORDINE:
        raise ValueError(f"Personaggio sconosciuto: {nome}")
    if isinstance(casella, bool) or not isinstance(casella, int) or not 1 <= casella <= quante:
        raise ValueError(f"{nome}: la casella {casella!r} non c'è, questo piano ne ha {quante} (da 1 a {quante})")


def destinazioni(risolto):
    """Turni da scrivere dopo il turno risolto: due dopo la Midnight, uno negli altri casi."""
    fase(risolto)
    t = datetime.strptime(risolto, "%Y-%m-%d_%H")
    passi = (4, 8) if t.hour == 22 else (4,)
    return [(t + timedelta(hours=h)).strftime("%Y-%m-%d_%H") for h in passi]


def nome_turno(turno):
    """2026-12-28_22 -> Midnight of Dec 28."""
    return f"{fase(turno)} of {MESI[int(turno[5:7]) - 1]} {int(turno[8:10])}"


def nomina(testo, turno):
    """Vero se un testo nomina quel turno, «Pre-dawn of Dec 30»: non il «30 gennaio», e non «Dec 300»."""
    return any(mm.group(0) == nome_turno(turno) for mm in NOMINATO.finditer(testo))


def in_italiano(testo):
    """La parola che dice che una riga è rimasta in italiano, o None. Un aiuto, non un traduttore: vede le parole
    più comuni, e una riga di due parole può sfuggirgli."""
    trovata = ITALIANO.search(re.sub(r"`[^`]*`|\]\([^)]*\)", " ", testo or ""))
    return trovata.group(0) if trovata else None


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
    verifiche, se l'ultima cella (il da farsi) nomina il turno appena risolto o questo giro («Midnight of Dec 28»,
    «22:35 round», e «giro delle 22:35» nelle righe che restano in italiano): prima si legge la cronaca, e ciò che è riuscito si chiude, non si ordina di nuovo;
    ordini, se la riga vale a ogni giro o a questa fase, o se il da farsi nomina un turno da scrivere adesso;
    scadute, se la sua scadenza è arrivata. I nomi dei turni si cercano solo nel da farsi: nelle altre celle sono storia."""
    fasi, ultima = {fase(d) for d in dest}, max(dest)
    risolto = (datetime.strptime(min(dest), "%Y-%m-%d_%H") - timedelta(hours=4)).strftime("%Y-%m-%d_%H")
    da_farsi = re.split(r"(?<!\\)\|", riga.strip().strip("|"))[-1]
    ora = f"{risolto[-2:]}:35"
    verifiche = ([nome_turno(risolto)] if nomina(da_farsi, risolto) else []) + ([f"giro delle {ora}"] if re.search(rf"\bgiro delle {ora}(?!\d)|(?<!\d){ora} round\b", da_farsi, re.I) else [])
    ordini = (["ogni giro"] if OGNI_GIRO.search(riga) else []) + [f"ogni {f}" for f in OGNI_FASE.findall(riga) if f in fasi]
    ordini += [nome_turno(d) for d in dest if nomina(da_farsi, d)]
    scadute = [f"scade {x}" for x in SCADE.findall(riga) if x <= ultima]
    return verifiche, ordini, scadute


def scadenze(dest, testo=None):
    """Righe che toccano al giro che scrive i turni di destinazione, nell'ordine del file: vedi perche()."""
    testo = (RADICE / "attese.md").read_text(encoding="utf-8") if testo is None else testo
    return [r for r in righe_attese(testo) if any(perche(r, dest))]


def a_condizione(testo=None):
    """Le attese che non hanno una data ma una condizione, [se …]: (titolo, che cosa si fa). Si tengono a mente
    leggendo le cronache di ogni turno."""
    testo = (RADICE / "attese.md").read_text(encoding="utf-8") if testo is None else testo
    fuori = []
    for r in righe_attese(testo):
        celle = [c.strip() for c in re.split(r"(?<!\\)\|", r.strip().strip("|"))]
        if SE.match(celle[-1]):
            fuori.append((celle[0], celle[-1]))
    return fuori


GRUPPI = (("VERIFICARE nella cronaca del turno risolto, prima di ordinare. Ciò che è riuscito si chiude o si aggiorna: non si ordina di nuovo.", lambda v, o, x: v),
          ("ORDINARE in questo giro, dentro un lavoro che produce.", lambda v, o, x: o and not v),
          ("SCADUTE: si fa ciò che dice la riga, oppure la si chiude se è già fatto.", lambda v, o, x: x and not v and not o))


def dovute(dest, testo=None):
    """Le stesse righe divise per che cosa chiedono: [(titolo, [(motivi, riga)])]. Ogni riga sta in un gruppo solo,
    il primo che la riguarda, e porta tutti i suoi motivi."""
    righe = [(perche(r, dest), r) for r in scadenze(dest, testo)]
    return [(titolo, [(v + o + x, r) for (v, o, x), r in righe if sua(v, o, x)]) for titolo, sua in GRUPPI]


def ripieghi(testi):
    """Le caselle che portano la frase di ripiego («if it is already finished, go straight on to…»)."""
    return [f"{n} casella {i}" for n in ORDINE for i, t in enumerate(testi.get(n) or [], 1) if t and re.search(RIPIEGO, t, re.I)]


def _un_ripiego(testi):
    """Davide, 28 dicembre 2026: la frase di ripiego al massimo in un ordine per giro. Alla Midnight il giro scrive
    Pre-dawn e Morning: si contano insieme, e `check.py`, che guarda un turno per volta, da solo non lo vede."""
    trovati = ripieghi(testi)
    if len(trovati) > 1:
        raise ValueError("La frase di ripiego è in " + str(len(trovati)) + " ordini di questo giro (" + ", ".join(trovati)
                         + "): al massimo in uno. Con più casi dubbi si rileggono le cronache e lo si dice a Davide")


def nuovo(risolto, testi, note="", brevi=None):
    """testi = {nome: [prima, seconda o None]}, una voce per ciascuno degli undici. La prima casella c'è sempre.
    brevi = {nome: [riga, riga]}: le righe brevi per Davide, in inglese, una per ogni casella che ha un ordine."""
    dest = destinazioni(risolto)
    if set(testi) != set(ORDINE):
        raise ValueError("Servono i testi di tutti gli undici")
    for n, t in testi.items():
        if not isinstance(t, list) or len(t) != len(dest) or not all(x is None or isinstance(x, str) for x in t):
            raise ValueError(f"{n}: una voce per casella, {len(dest)} in tutto")
        if not (t[0] or "").strip():
            raise ValueError(f"{n}: manca l'ordine della prima casella")
    _un_ripiego(testi)
    p = dict(turno=risolto, destinazioni=dest, testi=testi, note=note, riletti={n: [] for n in ORDINE},
             verificati={n: {} for n in ORDINE})
    return metti_brevi(p, brevi) if brevi is not None else p


def incarico(p, nome, casella):
    """Le frasi degli ordini di quella casella che danno un incarico a un abitante, in fila; vuoto se non ne ha. Non
    contano quelle che gli dicono solo un numero («tell Fabbro aloud how many…») o nominano una cosa sua («Lollino's rack»)."""
    solo = rf"\btell {nome}(?: Binva)? (?:aloud|how many)\b|\b{nome}(?: Binva)?'s\b"
    frasi = [f for n in ORDINE for f in re.split(r"(?<=[.!?])\s+", p["testi"][n][casella - 1] or "")]
    return " ".join(f for f in frasi if re.search(rf"\b{nome}\b", re.sub(solo, "", f)))


def _breve(p, nome, casella, riga):
    """La riga breve di una casella, legata al testo di cui parla: se il testo cambia, la riga non vale più. Quella di un
    abitante è legata alle frasi che gli danno l'incarico, di chiunque sia l'ordine."""
    _casella(p, ORDINE[0] if nome in RESIDENTI else nome, casella)
    righe = p.setdefault("in_breve", {}).setdefault(nome, [])
    di = p.setdefault("breve_di", {}).setdefault(nome, [])
    for lista, vuoto in ((righe, ""), (di, None)):
        lista += [vuoto] * (casella - len(lista))
    riga = " ".join((riga or "").split())
    if in_italiano(riga):  # la riga va sulla pagina, che è in inglese (Davide, 29 dicembre 2026)
        raise ValueError(f"{nome} casella {casella}: la riga breve va scritta in inglese, e qui c'è «{in_italiano(riga)}»: «{riga[:80]}»")
    righe[casella - 1], di[casella - 1] = riga, impronta(incarico(p, nome, casella) if nome in RESIDENTI else p["testi"][nome][casella - 1]) if riga else None


def metti_brevi(p, brevi):
    """Mette le righe brevi: brevi = {nome: [riga, riga]}. Ogni casella che ha un ordine vuole la sua, e così ogni
    abitante che in quella casella ha un incarico."""
    controlla_piano(p)
    if not isinstance(brevi, dict) or set(brevi) - set(ORDINE) - set(RESIDENTI):
        raise ValueError("Le righe brevi sono {nome: [riga, riga]}, coi nomi degli undici e degli abitanti (" + ", ".join(RESIDENTI) + ")")
    for n, righe in brevi.items():
        if not isinstance(righe, list) or len(righe) > len(p["destinazioni"]):
            raise ValueError(f"{n}: le righe brevi sono una per casella, al massimo {len(p['destinazioni'])}")
        for i, riga in enumerate(righe, 1):
            if n in RESIDENTI:
                _breve(p, n, i, riga)
                continue
            if (riga or "").strip() and not p["testi"][n][i - 1]:
                raise ValueError(f"{n} casella {i}: c'è la riga breve ma non l'ordine")
            if p["testi"][n][i - 1]:
                _breve(p, n, i, riga)
    return p


def brevi_mancanti(p, dopo=None):
    """Le righe brevi che mancano o che parlano di un testo di prima, per le caselle che devono ancora girare."""
    fuori = []
    for n in ORDINE:
        righe, di = (p.get("in_breve") or {}).get(n) or [], (p.get("breve_di") or {}).get(n) or []
        for i in _future(p, dopo):
            t = p["testi"][n][i - 1] if i <= len(p["testi"][n]) else None
            if not t:
                continue
            legata = di[i - 1] if i <= len(di) else None
            if not (righe[i - 1] if i <= len(righe) else "").strip():
                fuori.append(f"{n} casella {i}: manca la riga breve")
            elif legata is None and not storico(p):  # in un piano nuovo ogni riga porta l'impronta del testo di cui parla
                fuori.append(f"{n} casella {i}: la riga breve non è legata al suo testo, rimetterla con piano.py breve")
            elif legata is not None and not stessa(legata, impronta(t)):
                fuori.append(f"{n} casella {i}: la riga breve parla del testo di prima")
    if p["turno"] < RESIDENTI_DA:
        return fuori
    for n in RESIDENTI:
        righe, di = (p.get("in_breve") or {}).get(n) or [], (p.get("breve_di") or {}).get(n) or []
        for i in _future(p, dopo):
            frasi, riga = incarico(p, n, i), (righe[i - 1] if i <= len(righe) else "").strip()
            if frasi and not riga:
                fuori.append(f"{n} casella {i}: ha un incarico e manca la sua riga breve: «{frasi[:120]}»")
            elif riga and not stessa(di[i - 1], impronta(frasi)):
                fuori.append(f"{n} casella {i}: la riga breve parla dell'incarico di prima")
    return fuori


def salva_nuovo(risolto, testi, sostituisci=False, radice=None, brevi=None):
    """Scrive piani/<turno risolto>.json. Un piano già salvato porta le sue spunte e `in_breve`: non si sovrascrive,
    e un giro interrotto riparte da lì."""
    uscita = Path(radice or RADICE) / "piani" / f"{risolto}.json"
    if uscita.exists() and not sostituisci:
        raise FileExistsError(f"{uscita} esiste già, con le sue spunte: un giro interrotto riparte da lì. Per rifarlo da capo: --sostituisci")
    # I turni di un piano si ricavano dal turno risolto, non dal file. Se la lettura di uno è già salvata, quel turno è
    # girato: il piano non si rifà da capo (ne butterebbe le spunte) e non si scrive nemmeno per la prima volta, perché
    # con un turno risolto sbagliato cambierebbe sulla pagina le richieste di un turno già chiuso.
    girati = [d for d in destinazioni(risolto) if (Path(radice or RADICE) / "letture" / f"{d}.json").is_file()]
    if girati and uscita.exists():
        raise ValueError(f"{uscita}: {fase(max(girati))} è già girato, la sua lettura è salvata. Il piano non si rifà da capo: "
                         "ciò che deve ancora girare si corregge una casella alla volta, con piano.py correggi")
    if girati:
        raise ValueError(f"{uscita} non si scrive: è il piano di dopo {nome_turno(risolto)}, e {fase(max(girati))} è già girato, la sua lettura è salvata. "
                         "Il turno appena risolto è un altro? Il piano si scrive col suo: piano.py nuovo <ultimo turno risolto> <file>")
    uscita.write_text(json.dumps(nuovo(risolto, testi, brevi=brevi), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return uscita


def _future(p, dopo=None):
    """Le caselle del piano che devono ancora girare: tutte, oppure quelle dopo `dopo`, il turno appena risolto.
    Un `dopo` che non è un turno, che viene prima del piano o dopo il quale il piano non ha più niente è un errore:
    di un piano così non si può dire che è completo."""
    controlla_piano(p)
    try:
        dopo is None or fase(dopo)
    except ValueError:
        raise ValueError(f"--dopo vuole un turno da {p['turno']} in poi, non «{dopo}»") from None
    if dopo is not None and dopo < p["turno"]:
        raise ValueError(f"--dopo vuole un turno da {p['turno']} in poi, non «{dopo}»")
    future = [i for i, d in enumerate(p["destinazioni"], 1) if d > (dopo or p["turno"])]
    if not future:
        raise ValueError(f"Nessuna casella di questo piano viene dopo {dopo}: i suoi turni sono {', '.join(p['destinazioni'])}")
    return future


def segna(p, nome, casella, letto=None, impronta_letta=None, al=None):
    """Spunta una casella solo se ciò che il sito restituisce è il testo del piano: il testo riletto, oppure la sua
    impronta [impronta, lunghezza] calcolata nella pagina. La spunta resta legata a quel testo, e ricorda dopo
    quale turno è stata presa (`al`, di solito il turno del piano): quando gira un altro turno le caselle del sito
    scorrono, e ciò che resta va riletto prima di dirlo a posto."""
    _casella(p, nome, casella)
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
    p.setdefault("riletti_al", {}).setdefault(nome, {})[str(casella)] = al or p["turno"]
    return p


def togli_spunta(p, nome, casella):
    """Una spunta smentita o superata non vale più."""
    if casella in p["riletti"].get(nome, []):
        p["riletti"][nome].remove(casella)
    (p.get("verificati") or {}).get(nome, {}).pop(str(casella), None)
    (p.get("riletti_al") or {}).get(nome, {}).pop(str(casella), None)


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
    impronta_o_niente = lambda x: x is None or (isinstance(x, (list, tuple)) and len(x) in (2, 3) and all(isinstance(v, int) and not isinstance(v, bool) for v in x))
    for n in ORDINE:
        # Servono tutte e due le caselle, anche vuote: [impronta, null] dice che la seconda è vuota, [impronta] non
        # dice niente della seconda. Una risposta monca non conferma e non smentisce: le spunte restano com'erano.
        if not isinstance(lette.get(n), (list, tuple)) or len(lette[n]) != 2 or not all(map(impronta_o_niente, lette[n])):
            aperti.append(f"{n}: il server non l'ha riletto")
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
                segna(p, n, i, impronta_letta=letta, al=dopo or p["turno"])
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
    La riga breve parlava dell'ordine di prima: prende quella nuova, `breve`, oppure resta vuota e la pagina
    non si aggiorna finché non la si scrive."""
    _casella(p, nome, casella)
    prima = p["testi"][nome][casella - 1]
    if not isinstance(testo, str) or not testo.strip() or testo == prima:
        raise ValueError(f"{nome} casella {casella}: serve un testo nuovo")
    if re.search(RIPIEGO, testo, re.I):
        _un_ripiego({n: [testo if (n, i) == (nome, casella) else t for i, t in enumerate(p["testi"][n], 1)] for n in ORDINE})
    p.setdefault("correzioni", []).append(dict(ora=ora, chi=[nome], perche=perche, prima={nome: prima}))
    p["testi"][nome][casella - 1] = testo
    togli_spunta(p, nome, casella)
    _breve(p, nome, casella, breve)
    return p


def manca(p, dopo=None):
    """Che cosa manca per chiudere il piano, in parole. Lista vuota: ogni ordine è sul sito, riletto dal server.
    Ogni turno del piano vuole il suo ordine, il Morning scritto alla Midnight compreso. Con `dopo`, i turni già
    girati non si guardano più: sul sito non si possono rileggere. Ciò che resta dev'essere stato riletto dopo
    `dopo`: una spunta presa prima che il turno girasse non basta. Resta ciò che l'ultima rilettura ha lasciato aperto."""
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
            elif not storico(p) and (dopo or p["turno"]) > ((p.get("riletti_al") or {}).get(n) or {}).get(str(i), p["turno"]):
                # la spunta è di prima che girasse `dopo`: da allora le caselle del sito sono scorse
                fuori.append(f"{n} casella {i}: da rileggere dal sito (la spunta è di prima che girasse {fase(dopo)})")
    return fuori + [x for x in p.get("aperti") or [] if x not in fuori]


def completo(p, dopo=None):
    return not manca(p, dopo)


def _json(argomento, solo_file=False):
    """Un file, oppure il JSON stesso; anche scritto due volte, come lo rende lo strumento del browser."""
    diretto = argomento.lstrip().startswith(("{", '"')) and not solo_file
    if not diretto and not Path(argomento).is_file():
        raise ValueError(f"Il file {argomento} non c'è")
    v = argomento if diretto else Path(argomento).read_text(encoding="utf-8")
    try:
        while isinstance(v, str):
            v = json.loads(v)
    except json.JSONDecodeError as errore:
        raise ValueError(f"{'Il testo passato' if diretto else argomento} non è JSON: {errore}") from None
    return v


def gia_scritti(dest, radice=None):
    """I turni di `dest` che un piano salvato ha già scritto per tutti gli undici: al giro del Pre-dawn il Morning
    c'è dalla Midnight."""
    scritti = set()
    for f in (Path(radice or RADICE) / "piani").glob("*.json"):
        if not CHIAVE.fullmatch(f.stem):
            continue
        try:
            p = json.loads(f.read_text(encoding="utf-8"))
            scritti |= {d for i, d in enumerate(p["destinazioni"]) if all((p["testi"][n][i] or "").strip() for n in ORDINE)}
        except (ValueError, KeyError, TypeError, IndexError, AttributeError):
            continue
    return [d for d in dest if d in scritti]


def girato(p, f):
    """Per un piano del repo: l'ultimo dei suoi turni di cui la lettura è già salvata. Quel turno è girato, anche se
    chi chiama ha dimenticato --dopo: le sue caselle non si toccano e sul sito non ci sono più."""
    if Path(f).resolve().parent != (RADICE / "piani").resolve():
        return None
    lette = [d for d in p["destinazioni"] if (RADICE / "letture" / f"{d}.json").is_file()]
    return max(lette) if lette else None


OPZIONI = {"--dopo": True, "--in-piu": True, "--sostituisci": False}  # True: l'opzione vuole un valore
COMANDI = {  # comando: (quanti argomenti dopo il comando, opzioni ammesse)
    "scadenze": ((1, 2), ()), "nuovo": ((2,), ("--sostituisci",)), "breve": ((2,), ("--dopo",)),
    "correggi": ((6,), ("--dopo",)), "segna-tutti": ((2,), ("--dopo", "--in-piu")), "segna": ((5, 6), ("--dopo",)),
    "manca": ((1,), ("--dopo",)),
}


def argomenti(a):
    """Divide ciò che arriva dal terminale in comando, argomenti e opzioni. Valgono «--dopo TURNO» e «--dopo=TURNO».
    Un'opzione sconosciuta, scritta due volte o senza valore, e un numero sbagliato di argomenti, sono errori:
    un'opzione scritta male non deve passare per «nessuna opzione»."""
    if not a or a[0] not in COMANDI:
        raise ValueError(__doc__)
    quanti, ammesse = COMANDI[a[0]]
    fissi, opzioni, i = [], {}, 1
    while i < len(a):
        x = a[i]
        if x.startswith("--"):
            nome, uguale, valore = x.partition("=")
            if nome not in ammesse:
                raise ValueError(f"{a[0]} non ha l'opzione {nome}" if nome in OPZIONI else f"Opzione sconosciuta: {nome}")
            if nome in opzioni:
                raise ValueError(f"{nome} scritta due volte")
            if OPZIONI[nome]:
                if not uguale:
                    i += 1
                    valore = a[i] if i < len(a) and not a[i].startswith("--") else ""
                if not valore.strip():
                    raise ValueError(f"{nome} vuole un valore")
                opzioni[nome] = valore.strip()
            elif uguale:
                raise ValueError(f"{nome} non vuole un valore")
            else:
                opzioni[nome] = True
        else:
            fissi.append(x)
        i += 1
    if len(fissi) not in quanti:
        raise ValueError(f"{a[0]} vuole {' o '.join(map(str, quanti))} argomenti, ne ha {len(fissi)}. " + __doc__.split("\n\n")[1])
    return a[0], fissi, opzioni


def _intero(x, che):
    try:
        return int(x)
    except ValueError:
        raise ValueError(f"{che}: «{x}» non è un numero") from None


def terminale(a):
    """Esegue un comando. Rende (ciò che va scritto, codice d'uscita). Con un errore il piano non viene toccato."""
    comando, fissi, opzioni = argomenti(a)
    dopo = opzioni.get("--dopo")
    if comando == "scadenze":
        fuori, scritti = [], gia_scritti(fissi)
        for titolo, righe in dovute(fissi):
            if righe:
                if scritti and titolo.startswith("ORDINARE"):  # al Pre-dawn il Morning è già sul sito
                    nomi = [nome_turno(d) for d in scritti]
                    titolo = ("GIÀ ORDINATO: " + " e ".join(nomi) + (" è già nel piano" if len(nomi) == 1 else " sono già nel piano") + ". "
                              "Qui si guarda solo che l'ordine ci sia; si corregge ciò che il turno appena risolto ha cambiato, il resto non si riscrive.")
                fuori += [titolo] + [f"- [{' · '.join(motivi)}] {per_il_terminale(r)}" for motivi, r in righe]
        condizioni = a_condizione()
        if condizioni:
            fuori += ["SE SUCCEDE, leggendo le cronache: si fa ciò che dice la riga."] + [f"- {cosa} · {che}" for cosa, che in condizioni]
        return "\n".join(fuori), 0
    if comando == "nuovo":
        dati = _json(fissi[1], solo_file=True)
        insieme = isinstance(dati, dict) and isinstance(dati.get("testi"), dict)
        return str(salva_nuovo(fissi[0], dati["testi"] if insieme else dati, "--sostituisci" in opzioni, brevi=dati.get("in_breve") if insieme else None)), 0
    f = Path(fissi[0])
    if not f.is_file():
        raise ValueError(f"Il piano {f} non c'è")
    p, guai = json.loads(f.read_text(encoding="utf-8")), []
    controlla_piano(p)
    if dopo is not None:
        _future(p, dopo)  # un --dopo scritto male si ferma qui, anche quando il programma sa già da sé qual è l'ultimo turno girato
    visto = girato(p, f)
    if visto and (dopo is None or dopo < visto):
        dopo = visto  # la lettura di quel turno è già salvata: è girato, anche senza --dopo
    future = _future(p, dopo)  # un --dopo sbagliato si ferma qui, prima di toccare qualcosa

    def solo_future(casella):
        """Un turno già girato non si riscrive e non si rispunta: resta com'era quando è girato."""
        if casella not in future:
            raise ValueError(f"{fissi[1]} casella {casella}: è l'ordine di {fase(p['destinazioni'][casella - 1])}, un turno già girato, e non si tocca. "
                             f"Devono ancora girare: " + ", ".join(f"casella {i} ({fase(p['destinazioni'][i - 1])})" for i in future)
                             + ". Sul sito la prima casella è la " + str(future[0]) + " di questo piano")
    if comando == "segna":
        _casella(p, fissi[1], _intero(fissi[2], "casella"))
        solo_future(_intero(fissi[2], "casella"))
        try:
            segna(p, fissi[1], _intero(fissi[2], "casella"), impronta_letta=[_intero(x, "impronta") for x in fissi[3:]], al=dopo or p["turno"])
        except ValueError as errore:
            if "torna da rileggere" not in str(errore):
                raise
            guai = [str(errore)]  # la spunta smentita è stata tolta: questo si salva
    elif comando == "segna-tutti":
        guai = segna_tutti(p, _json(fissi[1]), dopo, [n for n in opzioni.get("--in-piu", "").split(",") if n])
    elif comando == "breve":
        righe = _json(fissi[1])
        legami = json.loads(json.dumps(p.get("breve_di") or {}))  # com'erano prima di questa chiamata
        for n, lista in (righe.items() if isinstance(righe, dict) else ()):
            gia = (p.get("in_breve") or {}).get(n) or []
            for i, riga in enumerate(lista if isinstance(lista, list) else [], 1):
                # la riga di un turno già girato si può ripetere uguale, non cambiare
                if i <= len(p["destinazioni"]) and i not in future and " ".join((riga or "").split()) != (gia[i - 1] if i <= len(gia) else ""):
                    raise ValueError(f"{n} casella {i}: è la riga di {fase(p['destinazioni'][i - 1])}, un turno già girato, e non si cambia")
        metti_brevi(p, righe)
        for n, di in (p.get("breve_di") or {}).items():  # il legame fra riga e testo dei turni girati resta quello di allora
            prima = legami.get(n) or []
            for i in range(1, len(di) + 1):
                if i not in future:
                    di[i - 1] = prima[i - 1] if i <= len(prima) else None
    elif comando == "correggi":
        testo = Path(fissi[3])
        if not testo.is_file():  # il nome di un file che non c'è non deve diventare l'ordine
            raise ValueError(f"Il file col testo nuovo non c'è: {testo}. L'ordine corretto va scritto in un file")
        _casella(p, fissi[1], _intero(fissi[2], "casella"))
        solo_future(_intero(fissi[2], "casella"))
        correggi(p, fissi[1], _intero(fissi[2], "casella"), testo.read_text(encoding="utf-8").strip(), fissi[4],
                 datetime.now().astimezone().isoformat(timespec="minutes"), fissi[5])
    if comando != "manca":
        f.write_text(json.dumps(p, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    resto = manca(p, dopo) + brevi_mancanti(p, dopo)  # «completo»: ordini riletti e righe brevi a posto
    return "\n".join(guai + [x for x in resto if x not in guai]) or "completo", 1 if guai or resto else 0


if __name__ == "__main__":
    try:
        scritto, codice = terminale(sys.argv[1:])
    except (ValueError, OSError) as errore:  # FileExistsError compreso
        sys.exit(str(errore))
    print(scritto)
    sys.exit(codice)
