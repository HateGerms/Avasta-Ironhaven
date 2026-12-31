"""I dati della pagina «Atlas oggi» («Atlas Today»), il resoconto per il telefono di Davide. Elaborazione locale, senza rete.

La pagina è fissa e sta su git, in docs/ (la cartella che GitHub mostra come sito): index.html, pagina.css, pagina.js. A ogni turno cambia solo
docs/dati.json, che questo programma riscrive dai file del giro: registri, piano, letture, attese, progetti, scorte,
segnalazioni, manutenzione (operativa/pagina.md).

La pagina è in inglese (Davide, 29 dicembre 2026). Qui non si traduce niente: i testi che ci vanno nascono in inglese nei
file del giro, scritti una volta sola, e `lingua` ferma la chiusura se uno è rimasto in italiano. Un turno si nomina
sempre «Midnight of Dec 29» (piano.NOMINATO): è il «quando» di un passo e di un'attesa.

Dagli stessi file scrive anche stato.md, il riassunto per chi fa il giro: lo stato non si scrive a mano, così non
può dire una cosa diversa dalle pagine che tengono i fatti (operativa/dove.md, Davide, 28 dicembre 2026).

    python3 strumenti/pagina.py            riscrive docs/dati.json e stato.md
    python3 strumenti/pagina.py --unica    in più docs/unica.html, un file solo da guardare senza pubblicare niente

È il passo che chiude il giro. Se i dati hanno un guasto, se le pagine scritte a mano non stanno in piedi (attese
scadute o fuori forma, rimandi morti, tabelle non aggiornate al turno, una quantità di scorta scritta nei progetti
invece che nelle scorte, un testo della pagina rimasto in italiano) o se i diari della manutenzione e dei
componenti non sono in ordine, non tocca niente e dice che cosa sistemare.
"""
import csv
from datetime import datetime, timedelta
import hashlib
import json
from pathlib import Path
import re
import sys
import traceback
from zoneinfo import ZoneInfo

import componenti
import manutenzione as m
import piano as spunte

RADICE = Path(__file__).resolve().parents[1]
PAGINA = Path(__file__).resolve().parents[1] / "docs"  # la pagina fissa: non segue RADICE nelle prove
FORMA = 3  # il numero della forma di dati.json, uguale in pagina.js: cambia quando cambiano le chiavi
DUBLINO = ZoneInfo("Europe/Dublin")
TURNO = re.compile(r"\d{4}-\d\d-\d\d_\d\d")
ORDINE = ["Vera", "Nyx", "Iris", "Julia", "Varrik", "Aeryth", "Drogath", "Nymeris", "Gromm", "Baldrik", "Durin"]
FASI = {"02": "Pre-dawn", "06": "Morning", "10": "Noon", "14": "Afternoon", "18": "Evening", "22": "Midnight"}
# I mesi in italiano servono a stato.md e ai messaggi per chi fa il giro; quelli della pagina stanno in piano.py.
MESI = ["gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio", "agosto", "settembre", "ottobre",
        "novembre", "dicembre"]
# Il segno all'inizio di ogni «Stato» in progetti.md.
SEGNI = {"✅": "fatto", "🔄": "adesso", "⬜": "manca", "⏸": "fermo", "⏹": "fermo"}
ESITI = {"❌": ("no", "non riuscito"), "⚠️": ("parte", "in parte"), "✅": ("ok", "riuscito")}  # le parole servono a stato.md
ARTICOLI = {"Midnight": "la ", "Afternoon": "l'", "Evening": "l'"}
# La pagina è pubblica: nessun indirizzo email nei dati. Nei messaggi per Ratiba sta il segnaposto, e l'indirizzo
# lo mette la pagina dal telefono di Davide (operativa/pagina.md).
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
SEGNAPOSTO = "[account email]"


# --- lettura dei file del giro ---

def leggi(percorso):
    """Il testo di un file del repo, vuoto se non c'è. In una pagina .md una riga di tabella rientrata («  | a | b |»)
    torna a margine: così la leggono tutti allo stesso modo, chi controlla e chi scrive la pagina."""
    p = RADICE / percorso
    testo = p.read_text(encoding="utf-8") if p.exists() else ""
    return re.sub(r"(?m)^[ \t]+(?=\|)", "", testo) if str(percorso).endswith(".md") else testo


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
    for segno_, parola in (("✅", "✓"), ("⚠️", "partly"), ("❌", "failed"), ("❗", "")):
        testo = testo.replace(segno_, parola)
    return re.sub(r"  +", " ", testo).strip()


def piano_testo(testo):
    """Solo le parole, senza markdown: per i titoli brevi e la ricerca."""
    return re.sub(r"\*\*|`", "", pulito(testo))


def messaggio(testo):
    """Un messaggio da copiare così com'è: restano il **grassetto** e gli a capo, che nella tabella sono scritti <br>."""
    return re.sub(r"[ \t]*<br\s*/?>[ \t]*", "\n", pulito(testo))


SENZA_BARRA = "le manca la barra dritta all'inizio, e così resta fuori dalla tabella"
TESTE_PROGETTI = ["Pezzo", "Chi", "Serve", "Stato"]
TESTE_REGISTRO = ["Chi", "Ordine", "Che cosa è successo", "Numeri", "Segno"]


def celle(r):
    return [c.strip() for c in re.split(r"(?<!\\)\|", r.strip().strip("|"))]


def tabelle_e_resti(testo):
    """Le tabelle del testo come le legge il programma, [(intestazione, [(numero di riga, celle)])], e le righe che
    sembrano di tabella ma non vengono lette, [(numero di riga, perché)]: una tabella senza la riga di trattini, una
    riga con una cella in più o in meno, una riga staccata dalla sua tabella. Una riga vuota in mezzo non spezza la
    tabella, due sì. È il solo posto dove le tabelle si leggono: chi controlla vede le stesse righe di chi scrive la pagina."""
    lette, perse, righe = [], [], testo.splitlines()  # di ogni tabella: (intestazione, righe, numero di riga dell'intestazione)
    trattini = lambda r: bool(re.match(r"^\|[\s:|-]+\|$", r.strip()))
    i = 0
    while i < len(righe):
        if righe[i].startswith("|") and not trattini(righe[i]) and i + 1 < len(righe) and trattini(righe[i + 1]):
            teste, corpo, j = celle(righe[i]), [], i + 2
            while j < len(righe) and (righe[j].startswith("|") or (not righe[j].strip() and righe[j + 1:j + 2] and righe[j + 1].startswith("|"))):
                if righe[j].startswith("|") and j + 1 < len(righe) and trattini(righe[j + 1]):
                    break  # comincia un'altra tabella
                if righe[j].startswith("|") and not trattini(righe[j]):
                    c = celle(righe[j])
                    if len(c) == len(teste):
                        corpo.append((j + 1, c))
                    else:
                        perse.append((j + 1, f"ha {len(c)} celle e la sua tabella ne ha {len(teste)} ({' | '.join(teste)}). Una barra dritta dentro una cella si scrive \\|"))
                j += 1
            if j < len(righe) and righe[j].strip() and not righe[j].startswith("|") and re.search(r"(?<!\\)\|", righe[j]) and len(celle("|" + righe[j])) == len(teste):
                perse.append((j + 1, SENZA_BARRA))  # ha le celle della tabella ma non comincia con la barra: resterebbe fuori
            lette.append((teste, corpo, i + 1))
            i = j
        else:
            if righe[i].startswith("|") and not trattini(righe[i]):
                perse.append((i + 1, "non ha sopra un'intestazione con la sua riga di trattini, oppure due righe vuote la staccano dalla tabella"))
            i += 1
    return lette, perse


