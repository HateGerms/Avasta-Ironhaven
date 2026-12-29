"""I dati della pagina «Atlas oggi», il resoconto per il telefono di Davide. Elaborazione locale, senza rete.

La pagina è fissa e sta su git, in docs/ (la cartella che GitHub mostra come sito): index.html, pagina.css, pagina.js. A ogni turno cambia solo
docs/dati.json, che questo programma riscrive dai file del giro: registri, piano, letture, attese, progetti,
segnalazioni, manutenzione (operativa/pagina.md).

Dagli stessi file scrive anche stato.md, il riassunto per chi fa il giro: lo stato non si scrive a mano, così non
può dire una cosa diversa dalle pagine che tengono i fatti (operativa/dove.md, Davide, 28 dicembre 2026).

    python3 strumenti/pagina.py            riscrive docs/dati.json e stato.md
    python3 strumenti/pagina.py --unica    in più docs/unica.html, un file solo da guardare senza pubblicare niente

È il passo che chiude il giro. Se i dati hanno un guasto, se le pagine scritte a mano non stanno in piedi (attese
scadute o fuori forma, rimandi morti, tabelle non aggiornate al turno) o se i diari della manutenzione e dei
componenti non sono in ordine, non tocca niente e dice che cosa sistemare.
"""
import csv
from datetime import datetime, timedelta
import json
from pathlib import Path
import re
import sys
from zoneinfo import ZoneInfo

import componenti
import manutenzione as m
import piano as spunte

RADICE = Path(__file__).resolve().parents[1]
PAGINA = Path(__file__).resolve().parents[1] / "docs"  # la pagina fissa: non segue RADICE nelle prove
DUBLINO = ZoneInfo("Europe/Dublin")
TURNO = re.compile(r"\d{4}-\d\d-\d\d_\d\d")
ORDINE = ["Vera", "Nyx", "Iris", "Julia", "Varrik", "Aeryth", "Drogath", "Nymeris", "Gromm", "Baldrik", "Durin"]
FASI = {"02": "Pre-dawn", "06": "Morning", "10": "Noon", "14": "Afternoon", "18": "Evening", "22": "Midnight"}
MESI = ["gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio", "agosto", "settembre", "ottobre",
        "novembre", "dicembre"]
# Il segno all'inizio di ogni «Stato» in progetti.md.
SEGNI = {"✅": "fatto", "🔄": "adesso", "⬜": "manca", "⏸": "fermo", "⏹": "fermo"}
ESITI = {"❌": ("no", "non riuscito"), "⚠️": ("parte", "in parte"), "✅": ("ok", "riuscito")}
ARTICOLI = {"Midnight": "la ", "Afternoon": "l'", "Evening": "l'"}
# La pagina è pubblica: nessun indirizzo email nei dati. Nei messaggi per Ratiba sta il segnaposto, e l'indirizzo
# lo mette la pagina dal telefono di Davide (operativa/pagina.md).
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
SEGNAPOSTO = "[account email]"


# --- lettura dei file del giro ---

def leggi(percorso):
    p = RADICE / percorso
    return p.read_text(encoding="utf-8") if p.exists() else ""


def fase(t):
    return FASI[t[-2:]]


def con_articolo(t):
    """la Midnight, l'Afternoon, il Noon."""
    return ARTICOLI.get(fase(t), "il ") + fase(t)


def al_turno(t):
    """alla Midnight del 28, all'Afternoon del 28, al Noon del 28."""
    articolo = ARTICOLI.get(fase(t), "il ")
    return {"il ": "al ", "la ": "alla ", "l'": "all'"}[articolo] + f"{fase(t)} del {int(t[8:10])}"


def turno_in_parole(t):
    """2026-12-28_06 -> Morning del 28 dicembre."""
    return f"{fase(t)} del {int(t[8:10])} {MESI[int(t[5:7]) - 1]}"


def quando(t):
    """L'ora di Dublino in cui il sito calcola il turno."""
    return datetime(int(t[:4]), int(t[5:7]), int(t[8:10]), int(t[-2:]), tzinfo=DUBLINO)


def pulito(testo):
    """Una riga di markdown senza collegamenti né segni: resta il **grassetto**, che la pagina sa leggere."""
    testo = re.sub(r"\[([^\]]+)\]\([^)]*\)", "\x00\\1", testo)
    testo = re.sub(r"\s*\(\x00[^()]*\)", "", testo)  # una parentesi che comincia con un rimando è una nota per chi fa il giro
    testo = re.sub(r"[📜📝🗣]\s*", "", testo.replace("\x00", ""))
    for segno_, parola in (("✅", "✓"), ("⚠️", "in parte"), ("❌", "non riuscito"), ("❗", "")):
        testo = testo.replace(segno_, parola)
    return re.sub(r"  +", " ", testo).strip()


def piano_testo(testo):
    """Solo le parole, senza markdown: per i titoli brevi e la ricerca."""
    return re.sub(r"\*\*|`", "", pulito(testo))


def messaggio(testo):
    """Un messaggio da copiare così com'è: restano il **grassetto** e gli a capo, che nella tabella sono scritti <br>."""
    return re.sub(r"[ \t]*<br\s*/?>[ \t]*", "\n", pulito(testo))


def celle(r):
    return [c.strip() for c in re.split(r"(?<!\\)\|", r.strip().strip("|"))]


def tabelle(testo):
    """Tutte le tabelle del testo: liste di dizionari intestazione -> cella. Una riga vuota in mezzo non spezza la tabella."""
    fuori, righe = [], testo.splitlines()
    i = 0
    while i < len(righe) - 1:
        if righe[i].startswith("|") and re.match(r"^\|[\s:|-]+\|$", righe[i + 1].strip()):
            teste = celle(righe[i])
            j, corpo = i + 2, []
            while j < len(righe) and (righe[j].startswith("|") or (not righe[j].strip() and righe[j + 1:j + 2]
                                                                   and righe[j + 1].startswith("|"))):
                if j + 1 < len(righe) and re.match(r"^\|[\s:|-]+\|$", righe[j + 1].strip()):
                    break  # comincia un'altra tabella
                c = celle(righe[j])
                if len(c) == len(teste):
                    corpo.append(dict(zip(teste, c)))
                j += 1
            fuori.append(corpo)
            i = j
        else:
            i += 1
    return fuori