def tabelle(testo):
    """Tutte le tabelle del testo: liste di dizionari intestazione -> cella."""
    return [[dict(zip(teste, c)) for _, c in corpo] for teste, corpo, _ in tabelle_e_resti(testo)[0]]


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
    primo = re.split(r"(?<=\D)[;:](?=\s)|(?<=[^\d.])\.(?=\s|$)|(?<=\d)\.(?=\s+[A-Z]|$)", testo.strip())[0].strip()
    return primo if len(primo) <= limite else primo[:limite - 1].rsplit(" ", 1)[0] + "…"


def righe_esiti(t):
    """Le righe degli esiti nel registro di un turno, come sono scritte: quelle delle tabelle con «Chi» e «Segno»."""
    return [r for tab in tabelle(leggi(f"registri/{t}.md")) for r in tab if "Chi" in r and "Segno" in r]


def esiti(t):
    per_chi = {r["Chi"]: r for r in righe_esiti(t)}
    return [per_chi[n] for n in ORDINE if n in per_chi]


def segno(stato):
    """Il segno della riga; senza segno si legge dalle parole."""
    s = stato.strip()
    for k, v in SEGNI.items():
        if s.startswith(k):
            return v
    if re.match(r"\W*(Da fare|Mai |Dopo )", s):
        return "manca"
    return "fermo" if re.match(r"\W*Ferm", s) else "adesso"


CODE = {"In coda": "prossimo", "In pausa": "fermo"}  # le due liste in fondo a progetti.md: che cosa viene dopo, e che cosa aspetta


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
                      testo=re.sub(r"^(?:✅|🔄|⬜|⏸️?|⏹️?)\s*", "", r.get("Stato", "").strip())) for tavola in tab for r in tavola]
        finito = "Project finished" in corpo or any(x.startswith("**Finished") for x in nota)
        fuori.append(dict(titolo=mm.group(2), obiettivo=ob.group(1) if ob else "", pausa=pausa.group(1) if pausa else "",
                          nota=nota[0] if nota and not tab else "", pezzi=pezzi,
                          tipo="fermo" if pausa else "finito" if finito else "attivo"))
    fuori.sort(key=lambda p: ordine.index(p["titolo"]) if p["titolo"] in ordine else 99)
    coda = [dict(titolo=a, testo=b, tipo=tipo) for titolo, tipo in CODE.items() for a, b in
            re.findall(r"(?m)^- \*\*(.+?)\*\* · (.+)$", sezione(testo, titolo))]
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


def righe_di_davide():
    """La sezione «In attesa di Davide» come la leggono sia la pagina sia il controllo: (le voci col trattino, le righe
    che non sono né una voce né «Niente.», tutte le righe non vuote). Una voce rientrata è una voce."""
    sue = [x.strip() for x in sezione(leggi("attese.md"), "In attesa di Davide").splitlines() if x.strip()]
    return [x[2:].strip() for x in sue if x.startswith("- ")], [x for x in sue if not x.startswith("- ") and x != "Niente."], sue


def aspettano():
    """Le voci di «In attesa di Davide», divise fra quelle su Ratiba e le altre."""
    righe = righe_di_davide()[0]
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


# --- le scorte: la casa delle quantità (operativa/dove.md) ---

TESTE_SCORTE = ["Voce", "Quanto", "Dettagli", "Fonte", "Per cosa"]
TESTE_RESE = ["Lavoro", "Resa", "Fonte"]
CORTO = 24  # caratteri di «Quanto»: sulla pagina sta sulla riga chiusa, accanto al nome
ALIENI, FINITE = "Alien Tech", "Used up"


def per_categoria(titolo, teste):
    """Una sezione di scorte.md divisa nelle sue categorie, i titoli con ###: [(categoria, [righe])], nell'ordine del
    file. Se sotto un titolo l'intestazione è ripetuta a metà, le righe dopo non si perdono."""
    pezzi = re.split(r"(?m)^### +(.+?)[ \t]*$", sezione(leggi("allineamenti/scorte.md"), titolo))
    leggi_ = lambda corpo: [dict(zip(t_, c)) for t_, righe, _ in tabelle_e_resti(corpo)[0] if t_ == teste for _, c in righe]
    return [(nome, leggi_(corpo)) for nome, corpo in zip([""] + pezzi[1::2], pezzi[::2]) if nome or leggi_(corpo)]


def alieni():
    """I pezzi alieni uno per uno, dal catalogo e dal diario dei componenti (strumenti/componenti.py): nelle scorte non si
    riscrivono. Di ognuno il gruppo, chi lo tiene se non è Baldrik, e l'ultima volta che è stato esaminato."""
    if not (RADICE / componenti.CATALOGO).exists():
        return []
    catalogo = componenti.catalogo(RADICE)
    visti, gruppi = componenti.stato(catalogo, componenti.diario(RADICE)), {}
    for r in catalogo:
        gruppi.setdefault(r["gruppo"], []).append(dict(nome=r["nome"][:1].upper() + r["nome"][1:], chi="" if r["chi"] == "Baldrik" else r["chi"],
                                                       visto=spunte.nome_turno(visti[r["id"]][0]) if visti[r["id"]][0] else ""))
    return [dict(nome=g, pezzi=p) for g, p in gruppi.items()]


def scorte(t):
    """Le scorte e le rese di allineamenti/scorte.md, per categoria, come le mostra la pagina. Una voce col «Quanto» a 0
    passa in fondo, in «Used up»; sotto «Alien Tech» c'è anche il catalogo dei componenti. `nuova` segna le voci la cui
    fonte nomina il turno `t` («Vera to Kacia, Midnight of Dec 28»): sono quelle aggiornate all'ultimo turno."""
    senza = lambda x: pulito(x).strip("—- ")
    voce = lambda r: dict(voce=pulito(r["Voce"]), quanto=pulito(r["Quanto"]), dettagli=senza(r["Dettagli"]), fonte=senza(r["Fonte"]), per=senza(r["Per cosa"]),
                          nuova=spunte.nomina(r["Fonte"], t))
    categorie = [(nome, [voce(r) for r in righe]) for nome, righe in per_categoria("Scorte", TESTE_SCORTE)]
    gruppi = [dict(nome=nome, voci=[x for x in voci if x["quanto"] != "0"]) for nome, voci in categorie]
    catalogo = alieni()
    if catalogo:
        if not any(g["nome"] == ALIENI for g in gruppi):
            gruppi.append(dict(nome=ALIENI, voci=[]))
        next(g for g in gruppi if g["nome"] == ALIENI)["catalogo"] = catalogo
    carenze = re.search(r"(?m)^\*\*(Shortages[^*\n]*)\*\* · (.+)$", sezione(leggi("allineamenti/scorte.md"), "Scorte"))
    return dict(gruppi=[g for g in gruppi if g["voci"] or g.get("catalogo")], finite=[x for _, voci in categorie for x in voci if x["quanto"] == "0"],
                carenze=dict(titolo=pulito(carenze.group(1)), testo=pulito(carenze.group(2))) if carenze else None,
                rese=[dict(nome=nome, voci=[dict(lavoro=pulito(r["Lavoro"]), resa=pulito(r["Resa"]), fonte=senza(r["Fonte"])) for r in righe])
                      for nome, righe in per_categoria("Rese per turno", TESTE_RESE) if righe])


def tutte_le_scorte(s):
    """Le voci delle scorte in fila, comprese quelle finite."""
    return [x for g in s["gruppi"] for x in g["voci"]] + s["finite"]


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
    richieste = {}  # turno -> personaggio -> la riga breve dell'ordine che aveva
    for f in turni_in("piani", "json")[-8:]:
        p = json.loads(leggi(f"piani/{f}.json"))
        for i, x in enumerate(p.get("destinazioni", [])):
            richieste[x] = {n: v[i] for n, v in p.get("in_breve", {}).items() if i < len(v) and v[i]}
    return dict(turno=t, piano=piano, richieste=richieste, prossimi=prossimi, passati=recenti, esiti={x: esiti(x) for x in recenti}, lettura=lettura,
                progetti=lavori, coda=coda, aspettano=aspettano(), ratiba=ratiba(), attese=attese(), scorte=scorte(t),
                beni=m.ricostruisci(elenco, eventi), oggi=m.oggi(eventi[-1]["turno"]), nomi=m.nomi(RADICE))


# --- i dati della pagina ---

def ordine(d, n, i):
    """L'ordine di un personaggio per la casella i: la riga breve e il testo che va sul sito."""
    testi, brevi = d["piano"]["testi"].get(n) or [], d["piano"].get("in_breve", {}).get(n) or []
    return (brevi[i] if i < len(brevi) else "") or "", testi[i] if i < len(testi) else None


def abitante(d, n, i, x):
    """Che cosa fa un abitante nel turno x, casella i: la riga breve di chi ha scritto gli ordini. Senza un incarico lo dice."""
    righe = d["piano"].get("in_breve", {}).get(n) or []
    return dict(turno=x, breve=(righe[i] if i < len(righe) else "") or ("Asleep" if x.endswith("_02") else "No job this turn"))


def esito(r, richiesta=""):
    """Una riga d'esito: che cosa si era chiesto, com'è andata, il numero, e per ciò che non è riuscito la frase da sapere."""
    c = ESITI.get(r["Segno"].strip(), ("parte",))[0]
    racconto = pulito(r.get("Che cosa è successo", ""))
    forte = re.findall(r"\*\*(.+?)\*\*", racconto)
    if not forte and c != "ok":  # senza grassetto, la prima frase che dice che cosa manca o non è andato
        forte = [x.strip(" .;:") for x in re.split(r"(?<=[.;:])\s+", piano_testo(racconto))
                 if re.search(r"\b(not|no|never|missing|left|remains?|still|yet|without|too|instead|only|fail\w*)\b|n't\b", x, re.I)][:1]
        forte = [x[:1].upper() + x[1:] for x in forte]
    chiesto = piano_testo(r.get("Ordine", ""))
    return dict(chi=r["Chi"], segno=c, chiesto=chiesto, richiesta=richiesta or chiesto, numeri=piano_testo(r.get("Numeri", "")).strip("— "),
                racconto=racconto, nota="" if c == "ok" else " ".join(forte) if forte else in_breve(piano_testo(racconto), 160))


def dove_nomina(turno, testo):
    """Dove un testo nomina quel turno («Pre-dawn of Dec 30»), o -1."""
    return next((mm.start() for mm in spunte.NOMINATO.finditer(testo) if mm.group(0) == spunte.nome_turno(turno)), -1)


def momento(testo, fatto, prossimo):
    """Il turno a cui le parole legano un passo, e come è scritto: quando è stato fatto, oppure il primo turno previsto da
    adesso in poi. L'anno non è scritto: vale il più vicino a oggi."""
    base, visti = quando(prossimo).replace(tzinfo=None), []
    for mm in spunte.NOMINATO.finditer(testo):
        giorni = []
        for anno in (base.year - 1, base.year, base.year + 1):
            try:
                giorni.append(datetime(anno, spunte.MESI.index(mm.group(2)) + 1, int(mm.group(3))))
            except ValueError:  # un giorno che in quel mese non c'è: non è un turno
                pass
        if giorni:
            vicino = min(giorni, key=lambda x: abs(x - base))
            visti.append((f"{vicino:%Y-%m-%d}_" + next(k for k, v in FASI.items() if v == mm.group(1)), mm.group(0)))
    if fatto:  # un passo fatto è stato fatto in un turno già girato: un turno futuro nominato dopo è un'altra cosa
        return next((x for x in visti if x[0] < prossimo), ("", ""))
    return min((x for x in visti if x[0] >= prossimo), default=("", ""))


def passo(x, prossimo):
    """Un gradino della scala: nome, segno, il turno (quando si sa) e in una riga che cosa si fa o si è fatto."""
    testo, (turno, q) = pulito(x["testo"]), momento(x["testo"], x["segno"] == "fatto", prossimo)
    riga = piano = piano_testo(testo)  # senza grassetto: «**Morning of Dec 29: first charge**» e «**Morning of Dec 29** Fabbro smelts» si leggono come gli altri
    da = re.search(rf"(?:^|[.;]\s+){re.escape(q)}(?!\d)(?:[^:.;]{{0,30}}:)?\s*", piano) if q else None
    if da and (da.start() == 0 or x["segno"] != "fatto"):
        riga = piano[da.end():]  # la frase comincia col nome del turno, con o senza i due punti
    elif q and x["segno"] != "fatto":  # il turno è nominato dentro una frase: vale quella frase
        k = max(piano.find(q), 0)
        inizio = max(piano.rfind(". ", 0, k), piano.rfind("; ", 0, k))
        riga = piano[inizio + 2 if inizio >= 0 else 0:]
    return dict(nome=pulito(x["nome"]), segno=x["segno"], turno=turno, corto=in_breve(riga[:1].upper() + riga[1:], 130), testo=testo)


def macchine(d, casi):
    """Le macchine che il narratore deve continuare a nominare: viva, in scadenza, scaduta, fuori dalle mura, non trovata.
    Il gruppo è la categoria sulla pagina e viene da allineamenti/nomi.csv, come l'ordine delle categorie; `vista` è l'ultima volta che il narratore l'ha nominata."""
    oggi, per_ratiba, voci = d["oggi"], {c["chiave"]: c["tipo"] for c in casi if c["chiave"]}, []
    for k, b in m.seguite(d["beni"]).items():
        scade = m.scadenza(b)
        giorni = (scade - oggi).days if scade else None
        if b["assenza"]:
            stato, dettaglio = "assente", f"Aron can't find it: {spunte.nome_turno(b['assenza'])}"
        elif m.viva(b, oggi):
            stato, dettaglio = ("domani", "expires tomorrow") if giorni == 1 else ("viva", f"{giorni} days left")
        else:
            stato = "fuori" if b["accesso"] in m.FUORI else "scaduta"
            dettaglio = "never named" if giorni is None else "expired today" if giorni == 0 else "expired yesterday" if giorni == -1 else f"expired {-giorni} days ago"
        ultima = b["menzione"]
        voci.append(dict(nome=b["bene"], gruppo=d["nomi"].get(k, {}).get("gruppo") or "Other", stato=stato, dettaglio=dettaglio,
                         vista="" if ultima == "?" else spunte.nome_turno(ultima) if len(ultima) > 10 else f"{spunte.MESI[int(ultima[5:7]) - 1]} {int(ultima[8:10])}", ratiba=per_ratiba.get(k, "") if b["assenza"] else ""))
    ordine_ = list(dict.fromkeys(r["gruppo"] for r in d["nomi"].values()))
    voci.sort(key=lambda v: ordine_.index(v["gruppo"]) if v["gruppo"] in ordine_ else len(ordine_))
    return dict(vive=sum(v["stato"] in ("viva", "domani") for v in voci), tutte=len(voci), voci=voci)