def sezione(testo, titolo):
    """Il corpo della sezione '## titolo', fino alla sezione seguente."""
    mm = re.search(r"(?m)^## " + re.escape(titolo) + r"\s*$", testo)
    if not mm:
        return ""
    resto = testo[mm.end():]
    fine = re.search(r"(?m)^## ", resto)
    return resto[:fine.start()] if fine else resto


def turni_in(cartella, estensione):
    return sorted(p.stem for p in (RADICE / cartella).glob("*." + estensione) if TURNO.fullmatch(p.stem))


def in_breve(testo, limite=110):
    """La prima cosa detta: fino al primo segno forte, poi tagliata alla parola."""
    primo = re.split(r"(?<=\D)[;:](?=\s)|(?<=[^\d.])\.(?=\s|$)", testo.strip())[0].strip()
    return primo if len(primo) <= limite else primo[:limite - 1].rsplit(" ", 1)[0] + "…"


def esiti(t):
    for tab in tabelle(leggi(f"registri/{t}.md")):
        if tab and "Segno" in tab[0]:
            per_chi = {r["Chi"]: r for r in tab}
            return [per_chi[n] for n in ORDINE if n in per_chi]
    return []


def segno(stato):
    """Il segno della riga; senza segno si legge dalle parole."""
    s = stato.strip()
    for k, v in SEGNI.items():
        if s.startswith(k):
            return v
    if re.match(r"\W*(Da fare|Mai |Dopo )", s):
        return "manca"
    return "fermo" if re.match(r"\W*Ferm", s) else "adesso"


def progetti():
    testo = leggi("allineamenti/progetti.md")
    importanza = re.search(r"(?m)^\*\*In ordine d'importanza\*\* · (.+)$", testo)
    ordine = [x.strip() for x in importanza.group(1).split(" · ")] if importanza else []
    fuori = []
    for mm in re.finditer(r"(?m)^## (\d+)\. (.+)$", testo):
        corpo = sezione(testo, mm.group(1) + ". " + mm.group(2))
        ob = re.search(r"(?m)^\*\*Obiettivo\*\* · (.+)$", corpo)
        pausa = re.search(r"(?m)^> (.+)$", corpo)
        tab = tabelle(corpo)
        nota = [x.strip() for x in corpo.splitlines() if x.strip() and not x.startswith(("|", ">", "**Obiettivo", "**Scorte"))]
        pezzi = [dict(nome=r.get("Pezzo", ""), segno=segno(r.get("Stato", "")),
                      testo=re.sub(r"^(?:✅|🔄|⬜|⏸️?|⏹️?)\s*", "", r.get("Stato", "").strip())) for r in (tab[0] if tab else [])]
        finito = "Progetto finito" in corpo or any(x.startswith("**Finito") for x in nota)
        fuori.append(dict(titolo=mm.group(2), obiettivo=ob.group(1) if ob else "", pausa=pausa.group(1) if pausa else "",
                          nota=nota[0] if nota and not tab else "", pezzi=pezzi,
                          tipo="fermo" if pausa else "finito" if finito else "attivo"))
    fuori.sort(key=lambda p: ordine.index(p["titolo"]) if p["titolo"] in ordine else 99)
    coda = [dict(titolo=a, testo=b) for a, b in
            re.findall(r"(?m)^- \*\*(.+?)\*\* · (.+)$", sezione(testo, "In pausa e in coda"))]
    return fuori, coda


def partito(stato):
    """Vero se lo stato dice che il messaggio è partito: «inviato il 28», «Mandato da Davide». Con una negazione
    davanti («non inviato», «non ancora mandato») no."""
    return bool(re.search(r"\b(inviat|mandat)[oa]\b", stato, re.I)) and not re.search(r"\bnon\b[^.;:,]{0,25}\b(inviat|mandat)[oa]\b", stato, re.I)


def ratiba():
    """I casi per il developer: da mandare, mandati, risolti. Lo dice la riga del registro in segnalazioni.md."""
    casi, visti = [], set()
    for tab in tabelle(leggi("allineamenti/segnalazioni.md")):
        for r in tab:
            if "Testo" in r:
                nome, stato, chiusa = r["Macchinario e reparto"].split(",")[0], r["Stato e data dell'invio"], r["Chiusura e fonte"]
                testo, chiave = r["Testo"] if r["Testo"].startswith("Hi ") else "", r.get("Primo turno.ID", "").rpartition(".")[2]
            elif "Fatto, con date e turni" in r:  # gli altri casi: inventario, cose che non vanno; il testo sta in «Messaggio»
                nome, stato, chiusa, chiave = r["Caso"], r["Stato"], r["Stato"], ""
                testo = r.get("Messaggio", "") if r.get("Messaggio", "").startswith("Hi ") else ""
            else:
                continue
            tipo = ("risolto" if chiusa.lower().startswith("chius") else
                    "mandato" if partito(stato) else "da mandare" if "Testo" in r or testo else "aperto")
            casi.append(dict(nome=nome, tipo=tipo, chiave=chiave, testo=testo if testo not in visti else ""))
            visti.add(testo)
    return casi


def aspettano():
    """Le righe di «In attesa di Davide», divise fra quelle su Ratiba e le altre."""
    righe = [x[2:] for x in sezione(leggi("attese.md"), "In attesa di Davide").splitlines() if x.startswith("- ")]
    return [x for x in righe if "Ratiba" in x], [x for x in righe if "Ratiba" not in x]