def impronta():
    """L'impronta del disegno. Sta nei dati: un'app rimasta aperta sul telefono vede che è cambiata e si ricarica da sola."""
    return hashlib.sha256(b"".join((PAGINA / f).read_bytes() for f in ("index.html", "pagina.css", "pagina.js"))).hexdigest()[:12]


def foglio(d):
    """Tutto ciò che la pagina mostra, in parole semplici: è il contenuto di docs/dati.json."""
    t = d["turno"]
    prossimo = d["prossimi"][0][1] if d["prossimi"] else (quando(t) + timedelta(hours=4)).strftime("%Y-%m-%d_%H")
    persone = []
    for n in ORDINE:
        ordini = [dict(turno=x, breve=breve, testo=testo) for x, (breve, testo) in ((x, ordine(d, n, i)) for i, x in d["prossimi"]) if testo]
        persone.append(dict(nome=n, salute=(d["lettura"].get(n) or {}).get("salute") or "", ordini=ordini))
    turni = [dict(id=x, nome=fase(x), arriva=False, esiti=[esito(r, d["richieste"].get(x, {}).get(r["Chi"], "")) for r in d["esiti"][x]]) for x in d["passati"]]
    turni += [dict(id=x, nome=fase(x), arriva=True, esiti=[]) for _, x in d["prossimi"]]
    # le attese: che cosa è successo finora e che cosa ci si aspetta dal turno che arriva
    aspettative, dal_turno = [], lambda t_, testo, i: re.sub(rf"^{re.escape(spunte.nome_turno(t_))}[^:.;]{{0,30}}:\s*", "", testo[i:]) if i >= 0 else testo
    for a in d["attese"]:
        testo = pulito(a["testo"])
        i = dove_nomina(prossimo, testo)
        # se non parla del turno che arriva va in calendario, riassunta da ciò che dice per la fase in cui scade
        ora = dal_turno(prossimo, testo, i) if i >= 0 else dal_turno(a["turno"], testo, dove_nomina(a["turno"], testo))
        aspettative.append(dict(titolo=pulito(a["titolo"]), chi=pulito(a["chi"]), origine=pulito(a["origine"]), turno=a["turno"], prossimo=i >= 0,
                                corto=in_breve(piano_testo(ora[:1].upper() + ora[1:]), 150), ora=ora[:1].upper() + ora[1:],
                                finora=testo[:i].strip() if i > 0 else ""))
    casi = d["ratiba"]
    messaggi = [messaggio(c["testo"]) for c in casi if c["tipo"] == "da mandare" and c["testo"]]
    domande = [re.sub(r"^Message to Ratiba:\s*|\s*Text ready in (\[[^\]]+\]\([^)]*\)|[^.]*)\.", "", x) for x in d["aspettano"][0]]
    scala = [dict(titolo=pulito(p["titolo"]), tipo=p["tipo"], obiettivo=pulito(p["obiettivo"]), nota=pulito(p["pausa"] or p["nota"]),
                  pezzi=[passo(x, prossimo) for x in p["pezzi"]]) for p in d["progetti"]]
    return dict(
        forma=FORMA, pagina=impronta(), turno=dict(id=t, nome=fase(t)),
        prossimo=dict(id=prossimo, nome=fase(prossimo), quando=quando(prossimo).isoformat(),
                      giro=(quando(t) + timedelta(hours=4, minutes=35)).isoformat()),
        persone=persone, abitanti=[dict(nome=n, ordini=[abitante(d, n, i, x) for i, x in d["prossimi"]]) for n in spunte.RESIDENTI],
        turni=turni, attese=aspettative,
        # una domanda su Ratiba senza un messaggio pronto resta fra le cose che aspettano Davide, in cima
        tocca=[pulito(x) for x in d["aspettano"][1]] + ([] if messaggi else [pulito(x) for x in d["aspettano"][0]]),
        scala=scala, coda=[dict(titolo=pulito(x["titolo"]), testo=pulito(x["testo"]), tipo=x["tipo"]) for x in d["coda"]],
        scorte=d["scorte"], macchine=macchine(d, casi),
        ratiba=dict(domande=[pulito(x[:1].upper() + x[1:]) for x in domande] if messaggi else [], messaggi=messaggi,
                    **{chiave: [pulito(c["nome"]) for c in casi if c["tipo"] == tipo]
                       for chiave, tipo in (("mandati", "mandato"), ("aperti", "aperto"), ("risolti", "risolto"))}))


def controlla(f, del_piano=None):
    """Che cosa non va nei dati, in parole. Lista vuota: la pagina li può mostrare. Col piano da cui vengono gli
    ordini si guarda anche che siano stati riletti dal server e che ognuno abbia la sua riga breve, scritta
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
        guasti += [f"righe brevi degli ordini · {x}" for x in righe[:3]]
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
    senza = [p["nome"] for p in f["persone"] if not any(o["turno"] == f["prossimo"]["id"] and o["testo"] for o in p["ordini"])]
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
    guasti += [f"coda, «{x['titolo']}»: tipo «{x['tipo']}»" for x in f["coda"] if x["tipo"] not in CODE.values()]
    guasti += [f"macchina «{v['nome']}»: stato «{v['stato']}»" for v in f["macchine"]["voci"] if v["stato"] not in ("viva", "domani", "scaduta", "fuori", "assente")]
    return guasti


# Da dove viene ogni parte della pagina: per dire a chi fa il giro dove correggere.
FONTI = {"persone": "piani, righe brevi", "abitanti": "piani, righe brevi degli abitanti", "turni": "registri, tabella degli esiti (o righe brevi del piano)", "attese": "attese.md", "tocca": "attese.md, «In attesa di Davide»",
         "scala": "allineamenti/progetti.md", "coda": "allineamenti/progetti.md", "scorte": "allineamenti/scorte.md", "macchine": "allineamenti/beni.csv e nomi.csv",
         "ratiba": "allineamenti/segnalazioni.md"}
SEGNI_DEI_DATI = ("id", "segno", "tipo", "stato", "turno")  # parole che legge il programma, non Davide


def lingua(f):
    """I testi della pagina rimasti in italiano, o che nominano un turno in una forma che nessun programma riconosce:
    [dove, che cosa]. La pagina è in inglese (Davide, 29 dicembre 2026) e si corregge il file da cui viene il testo."""
    guai = []

    def guarda(parte, x, chiave=""):
        if isinstance(x, dict):
            for k, v in x.items():
                if k not in SEGNI_DEI_DATI and (parte, k) not in (("macchine", "ratiba"), ("persone", "testo")):  # il testo che va sul sito lo guarda check.py
                    guarda(parte, v, k)
        elif isinstance(x, list):
            for v in x:
                guarda(parte, v, chiave)
        elif isinstance(x, str) and x:
            parola, storto = spunte.in_italiano(x), spunte.STORTO.search(x)
            if parola:
                guai.append(f"{FONTI[parte]}: la pagina è in inglese, e qui c'è «{parola}»: «{x[:90]}»")
            elif storto:
                guai.append(f"{FONTI[parte]}: «{storto.group(0)}» non si riconosce. Un turno si scrive «{spunte.nome_turno(f['turno']['id'])}»: «{x[:90]}»")

    for parte in FONTI:
        guarda(parte, f[parte])
    guai = list(dict.fromkeys(guai))
    return guai[:8] + ([f"altri {len(guai) - 8} testi della pagina da correggere allo stesso modo"] if len(guai) > 8 else [])


def incoerenze(d):
    """Lo stesso fatto scritto in due file che non dicono più la stessa cosa: in attese.md una voce di
    «In attesa di Davide» dice che c'è un testo pronto per Ratiba, ma in segnalazioni.md nessun caso è da mandare.
    Senza questo controllo «Tocca a te» continuerebbe a chiedere un invio già fatto."""
    pronti = [c for c in d["ratiba"] if c["tipo"] == "da mandare" and c["testo"]]
    promessi = [x for x in d["aspettano"][0] if "Text ready" in x]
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


# --- le quantità stanno nelle scorte: nei progetti non si ripetono (Davide, 29 dicembre 2026) ---

PAROLE_NUMERO = "two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty".split()
MISURE = ("mm cm m km meters meter kilometers kilometer degrees degree amperes ampere amps volts volt liters liter hours hour minutes minute "
          "turns turn days day steps step times tests starts stops").split()
# parole che contano una scorta, qualunque cosa sia: «6 jars», «2 loads», «19 lb»
UNITA = "jars jar loads load lb pounds pound oz ounces ounce sacks sack ingots ingot skeins skein bundles bundle bricks brick bandages".split()
# parole che la contano solo se dopo viene una voce: «19 meters of line», «24 bars of steel»; «two bars» da solo no
UNITA_DI = "meters meter m bars bar containers container vessels vessel crates crate rolls roll baskets basket batches batch spools spool".split()
# dopo un numero da solo, nello stato di un pezzo che porta il nome di una scorta: «64 valid», «36 in the crate»
DOPO = ("already in on at from inside still valid loaded made ready finished done fired raw good new left more remain remained stay counted stored").split()
GENERICHE = {"parts", "pieces", "supplies", "materials", "tools"}  # nomi di una voce che non dicono che cos'è
NUMERO = (r"(?<![\w.,#/-])(?:\d+(?:[.,]\d+)?(?:\s?-\s?\d+(?:[.,]\d+)?)?|(?:" + "|".join(PAROLE_NUMERO) + r"))(?![\w°ª%]|[.,]\d)")
CIRCA = r"(?:(?:about|around|at least|another|more than|up to|only|all|some|the)\s+)*$"
BISOGNO = re.compile(r"\b(?:needs?|needed|needing|requires?|required|takes?|wants?|calls? for|enough for|must have)\s+" + CIRCA, re.I)
# com'è fatta una cosa o quanto tiene, non quante ce ne sono: «a kiln for 40 bricks», «it holds 40 bricks», «a capacity of 40 bricks»
COM_E_FATTA = re.compile(r"\b(?:for|holds?|fits?|capacity of|room for)\s+" + CIRCA, re.I)
IN_MEZZO = r"(?:(?!(?:and|or|of|for|in|on|at|with|from|to|the|by|as|is|are)\b)[\w.-]+\s+){0,2}?"  # «18 good fired bricks»


def testa(nome, prima=False):
    """La parola che dice che cos'è una cosa: «Loaded copper primers» → primers, «Jars with lids» → jars. In inglese è
    l'ultima, prima di ciò che la precisa. Con `prima`, la prima parola del nome: «Crates all alike» → crates."""
    parole = re.findall(r"[A-Za-z][A-Za-z-]*", re.split(r",|\(|\b(?:with|for|in|of|from|on)\b", piano_testo(nome))[0])
    return (parole[0 if prima else -1].lower() if parole else "")


def nomi_scorte(testo=None):
    """La parola che dice che cos'è ogni voce delle «Scorte»: firebricks, barrels, soda. Accanto, le voci che si chiamano
    così. Una voce che finisce con una parola che si conta si trova anche da lì: «firebricks» anche come «bricks»."""
    nomi = {}
    for tab in tabelle(sezione(leggi("allineamenti/scorte.md") if testo is None else testo, "Scorte")):
        for r in tab:
            voce = piano_testo(r.get("Voce", ""))
            nome = testa(re.split(r"\band\b", voce)[0])
            for n in ({nome} | {u for u in UNITA if nome.endswith(u)}) - GENERICHE - {""}:
                nomi.setdefault(n, []).append(voce)
    return nomi


def nudo(testo):
    """Un testo senza ciò che ha cifre ma non è una quantità: rimandi, codice, frasi citate dal racconto, ore, date."""
    s = re.sub(r"(?s)<!--(\w+)-->.*?<!--/\1-->", " ", testo)
    s = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", s)
    s = re.sub(r"`[^`]*`", " ", s)
    s = re.sub(r'[📜📝🗣]\s*"[^"]*"', " § ", s)
    s = re.sub(r"\b\d{1,2}:\d\d\b", " § ", s).replace("**", "")
    s = re.sub(r"\b(?:" + "|".join(spunte.MESI) + r")[a-z]*\.? \d{1,2}\b(?:, \d{4}\b)?", " § ", s)
    return re.sub(r"\s+", " ", s)