def attese():
    """Le righe di attese.md con una scadenza: che cosa, chi, da dove nasce, entro quando e che cosa ci si aspetta."""
    fuori = []
    for r in leggi("attese.md").splitlines():
        c = celle(r) if r.startswith("|") else [""]
        titolo, q = re.match(r"\*\*(.+?)\*\*", c[0]), re.match(r"\[scade (\d{4}-\d\d-\d\d_\d\d)\]\s*(.*)$", c[-1])
        if titolo and q:
            chi, origine = (c[1], c[2]) if len(c) == 4 else ("", "")
            fuori.append(dict(titolo=titolo.group(1), chi=chi.strip("—- "), origine=origine, turno=q.group(1), testo=q.group(2)))
    return sorted(fuori, key=lambda x: x["turno"])


def dati():
    passati = turni_in("registri", "md")
    t = passati[-1]
    piano = json.loads(leggi(f"piani/{turni_in('piani', 'json')[-1]}.json"))
    lettura = json.loads(leggi(f"letture/{t}.json") or "{}")
    lettura = lettura.get("schede", lettura)
    prossimi = [(i, d) for i, d in enumerate(piano["destinazioni"]) if d > t]
    with (RADICE / "allineamenti" / "beni.csv").open(encoding="utf-8", newline="") as f:
        elenco = list(csv.DictReader(f))
    eventi = [json.loads(r) for r in leggi("allineamenti/aron.jsonl").splitlines() if r.strip()]
    lavori, coda = progetti()
    recenti = passati[-(6 - max(len(prossimi), 1)):]
    richieste = {}  # turno -> personaggio -> la riga in italiano dell'ordine che aveva
    for f in turni_in("piani", "json")[-8:]:
        p = json.loads(leggi(f"piani/{f}.json"))
        for i, x in enumerate(p.get("destinazioni", [])):
            richieste[x] = {n: v[i] for n, v in p.get("in_breve", {}).items() if i < len(v) and v[i]}
    return dict(turno=t, piano=piano, richieste=richieste, prossimi=prossimi, passati=recenti, esiti={x: esiti(x) for x in recenti}, lettura=lettura,
                progetti=lavori, coda=coda, aspettano=aspettano(), ratiba=ratiba(), attese=attese(),
                beni=m.ricostruisci(elenco, eventi), oggi=m.oggi(eventi[-1]["turno"]))


# --- i dati della pagina ---

def ordine(d, n, i):
    """L'ordine di un personaggio per la casella i: la riga in italiano e il testo inglese."""
    testi, brevi = d["piano"]["testi"].get(n) or [], d["piano"].get("in_breve", {}).get(n) or []
    return (brevi[i] if i < len(brevi) else "") or "", testi[i] if i < len(testi) else None


def esito(r, richiesta=""):
    """Una riga d'esito: che cosa si era chiesto, com'è andata, il numero, e per ciò che non è riuscito la frase da sapere."""
    c, parola = ESITI.get(r["Segno"].strip(), ("parte", "da leggere"))
    racconto = pulito(r.get("Che cosa è successo", ""))
    forte = re.findall(r"\*\*(.+?)\*\*", racconto)
    if not forte and c != "ok":  # senza grassetto, la prima frase che dice che cosa manca o non è andato
        forte = [x.strip(" .;:") for x in re.split(r"(?<=[.;:])\s+", piano_testo(racconto))
                 if re.search(r"\b(non|manca|mancano|resta|restano|ancora|senza|troppo|invece)\b", x, re.I)][:1]
        forte = [x[:1].upper() + x[1:] for x in forte]
    chiesto = piano_testo(r.get("Ordine", ""))
    return dict(chi=r["Chi"], segno=c, parola=parola, chiesto=chiesto, richiesta=richiesta or chiesto, numeri=piano_testo(r.get("Numeri", "")).strip("— "),
                racconto=racconto, nota="" if c == "ok" else " ".join(forte) if forte else in_breve(piano_testo(racconto), 160))


def momento(testo, fatto, prossimo):
    """Il turno a cui le parole legano un passo, e come è scritto: quando è stato fatto, oppure il primo turno previsto da adesso in poi."""
    base, visti = quando(prossimo).replace(tzinfo=None), []
    for mm in re.finditer(r"(Pre-dawn|Morning|Noon|Afternoon|Evening|Midnight) del (\d{1,2})\b", testo):
        giorni = []
        for mesi in (-1, 0, 1):  # il mese non è scritto: vale il giorno più vicino a oggi
            anno, mese = divmod(base.year * 12 + base.month - 1 + mesi, 12)
            try:
                giorni.append(datetime(anno, mese + 1, int(mm.group(2))))
            except ValueError:
                pass
        vicino = min(giorni, key=lambda x: abs(x - base))
        visti.append((f"{vicino:%Y-%m-%d}_" + next(k for k, v in FASI.items() if v == mm.group(1)), mm.group(0)))
    if fatto:
        return visti[0] if visti else ("", "")
    return min((x for x in visti if x[0] >= prossimo), default=("", ""))


def passo(x, prossimo):
    """Un gradino della scala: nome, segno, il turno (quando si sa) e in una riga che cosa si fa o si è fatto."""
    testo, (turno, q) = pulito(x["testo"]), momento(x["testo"], x["segno"] == "fatto", prossimo)
    da = re.search(rf"(?:^|[.;]\s+){re.escape(q)}[^:.;]{{0,30}}:\s*", testo) if q else None
    riga = piano_testo(testo[da.end():] if da and (da.start() == 0 or x["segno"] != "fatto") else testo)
    return dict(nome=pulito(x["nome"]), segno=x["segno"], turno=turno, quando=q, corto=in_breve(riga[:1].upper() + riga[1:], 130), testo=testo)