def quantita(testo, nomi, del_nome=False):
    """Le quantità di scorta scritte in un testo: [(frase, voci a cui può riferirsi)]. Una quantità è un numero davanti al
    nome di una voce che si conta («18 fired bricks», «two barrels»), davanti a una parola che conta le scorte («6 jars of
    soda», «2 loads»), o davanti a una misura di una voce («19 meters of line»). `del_nome`: il testo è lo stato di un pezzo
    che porta il nome di una voce, e lì lo è anche un numero da solo («64 valid», «36 in the crate»).
    Non lo sono le misure, le date, le ore, quanto ne serve («it needs 40 bricks»), com'è fatta una cosa o quanto tiene
    («a 25 lb sack», «a kiln for 40 bricks»), il nome di una cosa («motor 8») e in quanti si lavora («in two»).
    È un aiuto a chi scrive, non lo sostituisce: una frase girata in un altro modo può passare."""
    s, trovate = nudo(testo), []
    scelta = lambda parole: "|".join(map(re.escape, sorted(parole, key=len, reverse=True))) or r"(?!)"
    teste, contate = scelta(nomi), scelta(n for n in nomi if n.endswith("s"))  # «two steel sheets» non conta l'acciaio: si contano i plurali
    di = rf"(?:\s+of\s+(?:\S+\s+){{0,2}}?(?P<v>{teste})\b)"
    misure = rf"(?!\s+(?:{'|'.join(MISURE)})\b)"
    modelli = [rf"(?P<n>{NUMERO})\s+(?:{'|'.join(UNITA)})\b{di}?", rf"(?P<n>{NUMERO})\s+(?:{'|'.join(UNITA_DI)}){di}", rf"(?P<n>{NUMERO}){misure}\s+{IN_MEZZO}(?P<v>{contate})\b"]
    if del_nome:
        modelli.append(rf"(?P<n>{NUMERO}){misure}(?=\s*(?:[,.;:)]|$)|\s+(?:{'|'.join(DOPO)})\b)(?P<v>)")
    singolari = scelta({n[:-1] for n in nomi if n.endswith("s")} | set(nomi))
    for k, modello in enumerate(modelli):
        for mm in re.finditer(modello, s, re.I):
            prima = s[:mm.start()]
            if BISOGNO.search(prima) or COM_E_FATTA.search(prima):
                continue  # quanto ne serve, o com'è fatta una cosa: non è quanto ce n'è
            if k == 0 and re.search(r"\b(?:a|an|the|each)\s+(?:[a-z]+\s+)?$", prima, re.I) and re.match(r"\S+\s+(?:lb|pound|oz|ounce|load|brick)\s+(?!of\b)[a-z]", s[mm.start():], re.I):
                continue  # «a 25 lb sack»: è com'è fatto il sacco
            if k == 3 and (re.search(r"\b(?:in|all|of)\s+$", prima, re.I) or re.search(rf"\b(?:{singolari})\s+$", prima, re.I)):
                continue  # «they work in two»: sono le persone; «motor 8»: è il nome di una cosa
            frase = mm.group(0) if k < 3 else " ".join(re.match(r"[^.;:,()§]*", s[mm.start():]).group(0).split()[:5])
            trovate.append((mm.start(), -len(mm.group(0)), frase.strip(), nomi.get((mm.group("v") or "").lower(), [])))
    fuori, fine = [], -1
    for inizio, lunga, frase, voci in sorted(trovate):  # una quantità per punto del testo: la frase più lunga
        if inizio >= fine:
            fuori.append((frase, voci))
            fine = inizio - lunga
    return fuori


def quantita_nei_progetti(testo=None, nomi=None):
    """Dove, in progetti.md, c'è una quantità di scorta: [(dove, frase, voci)]. Si guardano lo «Stato» dei pezzi e
    le righe fuori dalle tabelle. Non i titoli, i nomi dei pezzi, chi li fa, né la colonna «Serve»: lì si dice
    quanto ne serve."""
    testo = leggi("allineamenti/progetti.md") if testo is None else testo
    nomi = nomi_scorte() if nomi is None else nomi
    porta_il_nome = lambda x: bool({testa(x), testa(x, prima=True)} & set(nomi))
    fuori, progetto, teste = [], "", None
    for r in testo.splitlines():
        titolo = re.match(r"^##\s+(?:\d+\.\s+)?(.+)$", r)
        if titolo:
            progetto, teste = titolo.group(1).strip(), None
        elif r.startswith("|"):
            if re.match(r"^\|[\s:|-]+\|$", r.strip()):
                continue
            c = celle(r)
            if teste is None:
                teste = c
            elif len(c) == len(teste) and "Stato" in teste:
                riga = dict(zip(teste, c))
                pezzo = piano_testo(riga.get("Pezzo", ""))
                fuori += [(f"«{progetto}», pezzo «{pezzo}»", frase, voci) for frase, voci in quantita(riga["Stato"], nomi, porta_il_nome(pezzo))]
        elif r.strip() and not r.startswith("#"):
            teste = None
            if re.match(r"^\*\*(Ultimo aggiornamento|In ordine d'importanza)\*\*", r):
                continue
            voce = re.match(r"^- \*\*(.+?)\*\* · (.+)$", r)
            if voce:
                fuori += [(f"«{progetto}», voce «{voce.group(1)}»", frase, voci) for frase, voci in quantita(voce.group(2), nomi, porta_il_nome(voce.group(1)))]
            else:
                fuori += [(f"«{progetto}»" if progetto else "in cima", frase, voci) for frase, voci in quantita(r, nomi)]
    return fuori


def forma_scorte(t):
    """Le scorte come arrivano sulla pagina: le due sezioni ci sono, ogni tabella sta sotto la sua categoria e ha le sue
    colonne, ogni voce c'è una volta sola, col suo «Quanto» corto. Dopo un Pre-dawn le carenze sono quelle del rapporto
    delle scorte di quella notte. Le righe che il lettore non riesce a leggere le dice `righe_non_lette`."""
    guai, viste, testo = [], set(), leggi("allineamenti/scorte.md")
    for titolo, teste in (("Scorte", TESTE_SCORTE), ("Rese per turno", TESTE_RESE)):
        categorie = per_categoria(titolo, teste)
        guai += [f"allineamenti/scorte.md, «{titolo}»: una tabella ha le colonne «{' | '.join(t_)}», e la pagina legge «{' | '.join(teste)}»"
                 for t_, _, _ in tabelle_e_resti(sezione(testo, titolo))[0] if t_ != teste]
        if not any(righe for _, righe in categorie):
            guai.append(f"allineamenti/scorte.md: la tabella di «{titolo}» non si legge, e sulla pagina sparirebbe. Sotto «## {titolo}» ogni categoria è un titolo "
                        f"«### …», poi «| {' | '.join(teste)} |» e la riga di trattini")
        if categorie and not categorie[0][0]:
            guai.append(f"allineamenti/scorte.md, «{titolo}»: la prima tabella non ha sopra il titolo della sua categoria, «### …»")
        nomi = [nome for nome, _ in categorie]
        guai += [f"allineamenti/scorte.md, «{titolo}»: la categoria «{x}» c'è due volte. Le sue righe stanno in una tabella sola" for x in dict.fromkeys(nomi) if nomi.count(x) > 1]
        if titolo == "Scorte" and FINITE in nomi:
            guai.append(f"allineamenti/scorte.md: «{FINITE}» lo fa la pagina, con le voci che hanno «Quanto» a 0. La voce resta nella sua categoria")
    for x in tutte_le_scorte(scorte(t)):
        if x["voce"] in viste:
            guai.append(f"allineamenti/scorte.md, «{x['voce']}»: c'è due volte. Una scorta ha una riga sola")
        viste.add(x["voce"])
        if not x["quanto"].strip("—- "):
            guai.append(f"allineamenti/scorte.md, «{x['voce']}»: «Quanto» è vuoto. Si scrive la quantità detta dal racconto o dalla scheda, oppure «unknown»; 0 se è finita")
        elif len(x["quanto"]) > CORTO:
            guai.append(f"allineamenti/scorte.md, «{x['voce']}»: «Quanto» ha {len(x['quanto'])} caratteri, al massimo {CORTO}. Lì va solo il numero con ciò che si conta; il resto sta in «Dettagli»")
    if t.endswith("_02") and viste:  # il rapporto delle scorte arriva al Pre-dawn: le carenze di ieri non restano sulla pagina come se fossero di oggi
        carenze = scorte(t)["carenze"]
        if not carenze or not spunte.nomina(carenze["titolo"], t):
            guai.append("allineamenti/scorte.md: le carenze sono " + (f"«{carenze['titolo']}»" if carenze else "sparite")
                        + f", ma il rapporto delle scorte è arrivato adesso. La riga si riscrive dal rapporto di stanotte: «**Shortages, {spunte.nome_turno(t)}** · …»; "
                        "se il rapporto non c'è stato, lo dice quella riga")
    return guai


def righe_non_lette(t):
    """Le righe di tabella che il programma non riesce a leggere, nelle pagine da cui prende i dati: resterebbero nel
    file e sparirebbero dalla pagina e dallo stato senza che nessuno lo dica. Le attese hanno il loro controllo, più
    stretto."""
    return [f"{percorso}, riga {k}: questa riga di tabella non viene letta, {perche}"
            for percorso in ("allineamenti/progetti.md", "allineamenti/scorte.md", "allineamenti/segnalazioni.md", f"registri/{t}.md")
            for k, perche in tabelle_e_resti(leggi(percorso))[1]]


def coerenza(t):
    """Che cosa non sta in piedi nelle pagine scritte a mano, dopo il turno `t`. Lista vuota: il giro si può chiudere.
    Ogni fatto ha un posto solo (operativa/dove.md); qui si guarda ciò che un programma può vedere: le attese hanno
    una forma sola, corta, che guarda avanti, coi turni nominati per intero; nessuna è scaduta; attese e progetti sono aggiornati al turno; le
    quantità stanno solo nelle scorte, e la loro tabella si legge per intero; i rimandi portano a qualcosa."""
    guai, attese_md, viste = [], leggi("attese.md"), set()
    letta = turni_in("letture", "json")[-1:]
    if letta and letta[0] > t:  # le schede si salvano prima del registro: un giro fermo lì non si chiude come se il turno non fosse girato
        guai.append(f"letture/{letta[0]}.json c'è già, ma il registro di quel turno no: il giro dopo {con_articolo(letta[0])} del {int(letta[0][8:10])} è rimasto a metà. "
                    f"Si riprende da lì: registro registri/{letta[0]}.md, attese, progetti e scorte, ordini riletti; poi si chiude")
    if not re.search(r"(?m)^## In attesa di Davide\s*$", attese_md):  # da lì vengono «Tocca a te» sulla pagina e la sua parte dello stato
        guai.append("attese.md: manca la sezione «## In attesa di Davide». Ci va una voce per riga col trattino, oppure «Niente.»")
    else:  # una voce senza trattino non arriverebbe a «Tocca a te»: nella sezione stanno solo le voci, oppure «Niente.»
        _, storte, sue = righe_di_davide()
        guai += [f"attese.md, «In attesa di Davide»: la riga «{piano_testo(x)[:60]}…» non comincia col trattino, e così non arriva a «Tocca a te». "
                 "Nella sezione stanno solo le voci, una per riga col trattino, oppure «Niente.»" for x in storte[:3]]
        if not sue or ("Niente." in sue and len(sue) > 1 and not storte):
            guai.append("attese.md, «In attesa di Davide»: " + ("è vuota. Se non c'è niente si scrive «Niente.»" if not sue else "c'è «Niente.» insieme a delle voci: resta l'uno o le altre"))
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
        for storto in dict.fromkeys(mm.group(0) for cella in c for mm in spunte.STORTO.finditer(cella)):  # nessun programma lo vedrebbe: la riga non risulterebbe dovuta
            guai.append(f"{dove}: «{storto}» non si riconosce. Un turno si scrive «{spunte.nome_turno(t)}», col mese")
        for x in SCADE.findall(c[3]):
            try:
                spunte.fase(x)  # un giorno che non esiste non è una scadenza: la pagina non saprebbe dove metterla
            except ValueError:
                guai.append(f"{dove}: «[scade {x}]» non è un turno che esiste. Si scrive AAAA-MM-GG_OO con un giorno vero")
                continue
            if x <= t:
                guai.append(f"{dove}: scadeva {al_turno(x)} ({x}), che è già girato. Si chiude, oppure le si dà la scadenza nuova")
    for percorso, modello, come in (("attese.md", r"\*\*Aggiornate al turno (\d{4}-\d\d-\d\d_\d\d)\*\*", "**Aggiornate al turno " + t + "**"),
                                    ("allineamenti/progetti.md", r"\*\*Ultimo aggiornamento\*\* · [^\n]*`(\d{4}-\d\d-\d\d_\d\d)`", "**Ultimo aggiornamento** · … (`" + t + "`)")):
        segnato = re.search(modello, leggi(percorso))
        if not segnato or segnato.group(1) != t:
            guai.append(f"{percorso}: è aggiornato a {segnato.group(1) if segnato else 'un turno non scritto'}, ma l'ultimo registro è di {t}. "
                        f"Si rilegge e si aggiorna, poi in cima si scrive {come}")
    progetti_md = leggi("allineamenti/progetti.md")
    for mm in re.finditer(r"(?m)^## (\d+)\. (.+)$", progetti_md):  # la pagina e lo stato leggono il segno di ogni pezzo
        for teste, corpo, _ in tabelle_e_resti(sezione(progetti_md, f"{mm.group(1)}. {mm.group(2)}"))[0]:
            if teste != TESTE_PROGETTI:  # con una colonna chiamata in un altro modo i pezzi arriverebbero sulla pagina senza stato
                guai.append(f"allineamenti/progetti.md, «{mm.group(2)}»: la tabella ha le colonne «{' | '.join(teste)}», e la pagina legge «{' | '.join(TESTE_PROGETTI)}»")
                continue
            for _, c in corpo:
                r = dict(zip(teste, c))
                if not r["Stato"].strip().startswith(tuple(SEGNI)):
                    guai.append(f"allineamenti/progetti.md, «{mm.group(2)}», pezzo «{piano_testo(r['Pezzo'])}»: lo Stato comincia col suo segno, "
                                "✅ fatto, 🔄 si lavora adesso, ⬜ da fare, ⏸️ o ⏹️ fermo")
    for x in re.findall(r"(?m)^##+ .+$", progetti_md):  # un titolo scritto in un altro modo farebbe sparire dalla pagina tutto il progetto
        if not re.match(r"## (?:\d+\. \S|In coda$|In pausa$|Lavori fissi di ogni giorno$)", x):
            guai.append(f"allineamenti/progetti.md: il titolo «{x}» non si legge. Un progetto è «## N. Nome»; le altre sezioni sono «## In coda», «## In pausa» e «## Lavori fissi di ogni giorno»")
    for teste, corpo, riga in tabelle_e_resti(leggi(f"registri/{t}.md"))[0]:  # il registro del turno: le colonne che la pagina legge
        if "Segno" in teste and any(c not in teste for c in TESTE_REGISTRO):
            guai.append(f"registri/{t}.md, riga {riga}: nella tabella degli esiti manca «{'», «'.join(c for c in TESTE_REGISTRO if c not in teste)}» "
                        f"(le colonne sono «{' | '.join(teste)}»). La pagina legge «{' | '.join(TESTE_REGISTRO)}»")
    nomi = [r["Chi"] for r in righe_esiti(t)]
    guai += [f"registri/{t}.md: «{n}» ha {nomi.count(n)} righe negli esiti, e sulla pagina ne arriverebbe una sola. Ne resta una"
             for n in dict.fromkeys(nomi) if nomi.count(n) > 1]
    guai += [f"attese.md, riga {k}: a questa riga {perche[3:]}" for k, perche in tabelle_e_resti(attese_md)[1] if perche == SENZA_BARRA]
    for titolo, x in ((titolo, x) for titolo in CODE for x in sezione(progetti_md, titolo).splitlines()):  # una voce scritta in un altro modo non arriverebbe sulla pagina
        if x.strip() and not re.match(r"^- \*\*.+?\*\* · \S", x):
            guai.append(f"allineamenti/progetti.md, «{titolo}»: la riga «{piano_testo(x)[:60]}…» non si legge. Ogni voce è «- **Titolo** · testo»")
    guai += righe_non_lette(t) + forma_scorte(t)
    doppie = quantita_nei_progetti()  # ogni numero di scorta ha una casa sola: scorte.md
    guai += [f"allineamenti/progetti.md, {dove}: «{frase}» è una quantità di scorta, e sta solo in allineamenti/scorte.md"
             + (f", alla voce «{voci[0]}»" if len(voci) == 1 else "") + ". Qui si toglie il numero e resta lo stato del pezzo; quanto ne serve va nella colonna «Serve»"
             for dove, frase, voci in doppie[:8]]
    if len(doppie) > 8:
        guai.append(f"allineamenti/progetti.md: altre {len(doppie) - 8} quantità di scorta, da togliere allo stesso modo")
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
    segni = {r_["Chi"]: r_["Segno"].strip() for r_ in d["esiti"][t]}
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
        suoi = {o["turno"]: o["breve"] for o in p["ordini"]}
        r.append(f"| {p['nome']} | " + " | ".join(barra(suoi.get(x)) for _, x in d["prossimi"]) + " |")
    r += ["", "## Com'è andato l'ultimo turno", "", f"{turno_in_parole(t).capitalize()}: {esito}. Ordini, racconto e numeri nel [registro](registri/{t}.md)."]
    r += [f"- **{x['chi']}** · {ESITI.get(segni[x['chi']], ('', 'da leggere'))[1]} · {x['nota']}" for x in ultimo["esiti"] if x["segno"] != "ok"]
    r += ["", "## Posizioni e salute", "", f"Dalle schede lette dopo {con_articolo(t)} ([lettura](letture/{t}.json)).", "", "| Chi | Dove | Zona | Salute |", "|---|---|---|---|"]
    r += [f"| {n} | {barra((d['lettura'].get(n) or {}).get('luogo'))} | {barra((d['lettura'].get(n) or {}).get('zona'))} | {barra((d['lettura'].get(n) or {}).get('salute'))} |" for n in ORDINE]
    aspetta = d["aspettano"][1] + d["aspettano"][0]
    r += ["", "## In attesa di Davide", "", "Da [attese](attese.md#in-attesa-di-davide)." if aspetta else "Niente ([attese](attese.md#in-attesa-di-davide))."] + ([""] if aspetta else []) + [f"- {x}" for x in aspetta]
    r += ["", "## Attese con una scadenza", "", "Che cosa si guarda e che cosa si fa è in [attese](attese.md), con quelle di ogni giro e quelle a condizione.", ""]
    r += [f"- **{a['titolo']}** · entro {con_articolo(a['turno'])} del {giorno(a['turno'])} · {a['corto']}" for a in f["attese"]] or ["Nessuna."]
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
    for titolo, tipo in CODE.items():
        if any(x["tipo"] == tipo for x in f["coda"]):
            r += ["", f"{titolo}: " + ", ".join(x["titolo"] for x in f["coda"] if x["tipo"] == tipo) + "."]
    voci_ = tutte_le_scorte(f["scorte"])
    nuove = [x["voce"] for x in voci_ if x["nuova"]]
    r += ["", "## Scorte", "", f"Quanto c'è di ogni cosa sta solo nella [tabella delle scorte](allineamenti/scorte.md), {len(voci_)} voci, e quanto rende un turno nelle "
          f"[rese](allineamenti/scorte.md#rese-per-turno): qui e nei progetti i numeri non si ripetono. Aggiornate {al_turno(t)}: " + (", ".join(nuove) if nuove else "nessuna") + "."]
    if f["scorte"]["carenze"]:
        r.append(f"- {f['scorte']['carenze']['titolo']}: {f['scorte']['carenze']['testo'].rstrip('.')}.")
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
          "[Drone163](allineamenti/drone163.md) · [Decisioni](allineamenti/decisioni.md) · [Giro](operativa/giro.md) · [Atlas Today](https://hategerms.github.io/Avasta-Ironhaven/)", "",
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