def macchine(d, casi):
    """Le macchine che il narratore deve continuare a nominare: viva, in scadenza, scaduta, fuori dalle mura, non trovata."""
    oggi, per_ratiba, voci = d["oggi"], {c["chiave"]: c["tipo"] for c in casi if c["chiave"]}, []
    for k, b in m.seguite(d["beni"]).items():
        scade = m.scadenza(b)
        giorni = (scade - oggi).days if scade else None
        if b["assenza"]:
            stato, dettaglio = "assente", f"Aron non la trova: {turno_in_parole(b['assenza'])}"
        elif m.viva(b, oggi):
            stato, dettaglio = ("domani", "scade domani") if giorni == 1 else ("viva", f"ancora {giorni} giorni")
        else:
            stato = "fuori" if b["accesso"] in m.FUORI else "scaduta"
            dettaglio = "ultima menzione ignota" if giorni is None else "scaduta oggi" if giorni == 0 else "scaduta da ieri" if giorni == -1 else f"scaduta da {-giorni} giorni"
        voci.append(dict(nome=b["bene"], zona=b["settore"], stato=stato, dettaglio=dettaglio, ratiba=per_ratiba.get(k, "") if b["assenza"] else ""))
    return dict(vive=sum(v["stato"] in ("viva", "domani") for v in voci), tutte=len(voci), voci=voci)


def foglio(d):
    """Tutto ciò che la pagina mostra, in parole semplici: è il contenuto di docs/dati.json."""
    t = d["turno"]
    prossimo = d["prossimi"][0][1] if d["prossimi"] else (quando(t) + timedelta(hours=4)).strftime("%Y-%m-%d_%H")
    giorno = lambda x: f"{int(x[8:10])} {MESI[int(x[5:7]) - 1]}"
    persone = []
    for n in ORDINE:
        ordini = [dict(turno=x, it=it, en=en) for x, (it, en) in ((x, ordine(d, n, i)) for i, x in d["prossimi"]) if en]
        persone.append(dict(nome=n, salute=(d["lettura"].get(n) or {}).get("salute") or "", ordini=ordini))
    turni = [dict(id=x, nome=fase(x), ora=int(x[-2:]), giorno=giorno(x), arriva=False, esiti=[esito(r, d["richieste"].get(x, {}).get(r["Chi"], "")) for r in d["esiti"][x]]) for x in d["passati"]]
    turni += [dict(id=x, nome=fase(x), ora=int(x[-2:]), giorno=giorno(x), arriva=True, esiti=[]) for _, x in d["prossimi"]]
    # le attese: che cosa è successo finora e che cosa ci si aspetta dal turno che arriva
    etichetta, aspettative = f"{fase(prossimo)} del {int(prossimo[8:10])}", []
    for a in d["attese"]:
        testo = pulito(a["testo"])
        i = testo.find(etichetta)
        ora = re.sub(rf"^{etichetta}[^:.;]{{0,30}}:\s*", "", testo[i:]) if i >= 0 else testo
        if i < 0:  # non parla del turno che arriva: va in calendario, riassunta da ciò che dice per la fase in cui scade
            sua = f"{fase(a['turno'])} del {int(a['turno'][8:10])}"
            k = testo.find(sua)
            ora = re.sub(rf"^{sua}[^:.;]{{0,30}}:\s*", "", testo[k:]) if k >= 0 else testo
        aspettative.append(dict(titolo=pulito(a["titolo"]), chi=pulito(a["chi"]), origine=pulito(a["origine"]), turno=a["turno"],
                                entro=f"Entro {con_articolo(a['turno'])} del {giorno(a['turno'])}", prossimo=i >= 0,
                                corto=in_breve(piano_testo(ora[:1].upper() + ora[1:]), 150), ora=ora[:1].upper() + ora[1:],
                                finora=testo[:i].strip() if i > 0 else ""))
    casi = d["ratiba"]
    messaggi = [messaggio(c["testo"]) for c in casi if c["tipo"] == "da mandare" and c["testo"]]
    domande = [re.sub(r"^Messaggio a Ratiba:\s*|\s*Testo pronto in (\[[^\]]+\]\([^)]*\)|[^.]*)\.", "", x) for x in d["aspettano"][0]]
    scala = [dict(titolo=pulito(p["titolo"]), tipo=p["tipo"], obiettivo=pulito(p["obiettivo"]), nota=pulito(p["pausa"] or p["nota"]),
                  pezzi=[passo(x, prossimo) for x in p["pezzi"]]) for p in d["progetti"]]
    return dict(
        turno=dict(id=t, nome=fase(t), con_articolo=con_articolo(t)),
        prossimo=dict(id=prossimo, nome=fase(prossimo), quando=quando(prossimo).isoformat(),
                      giro=(quando(t) + timedelta(hours=4, minutes=35)).isoformat()),
        persone=persone, turni=turni, attese=aspettative,
        # una domanda su Ratiba senza un messaggio pronto resta fra le cose che aspettano Davide, in cima
        tocca=[pulito(x) for x in d["aspettano"][1]] + ([] if messaggi else [pulito(x) for x in d["aspettano"][0]]),
        scala=scala, coda=[dict(titolo=pulito(x["titolo"]), testo=pulito(x["testo"])) for x in d["coda"]],
        macchine=macchine(d, casi),
        ratiba=dict(domande=[pulito(x[:1].upper() + x[1:]) for x in domande] if messaggi else [], messaggi=messaggi,
                    **{chiave: [pulito(c["nome"]) for c in casi if c["tipo"] == tipo]
                       for chiave, tipo in (("mandati", "mandato"), ("aperti", "aperto"), ("risolti", "risolto"))}))