def nomi_storti():
    """I file dei turni col nome di un turno che non esiste (mese 13, ora 11): fermerebbero il programma a metà."""
    storti = []
    for cartella, estensione in (("registri", "md"), ("letture", "json"), ("piani", "json")):
        for x in turni_in(cartella, estensione):
            try:
                spunte.fase(x)
            except ValueError:
                storti.append(f"{cartella}/{x}.{estensione}: «{x}» non è un turno che esiste, giorno, mese o ora sono sbagliati. Il file va rinominato o tolto")
    return storti


def scrivi(con_unica=False):
    fermo = "docs/dati.json e stato.md non toccati"
    guasti = nomi_storti()
    if guasti:
        sys.exit(f"{fermo}, i dati hanno un guasto:\n- " + "\n- ".join(guasti))
    try:
        d = dati()
        guasti = coerenza(d["turno"]) + diari()
        try:
            f = foglio(d)
            guasti = controlla(f, d["piano"]) + incoerenze(d) + lingua(f) + guasti
        except Exception:  # la pagina non si riesce a comporre: se le pagine a mano hanno già un guasto, la causa è quella
            if not guasti:
                raise
    except Exception as errore:  # un caso che i controlli non conoscono: niente è stato scritto, e lo si dice in chiaro
        dove = traceback.extract_tb(errore.__traceback__)[-1]
        sys.exit(f"{fermo}: il programma si è fermato su qualcosa che non sa leggere ({type(errore).__name__}: {errore}; {Path(dove.filename).name}, riga {dove.lineno}, "
                 f"in {dove.name}). Di solito è l'ultima pagina modificata: una colonna con un altro nome, una data scritta male")
    if guasti:
        sys.exit(f"{fermo}, i dati hanno un guasto:\n- " + "\n- ".join(guasti))
    (PAGINA / "dati.json").write_text(json.dumps(f, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    (RADICE / "stato.md").write_text(stato_md(d, f), encoding="utf-8")
    print("docs/dati.json:", f["turno"]["id"], "risolto,", f["prossimo"]["id"], "in arrivo,", (PAGINA / "dati.json").stat().st_size, "byte")
    print("stato.md: riscritto dai file del giro,", (RADICE / "stato.md").stat().st_size, "byte")
    if con_unica:
        (PAGINA / "unica.html").write_text(unica(f), encoding="utf-8")
        print("docs/unica.html:", (PAGINA / "unica.html").stat().st_size, "byte")


if __name__ == "__main__":
    scrivi("--unica" in sys.argv)