def controlla(f, del_piano=None):
    """Che cosa non va nei dati, in parole. Lista vuota: la pagina li può mostrare. Col piano da cui vengono gli
    ordini si guarda anche che siano stati riletti dal server e che ognuno abbia la sua riga in italiano, scritta
    per quel testo."""
    guasti = []
    viene = (datetime.strptime(f["turno"]["id"], "%Y-%m-%d_%H") + timedelta(hours=4)).strftime("%Y-%m-%d_%H") if TURNO.fullmatch(f["turno"]["id"]) else ""
    if f["prossimo"]["id"] != viene:  # un piano già scritto per un turno il cui registro non c'è ancora: giro interrotto
        guasti.append(f"dopo {f['turno']['id']} viene {viene}, ma gli ordini sono per {f['prossimo']['id']}: manca il registro di un turno")
    if del_piano is not None:
        try:
            aperte, righe = spunte.manca(del_piano, dopo=f["turno"]["id"]), spunte.brevi_mancanti(del_piano, dopo=f["turno"]["id"])
        except ValueError as errore:  # il piano non ha turni dopo quello risolto, o è di un turno che deve ancora venire
            aperte, righe = [f"il piano {del_piano.get('turno')} non copre il turno che arriva ({errore})"], []
        guasti += [f"ordini non ancora riletti dal server · {x}" for x in aperte[:3]]
        guasti += [f"righe in italiano degli ordini · {x}" for x in righe[:3]]
    if EMAIL.search(json.dumps(f, ensure_ascii=False)):
        guasti.append(f"nei dati c'è un indirizzo email, e la pagina è pubblica: nei messaggi va scritto {SEGNAPOSTO}")
    if [p["nome"] for p in f["persone"]] != ORDINE:
        guasti.append("le persone non sono le undici, nell'ordine di sempre")
    if not 1 <= len(f["turni"]) <= 6 or not all(TURNO.fullmatch(x["id"]) for x in f["turni"]):
        guasti.append("i turni non sono fra uno e sei, o uno ha un nome sbagliato")
    if not any(not x["arriva"] and x["esiti"] for x in f["turni"]):
        guasti.append("nessun turno risolto con i suoi esiti: il resoconto sarebbe vuoto")
    # dati monchi: un turno con meno di undici esiti, un ordine che manca, una salute non letta
    for x in f["turni"]:
        chi = [r["chi"] for r in x["esiti"]]
        if not x["arriva"] and sorted(chi) != sorted(ORDINE):
            guasti.append(f"{x['id']}: gli esiti sono {len(chi)}, non quelli degli undici" + (": manca " + ", ".join(n for n in ORDINE if n not in chi) if set(ORDINE) - set(chi) else ""))
    senza = [p["nome"] for p in f["persone"] if not any(o["turno"] == f["prossimo"]["id"] and o["en"] for o in p["ordini"])]
    if senza:
        guasti.append(f"manca l'ordine per {f['prossimo']['id']}: " + ", ".join(senza))
    guasti += [f"{p['nome']}: salute non letta" for p in f["persone"] if not p["salute"].strip()]
    conosciuti = {x["id"] for x in f["turni"]}
    guasti += [f"{p['nome']}: ordine per un turno che la pagina non mostra, {o['turno']}" for p in f["persone"] for o in p["ordini"] if o["turno"] not in conosciuti]
    for chiave in ("quando", "giro"):
        try:
            datetime.fromisoformat(f["prossimo"][chiave])
        except (KeyError, TypeError, ValueError):
            guasti.append(f"prossimo.{chiave} non è una data")
    guasti += [f"esito di {r['chi']}, {x['id']}: segno «{r['segno']}»" for x in f["turni"] for r in x["esiti"] if r["segno"] not in ("ok", "parte", "no")]
    guasti += [f"scala, «{o['titolo']}», passo «{x['nome']}»: segno «{x['segno']}»" for o in f["scala"] for x in o["pezzi"] if x["segno"] not in SEGNI.values()]
    guasti += [f"scala, «{o['titolo']}»: tipo «{o['tipo']}»" for o in f["scala"] if o["tipo"] not in ("attivo", "fermo", "finito")]
    guasti += [f"macchina «{v['nome']}»: stato «{v['stato']}»" for v in f["macchine"]["voci"] if v["stato"] not in ("viva", "domani", "scaduta", "fuori", "assente")]
    return guasti


def incoerenze(d):
    """Lo stesso fatto scritto in due file che non dicono più la stessa cosa: in attese.md una voce di
    «In attesa di Davide» dice che c'è un testo pronto per Ratiba, ma in segnalazioni.md nessun caso è da mandare.
    Senza questo controllo «Tocca a te» continuerebbe a chiedere un invio già fatto."""
    pronti = [c for c in d["ratiba"] if c["tipo"] == "da mandare" and c["testo"]]
    promessi = [x for x in d["aspettano"][0] if "Testo pronto" in x]
    if promessi and not pronti:
        return ["attese.md, «In attesa di Davide», dice che c'è un testo pronto per Ratiba, ma in segnalazioni.md nessun caso è da mandare: "
                "togliere la voce dalle attese, oppure rimettere a posto lo stato del caso"]
    return []


# --- un fatto, un posto (operativa/dove.md): le pagine scritte a mano devono stare in piedi ---

TESTE_ATTESE = ["Cosa", "Chi e dove", "Da dove nasce", "Quando, e che cosa si guarda"]
QUANDO = re.compile(r"\[(?:scade \d{4}-\d\d-\d\d_(?:02|06|10|14|18|22)|ogni (?:giro|Pre-dawn|Morning|Noon|Afternoon|Evening|Midnight)|se [^\]]{3,160})\]\s*\S")
SCADE = re.compile(r"\[scade (\d{4}-\d\d-\d\d_(?:02|06|10|14|18|22))\]")
LUNGHE = dict(zip(TESTE_ATTESE, (300, 120, 220, 600)))  # caratteri che si leggono, senza i rimandi
ARCHIVIO = ("storico", "registri", "piani", "letture", "docs", ".git")  # i loro rimandi non si guardano: sono storia, o dati


def si_legge(cella):
    """Quanti caratteri di una cella legge una persona: senza rimandi, e senza ciò che un programma vi scrive da sé."""
    return len(pulito(re.sub(r"<!--(\w+)-->.*?<!--/\1-->", "", cella)))


def ancore(testo):
    """I punti di una pagina a cui un rimando può arrivare: i titoli, come li chiama GitHub, e gli id scritti a mano."""
    viste, fuori = {}, set(re.findall(r'<a\s+(?:id|name)="([^"]+)"', testo))
    for mm in re.finditer(r"(?m)^#{1,6}[ \t]+(.+?)[ \t]*$", re.sub(r"(?s)```.*?```", "", testo)):
        titolo = re.sub(r"[*`]", "", re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", mm.group(1)))
        nome = "".join(c for c in titolo.lower() if c.isalnum() or c in " -_").replace(" ", "-")
        fuori.add(nome if nome not in viste else f"{nome}-{viste[nome]}")
        viste[nome] = viste.get(nome, 0) + 1
    return fuori


def pagine_vive():
    """Le pagine di adesso: tutte le .md del repo, tranne l'archivio e i registri dei turni passati."""
    return sorted(str(f.relative_to(RADICE)) for f in RADICE.rglob("*.md") if f.relative_to(RADICE).parts[0] not in ARCHIVIO)


def rimandi_morti(percorso, titoli=None):
    """I rimandi di una pagina che non portano da nessuna parte: un file che non c'è, o un titolo che nella pagina
    d'arrivo non c'è più. Gli indirizzi di rete e i rimandi a una riga (#L12) non si guardano. `titoli` tiene da
    parte i titoli delle pagine d'arrivo già lette."""
    testo, cartella, morti = leggi(percorso), (RADICE / percorso).parent, []
    titoli = {} if titoli is None else titoli
    for nome, arrivo in re.findall(r"\[([^\]]*)\]\(([^)\s]+)\)", testo):
        if re.match(r"[a-z][a-z0-9+.-]*:", arrivo, re.I):
            continue
        dove, _, punto = arrivo.partition("#")
        f = (cartella / dove).resolve() if dove else (RADICE / percorso).resolve()
        if not f.exists():
            morti.append(f"{percorso}: il rimando «{nome}» porta a {arrivo}, che non c'è")
        elif punto and f.suffix == ".md" and not re.fullmatch(r"L\d+(-L\d+)?", punto) and punto.lower() not in (
                titoli.get(f) if f in titoli else titoli.setdefault(f, ancore(f.read_text(encoding="utf-8")))):
            morti.append(f"{percorso}: il rimando «{nome}» porta a {arrivo}, ma in quella pagina quel titolo non c'è più")
    return morti


def righe_attese_tutte(testo):
    """Tutte le righe di tabella di attese.md: [(numero di riga, intestazione della sua tabella, celle)]. Una riga che
    non ha sopra un'intestazione col suo rigo di trattini è fuori da ogni tabella: esce con l'intestazione None."""
    fuori, teste, righe = [], None, testo.splitlines()
    trattini = lambda r: bool(re.match(r"^\|[\s:|-]+\|$", r.strip()))
    for k, r in enumerate(righe, 1):
        if not r.startswith("|"):
            teste = None
        elif trattini(r):
            continue
        elif teste is None and k < len(righe) and trattini(righe[k]):
            teste = celle(r)
        else:
            fuori.append((k, teste, celle(r)))
    return fuori


def coerenza(t):
    """Che cosa non sta in piedi nelle pagine scritte a mano, dopo il turno `t`. Lista vuota: il giro si può chiudere.
    Ogni fatto ha un posto solo (operativa/dove.md); qui si guarda ciò che un programma può vedere: le attese hanno
    una forma sola, corta, che guarda avanti; nessuna è scaduta; attese e progetti sono aggiornati al turno; i
    rimandi portano a qualcosa."""
    guai, attese_md, viste = [], leggi("attese.md"), set()
    if not re.search(r"(?m)^## In attesa di Davide\s*$", attese_md):  # da lì vengono «Tocca a te» sulla pagina e la sua parte dello stato
        guai.append("attese.md: manca la sezione «## In attesa di Davide». Ci va una voce per riga col trattino, oppure «Niente.»")
    for k, teste, c in righe_attese_tutte(attese_md):
        dove = f"attese.md, riga {k}"
        if teste is None:  # una riga vuota in mezzo spezza la tabella, e ciò che viene dopo non lo legge più nessuno
            guai.append(f"{dove}: questa riga è fuori da una tabella. Se sopra c'è una riga vuota, va tolta: spezza la tabella")
            continue
        if teste != TESTE_ATTESE:
            guai.append(f"{dove}: la tabella ha le colonne «{' | '.join(teste)}». Le attese hanno una forma sola: «{' | '.join(TESTE_ATTESE)}»")
            continue
        titolo = re.match(r"\*\*(.+?)\*\*", c[0])
        if len(c) != 4 or not titolo:
            guai.append(f"{dove}: servono quattro celle, e la prima comincia col titolo in **grassetto**")
            continue
        dove = f"attese.md, «{titolo.group(1)}»"
        if titolo.group(1) in viste:
            guai.append(f"{dove}: c'è due volte. Una cosa che si aspetta ha una riga sola")
        viste.add(titolo.group(1))
        if not QUANDO.match(c[3]):
            guai.append(f"{dove}: l'ultima cella comincia con [scade AAAA-MM-GG_OO], [ogni Fase], [ogni giro] oppure [se …], e poi dice che cosa si guarda. "
                        "Ciò che non ha un quando non è un'attesa: sta nei progetti o nel registro")
        for nome, cella in zip(TESTE_ATTESE, c):
            if si_legge(cella) > LUNGHE[nome]:
                guai.append(f"{dove}: «{nome}» ha {si_legge(cella)} caratteri, al massimo {LUNGHE[nome]}. Un'attesa dice che cosa ci si aspetta e che cosa si fa: "
                            "la storia sta nel registro, lo stato dei pezzi nei progetti")
        guai += [f"{dove}: scadeva {al_turno(x)} ({x}), che è già girato. Si chiude, oppure le si dà la scadenza nuova"
                 for x in SCADE.findall(c[3]) if x <= t]
    for percorso, modello, come in (("attese.md", r"\*\*Aggiornate al turno (\d{4}-\d\d-\d\d_\d\d)\*\*", "**Aggiornate al turno " + t + "**"),
                                    ("allineamenti/progetti.md", r"\*\*Ultimo aggiornamento\*\* · [^\n]*`(\d{4}-\d\d-\d\d_\d\d)`", "**Ultimo aggiornamento** · … (`" + t + "`)")):
        segnato = re.search(modello, leggi(percorso))
        if not segnato or segnato.group(1) != t:
            guai.append(f"{percorso}: è aggiornato a {segnato.group(1) if segnato else 'un turno non scritto'}, ma l'ultimo registro è di {t}. "
                        f"Si rilegge e si aggiorna, poi in cima si scrive {come}")
    progetti_md = leggi("allineamenti/progetti.md")
    for mm in re.finditer(r"(?m)^## (\d+)\. (.+)$", progetti_md):  # la pagina e lo stato leggono il segno di ogni pezzo
        for r in (tabelle(sezione(progetti_md, f"{mm.group(1)}. {mm.group(2)}")) or [[]])[0]:
            if "Stato" in r and not r["Stato"].strip().startswith(tuple(SEGNI)):
                guai.append(f"allineamenti/progetti.md, «{mm.group(2)}», pezzo «{piano_testo(r.get('Pezzo', ''))}»: lo Stato comincia col suo segno, "
                            "✅ fatto, 🔄 si lavora adesso, ⬜ da fare, ⏸️ o ⏹️ fermo")
    titoli = {}
    for percorso in pagine_vive() + [f"registri/{t}.md"]:
        guai += rimandi_morti(percorso, titoli)
    return guai


def diari():
    """I due diari tenuti dai programmi devono essere in ordine: la manutenzione (diario di Aron, la sua pagina, il
    richiamo nelle attese, l'ultimo evento dello stesso turno dell'ultimo registro) e i componenti alieni. Sono i
    controlli di `manutenzione.py --controlla` e `componenti.py --controlla`, fatti qui: chi chiude il giro non li
    può saltare."""
    guai = []
    for nome, modulo in (("manutenzione", m), ("componenti", componenti)):
        try:
            modulo.aggiorna(RADICE, controlla=True)
        except ValueError as errore:
            guai.append(f"{nome}: {errore}. Per vederlo da solo: python3 strumenti/{nome}.py --controlla")
    return guai


def stato_md(d, f):
    """stato.md, il riassunto per chi fa il giro: scritto qui dai file che tengono i fatti, mai a mano. Ciò che dice
    lo dicono già registro, piano, letture, attese, progetti, manutenzione e segnalazioni: così non può smentirli."""
    t, giorno = d["turno"], lambda x: f"{int(x[8:10])} {MESI[int(x[5:7]) - 1]}"
    barra = lambda x: str(x or "").replace("|", "\\|").replace("\n", " ").strip() or "—"
    ultimo = next(x for x in f["turni"] if x["id"] == t)
    contati = {s: sum(r["segno"] == s for r in ultimo["esiti"]) for s in ("ok", "parte", "no")}
    esito = f"{contati['ok']} riusciti su {len(ultimo['esiti'])}" + (f", {contati['parte']} in parte" if contati["parte"] else "") + (f", {contati['no']} no" if contati["no"] else "")
    try:
        aperte = spunte.manca(d["piano"], dopo=t)
    except ValueError:
        aperte = ["il piano non copre il turno che arriva"]
    gestore = leggi("operativa/gestore.md")
    riga_di = lambda nome: (re.search(rf"(?m)^\*\*{nome}\*\* · (.+)$", gestore) or [None, ""])[1]
    prima_frase = lambda x: re.split(r"(?<=[^\d])\. ", piano_testo(x))[0].rstrip(".")
    r = ["# Ironhaven · Stato vivo", "",
         "Pagina scritta da `strumenti/pagina.py` alla fine di ogni giro, dai file che tengono i fatti. **Non si corregge a mano**: al giro "
         "dopo tornerebbe com'era. Per cambiare una riga si cambia la pagina da cui viene ([dove sta che cosa](operativa/dove.md)).", "",
         f"**Ultimo turno verificato** · {t} · {turno_in_parole(t)} {t[:4]} · Atlas · {esito} ([registro](registri/{t}.md))", "",
         f"**Gestore** · {prima_frase(riga_di('Gestore attivo'))}. Specialisti in carica: {prima_frase(riga_di('Specialisti in carica'))} ([gestore](operativa/gestore.md)).", "",
         "**Prossimi turni** · " + " e ".join(f"{fase(x)} del {giorno(x)} alle {x[-2:]}:00" for _, x in d["prossimi"]) + " di Dublino. "
         + ("Ordini sul sito, riletti dal server" if not aperte else "**Ordini non ancora riletti dal server**: " + "; ".join(aperte[:3]))
         + f" ([piano](piani/{d['piano']['turno']}.json)).", ""]
    r += ["## Ordini che girano", "", "| Chi | " + " | ".join(turno_in_parole(x) for _, x in d["prossimi"]) + " |", "|---|" + "---|" * len(d["prossimi"])]
    for p in f["persone"]:
        suoi = {o["turno"]: o["it"] for o in p["ordini"]}
        r.append(f"| {p['nome']} | " + " | ".join(barra(suoi.get(x)) for _, x in d["prossimi"]) + " |")
    r += ["", "## Com'è andato l'ultimo turno", "", f"{turno_in_parole(t).capitalize()}: {esito}. Ordini, racconto e numeri nel [registro](registri/{t}.md)."]
    r += [f"- **{x['chi']}** · {x['parola']} · {x['nota']}" for x in ultimo["esiti"] if x["segno"] != "ok"]
    r += ["", "## Posizioni e salute", "", f"Dalle schede lette dopo {con_articolo(t)} ([lettura](letture/{t}.json)).", "", "| Chi | Dove | Zona | Salute |", "|---|---|---|---|"]
    r += [f"| {n} | {barra((d['lettura'].get(n) or {}).get('luogo'))} | {barra((d['lettura'].get(n) or {}).get('zona'))} | {barra((d['lettura'].get(n) or {}).get('salute'))} |" for n in ORDINE]
    aspetta = d["aspettano"][1] + d["aspettano"][0]
    r += ["", "## In attesa di Davide", "", "Da [attese](attese.md#in-attesa-di-davide)." if aspetta else "Niente ([attese](attese.md#in-attesa-di-davide))."] + ([""] if aspetta else []) + [f"- {x}" for x in aspetta]
    r += ["", "## Attese con una scadenza", "", "Che cosa si guarda e che cosa si fa è in [attese](attese.md), con quelle di ogni giro e quelle a condizione.", ""]
    r += [f"- **{a['titolo']}** · {a['entro'][:1].lower() + a['entro'][1:]} · {a['corto']}" for a in f["attese"]] or ["Nessuna."]
    r += ["", "## Progetti", "", "Pezzi, chi li fa e stato nella [tabella](allineamenti/progetti.md).", ""]
    for p in f["scala"]:
        conta = lambda s: sum(x["segno"] == s for x in p["pezzi"])
        if p["tipo"] == "finito":
            come = "finito"
        elif p["tipo"] == "fermo":
            come = "fermo" + (": " + in_breve(piano_testo(p["nota"]), 160) if p["nota"] else "")
        else:
            adesso = [x["nome"] for x in p["pezzi"] if x["segno"] == "adesso"]
            come = ("si lavora a: " + ", ".join(adesso) if adesso else "niente in lavorazione") + f"; da fare {conta('manca')}, fatti {conta('fatto')}" + (f", fermi {conta('fermo')}" if conta("fermo") else "")
        r.append(f"- **{p['titolo']}** · {come}")
    if f["coda"]:
        r += ["", "In pausa e in coda: " + ", ".join(x["titolo"] for x in f["coda"]) + "."]
    voci = f["macchine"]["voci"]
    elenco = lambda stato, quante=10: ", ".join([v["nome"] for v in voci if v["stato"] == stato][:quante]) + (" e altre" if sum(v["stato"] == stato for v in voci) > quante else "")
    r += ["", "## Macchine", "", f"Il narratore ne ricorda {f['macchine']['vive']} su {f['macchine']['tutte']} ([conto, scadenze e proposta per Aron](allineamenti/manutenzione.md))."]
    for stato, nome in (("assente", "Non trovate da Aron"), ("scaduta", "Scadute in casa"), ("fuori", "Scadute fuori casa"), ("domani", "Scadono domani")):
        if any(v["stato"] == stato for v in voci):
            r.append(f"- {nome}: {elenco(stato)}.")
    casi = d["ratiba"]
    di = lambda tipo: [pulito(c["nome"]) for c in casi if c["tipo"] == tipo]
    r += ["", "## Ratiba", "", "Da [segnalazioni](allineamenti/segnalazioni.md): "
          + "; ".join(f"{nome} {len(di(tipo))}" + (" (" + ", ".join(di(tipo)) + ")" if di(tipo) and tipo != "risolto" else "")
                      for tipo, nome in (("da mandare", "da mandare"), ("mandato", "mandati, in attesa di risposta"), ("aperto", "aperti senza testo"), ("risolto", "risolti"))) + "."]
    r += ["", "---", "", "[Attese](attese.md) · [Progetti](allineamenti/progetti.md) · [Scorte e rese](allineamenti/scorte.md) · [Manutenzione](allineamenti/manutenzione.md) · "
          "[Drone163](allineamenti/drone163.md) · [Decisioni](allineamenti/decisioni.md) · [Giro](operativa/giro.md) · [Atlas oggi](https://hategerms.github.io/Avasta-Ironhaven/)", "",
          "L'ultima versione scritta a mano, della Midnight del 28 dicembre 2026, resta nella [cronologia](https://github.com/HateGerms/Avasta-Ironhaven/blob/00d34c1/stato.md)."]
    return "\n".join(r) + "\n"


def unica(f):
    """La pagina in un file solo, con stile e dati dentro: per guardarla senza pubblicare niente."""
    h = (PAGINA / "index.html").read_text(encoding="utf-8")
    foglio_stile, programma = '<link rel="stylesheet" href="pagina.css">', '<script type="module" src="pagina.js"></script>'
    assert h.count(foglio_stile) == 1 and h.count(programma) == 1, "index.html non ha più le righe di pagina.css e pagina.js"
    h = "".join(r for r in h.splitlines(keepends=True) if not re.search(r'rel="(manifest|icon|apple-touch-icon)"', r))  # il file unico non ha altri file accanto
    h = h.replace(foglio_stile, "<style>\n" + (PAGINA / "pagina.css").read_text(encoding="utf-8") + "</style>")
    return h.replace(programma, '<script type="application/json" id="dati">' + json.dumps(f, ensure_ascii=False).replace("</", "<\\/") + "</script>\n"
                     '<script type="module">\n' + (PAGINA / "pagina.js").read_text(encoding="utf-8") + "</script>")


def scrivi(con_unica=False):
    d = dati()
    f = foglio(d)
    guasti = controlla(f, d["piano"]) + incoerenze(d) + coerenza(d["turno"]) + diari()
    if guasti:
        sys.exit("docs/dati.json e stato.md non toccati, i dati hanno un guasto:\n- " + "\n- ".join(guasti))
    (PAGINA / "dati.json").write_text(json.dumps(f, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    (RADICE / "stato.md").write_text(stato_md(d, f), encoding="utf-8")
    print("docs/dati.json:", f["turno"]["id"], "risolto,", f["prossimo"]["id"], "in arrivo,", (PAGINA / "dati.json").stat().st_size, "byte")
    print("stato.md: riscritto dai file del giro,", (RADICE / "stato.md").stat().st_size, "byte")
    if con_unica:
        (PAGINA / "unica.html").write_text(unica(f), encoding="utf-8")
        print("docs/unica.html:", (PAGINA / "unica.html").stat().st_size, "byte")


if __name__ == "__main__":
    scrivi("--unica" in sys.argv)
