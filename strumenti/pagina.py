"""I dati della pagina «Ironhaven oggi». Elaborazione locale, senza rete.

La pagina è fissa e sta su git, in pagina/: index.html, pagina.css, pagina.js e i dipinti in arte/ (stile dell'Atlante
di Davide, 28 dicembre 2026). A ogni turno cambia solo pagina/dati.json, che questo programma riscrive dai file del
giro: registro, piano, letture, stato, attese, progetti, scorte, segnalazioni, manutenzione (operativa/pagina.md).

    python3 strumenti/pagina.py            riscrive pagina/dati.json
    python3 strumenti/pagina.py --unica    in più pagina/unica.html, un file solo da guardare senza pubblicare niente

Se i dati hanno un guasto il file non si tocca: la pagina resta al turno prima e lo dice da sola.
"""
import base64
import csv
from datetime import datetime, timedelta
import json
from pathlib import Path
import re
import sys
from zoneinfo import ZoneInfo

import manutenzione as m

RADICE = Path(__file__).resolve().parents[1]
PAGINA = Path(__file__).resolve().parents[1] / "pagina"  # la pagina fissa: non segue RADICE nelle prove
DUBLINO = ZoneInfo("Europe/Dublin")
TURNO = re.compile(r"\d{4}-\d\d-\d\d_\d\d")
ORDINE = ["Vera", "Nyx", "Iris", "Julia", "Varrik", "Aeryth", "Drogath", "Nymeris", "Gromm", "Baldrik", "Durin"]
FASI = {"02": "Pre-dawn", "06": "Morning", "10": "Noon", "14": "Afternoon", "18": "Evening", "22": "Midnight"}
MESI = ["gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio", "agosto", "settembre", "ottobre",
        "novembre", "dicembre"]
# Il segno all'inizio di ogni «Stato» in progetti.md.
SEGNI = {"✅": "fatto", "🔄": "adesso", "⬜": "manca", "⏸": "fermo", "⏹": "fermo"}
# La colonna «Gruppo» di scorte.md, nell'ordine in cui la pagina li mostra.
GRUPPI = ["Per costruire", "Chimica", "Viveri e casa", "Armi e munizioni", "Grezzo"]
ESITI = {"❌": ("no", "non riuscito"), "⚠️": ("parte", "in parte"), "✅": ("ok", "riuscito")}
ARTICOLI = {"Midnight": "la ", "Afternoon": "l'", "Evening": "l'"}
# Dove mettere le targhe sulla mappa: parola nel posto letto dalla scheda -> luogo; vale la prima parola che si trova.
# Luogo -> nome, poi sinistra, alto e larghezza del gruppo in pixel del dipinto (1122 x 1402), sotto il cartello dipinto.
POSTI = [("chemistry", "laboratorio"), ("laborator", "laboratorio"), ("textile", "telaio"), ("leather", "conceria"), ("tannery", "conceria"),
         ("drying house", "sala"), ("promenade", "piazza"), ("loading bay", "piazza"), ("ore workings", "miniera"), ("secondary", "miniera"),
         ("gatehouse", "cancello"), ("siege gate", "cancello"), ("eastern slope", "centrale"), ("power plant", "centrale"),
         ("forge terrace", "forgia"), ("zone a", "reggia"), ("zone b", "alloggi"), ("zone c", "alcova"), ("zone d", "sala"),
         ("hearth", "sala"), ("quartermaster", "sala"), ("residential", "sala")]
LUOGHI = {"forgia": ("Upper Forge Terrace", 330, 425, 640), "sala": ("Common Hall, Zone D", 556, 617, 562),
          "laboratorio": ("Chemistry Lab", 690, 779, 200), "telaio": ("Textile Corner", 860, 779, 210),
          "piazza": ("Central Promenade", 360, 775, 340), "conceria": ("Tannery", 690, 944, 320),
          "miniera": ("Mines", 30, 1045, 400), "cancello": ("Inner Siege Gate", 370, 970, 334),
          "centrale": ("Power Plant & Foundry", 880, 331, 236), "reggia": ("Ironcrown Sanctum", 12, 433, 290),
          "alloggi": ("Living Quarters, Zone B", 12, 666, 640), "alcova": ("Guardians' Alcove", 12, 842, 500)}
# La scena dipinta di ogni obiettivo, dalla parola nel titolo.
SCENE = [("fonte", "fonte"), ("canne", "officina"), ("lega", "fonderia"), ("", "officina")]


# --- lettura dei file del giro ---

def leggi(percorso):
    p = RADICE / percorso
    return p.read_text(encoding="utf-8") if p.exists() else ""


def fase(t):
    return FASI[t[-2:]]


def con_articolo(t):
    """la Midnight, l'Afternoon, il Noon."""
    return ARTICOLI.get(fase(t), "il ") + fase(t)


def turno_in_parole(t):
    """2026-12-28_06 -> Morning del 28 dicembre."""
    return f"{fase(t)} del {int(t[8:10])} {MESI[int(t[5:7]) - 1]}"


def quando(t):
    """L'ora di Dublino in cui il sito calcola il turno."""
    return datetime(int(t[:4]), int(t[5:7]), int(t[8:10]), int(t[-2:]), tzinfo=DUBLINO)


def pulito(testo):
    """Una riga di markdown senza collegamenti né segni: resta il **grassetto**, che la pagina sa leggere."""
    testo = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", testo)
    return re.sub(r"[📜📝🗣]\s*", "", testo).strip()


def piano_testo(testo):
    """Solo le parole, senza markdown: per i titoli brevi e la ricerca."""
    return re.sub(r"\*\*|`", "", pulito(testo))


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


def quantita(testo):
    """Il numero della scorta senza il resto: fino a parentesi, virgola, punto e virgola o due punti."""
    return re.split(r"\s\(|[;:,](?=\s)", piano_testo(testo))[0].strip()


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
    testo, stato = leggi("allineamenti/progetti.md"), sezione(leggi("stato.md"), "Progetti")
    ordine = re.findall(r"(?m)^- \*\*(.+?)\*\*", stato)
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


def ratiba():
    """I casi per il developer: da mandare, mandati, risolti. Lo dice la riga del registro in segnalazioni.md."""
    casi, visti = [], set()
    for tab in tabelle(leggi("allineamenti/segnalazioni.md")):
        for r in tab:
            if "Testo" in r:
                nome, stato, chiusa = r["Macchinario e reparto"].split(",")[0], r["Stato e data dell'invio"], r["Chiusura e fonte"]
                testo = r["Testo"] if r["Testo"].startswith("Hi ") else ""
            elif "Fatto, con date e turni" in r:
                nome, stato, chiusa, testo = r["Caso"], r["Stato"], r["Stato"], ""
            else:
                continue
            tipo = ("risolto" if chiusa.lower().startswith("chius") else
                    "mandato" if re.search(r"\b(inviat|mandat)[oa]\b", stato) else "da mandare" if "Testo" in r else "aperto")
            casi.append(dict(nome=nome, tipo=tipo, testo=testo if testo not in visti else ""))
            visti.add(testo)
    return casi


def aspettano():
    """Le righe di «In attesa di Davide», divise fra quelle su Ratiba e le altre."""
    righe = [x[2:] for x in sezione(leggi("stato.md"), "In attesa di Davide").splitlines() if x.startswith("- ")]
    return [x for x in righe if "Ratiba" in x], [x for x in righe if "Ratiba" not in x]


def programma():
    fuori = []
    for r in leggi("attese.md").splitlines():
        mm = re.match(r"^\| \*\*(.+?)\*\*", r)
        q = re.search(r"\[scade (\d{4}-\d\d-\d\d_\d\d)\]\s*(.*?)\s*\|?\s*$", r)
        if mm and q:
            fuori.append(dict(titolo=mm.group(1), turno=q.group(1)))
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
    beni = m.ricostruisci(elenco, eventi)
    tm = eventi[-1]["turno"]
    oggi = m.oggi(tm)
    domani = [beni[k]["bene"] for k, b in m.seguite(beni).items()
              if not b["assenza"] and m.scadenza(b) and (m.scadenza(b) - oggi).days == 1]
    finendo = re.search(r"Stanno finendo ([^.]+)\.", sezione(leggi("stato.md"), "Scorte"))
    scorte = (tabelle(sezione(leggi("allineamenti/scorte.md"), "Scorte")) or [[]])[0]
    lavori, coda = progetti()
    recenti = passati[-(6 - max(len(prossimi), 1)):]
    return dict(turno=t, piano=piano, prossimi=prossimi, passati=recenti, esiti={x: esiti(x) for x in recenti}, lettura=lettura,
                progetti=lavori, coda=coda, scorte=scorte, finendo=finendo.group(1) if finendo else "",
                aspettano=aspettano(), ratiba=ratiba(), programma=programma(), zone=m.confermate(beni, tm), beni=beni,
                scadute=m.scadute(beni, tm), domani=domani)


# --- i dati della pagina ---

def luogo(d, n):
    """La chiave del posto sulla mappa e le parole della scheda."""
    detto = (d["lettura"].get(n) or {}).get("luogo") or ""
    return next((v for k, v in POSTI if k in detto.lower()), ""), detto


def ordine(d, n, i):
    """L'ordine di un personaggio per la casella i: la riga in italiano e il testo inglese."""
    testo = (d["piano"]["testi"].get(n) or [None] * (i + 1))[i]
    return (d["piano"].get("in_breve", {}).get(n) or [""] * (i + 1))[i] or "", testo


def esito(r):
    """Una riga d'esito: il segno, che lavoro era col numero, e il racconto."""
    c, parola = ESITI.get(r["Segno"].strip(), ("parte", "da leggere"))
    numeri = piano_testo(r.get("Numeri", "")).strip("— ")
    corto = in_breve(piano_testo(r.get("Ordine", "")), 80) + (f": {numeri}" if numeri else "")
    return dict(chi=r["Chi"], segno=c, parola=parola, corto=corto, racconto=pulito(r.get("Che cosa è successo", "")))


def resto(d):
    fermi, finiti = ([p for p in d["progetti"] if p["tipo"] == x] for x in ("fermo", "finito"))
    beni = d["beni"]
    fatte = sum(len(v[0]) for v in d["zone"].values())
    tutte = fatte + sum(len(v[1]) for v in d["zone"].values())
    casa = [beni[k]["bene"] for k in d["scadute"] if beni[k]["accesso"] not in m.FUORI]
    lontane = [beni[k]["bene"] for k in d["scadute"] if beni[k]["accesso"] in m.FUORI]
    gruppi = [("Fermi e in coda", [(p["titolo"], p["pausa"]) for p in fermi] + [(x["titolo"], x["testo"]) for x in d["coda"]]),
              ("Finiti", [(p["titolo"], p["obiettivo"] or p["nota"]) for p in finiti]),
              ("Controlli in programma", [(turno_in_parole(t), "; ".join(x["titolo"] for x in d["programma"] if x["turno"] == t))
                                         for t in sorted({x["turno"] for x in d["programma"]})]),
              (f"Macchine vive, {fatte} su {tutte}", [(a, ", ".join(b) if b else "nessuna") for a, b in (
                  ("Scadute in casa", casa), ("Scadono domani", d["domani"]), ("Scadute fuori dalle mura", lontane))])]
    return [dict(titolo=titolo, righe=[[pulito(a), pulito(b)] for a, b in righe]) for titolo, righe in gruppi]


def foglio(d):
    """Tutto ciò che la pagina mostra, in parole semplici: è il contenuto di pagina/dati.json."""
    t = d["turno"]
    prossimo = d["prossimi"][0][1] if d["prossimi"] else (quando(t) + timedelta(hours=4)).strftime("%Y-%m-%d_%H")
    persone = []
    for n in ORDINE:
        scheda, (dove, detto) = d["lettura"].get(n) or {}, luogo(d, n)
        ordini = [dict(turno=x, it=it, en=en) for x, (it, en) in ((x, ordine(d, n, i)) for i, x in d["prossimi"]) if en]
        persone.append(dict(nome=n, luogo=dove, posto=detto, salute=scheda.get("salute") or "", ordini=ordini, zaino=scheda.get("voci") or []))
    giorno = lambda x: f"{int(x[8:10])} {MESI[int(x[5:7]) - 1]}"
    turni = [dict(id=x, nome=fase(x), ora=int(x[-2:]), giorno=giorno(x), arriva=False, esiti=[esito(r) for r in d["esiti"][x]]) for x in d["passati"]]
    turni += [dict(id=x, nome=fase(x), ora=int(x[-2:]), giorno=giorno(x), arriva=True, esiti=[]) for _, x in d["prossimi"]]
    casi = d["ratiba"]
    messaggi = [piano_testo(c["testo"]) for c in casi if c["tipo"] == "da mandare" and c["testo"]]
    domande = [re.sub(r"^Messaggio a Ratiba:\s*|\s*Testo pronto in (\[[^\]]+\]\([^)]*\)|[^.]*)\.", "", x) for x in d["aspettano"][0]]
    per = {}
    for r in d["scorte"]:
        per.setdefault(r.get("Gruppo") or "Altro", []).append(
            dict(voce=pulito(r["Voce"]), poco=quantita(r["Quanto"]), quanto=pulito(r["Quanto"]), fonte=pulito(r["Fonte"])))
    return dict(
        turno=dict(id=t, nome=fase(t), con_articolo=con_articolo(t)),
        prossimo=dict(id=prossimo, nome=fase(prossimo), quando=quando(prossimo).isoformat(),
                      giro=(quando(t) + timedelta(hours=4, minutes=35)).isoformat()),
        luoghi={k: dict(nome=nome, sinistra=round(x / 11.22, 1), alto=round(y / 14.02, 1), largo=round(w / 11.22, 1))
                for k, (nome, x, y, w) in LUOGHI.items()},
        persone=persone, turni=turni, tocca=[pulito(x) for x in d["aspettano"][1]],
        ratiba=dict(domande=[pulito(x[:1].upper() + x[1:]) for x in domande] if messaggi else [], messaggi=messaggi,
                    **{chiave: [pulito(c["nome"]) for c in casi if c["tipo"] == tipo]
                       for chiave, tipo in (("mandati", "mandato"), ("aperti", "aperto"), ("risolti", "risolto"))}),
        obiettivi=[dict(titolo=pulito(p["titolo"]), scena=next(v for k, v in SCENE if k in p["titolo"].lower()), obiettivo=pulito(p["obiettivo"]),
                        pezzi=[dict(nome=pulito(x["nome"]), segno=x["segno"], testo=pulito(x["testo"])) for x in p["pezzi"]])
                   for p in d["progetti"] if p["tipo"] == "attivo"],
        magazzino=dict(finendo=pulito(d["finendo"]),
                       gruppi=[dict(nome=g, voci=per[g]) for g in sorted(per, key=lambda g: GRUPPI.index(g) if g in GRUPPI else 99)]),
        resto=resto(d))


def controlla(f):
    """Che cosa non va nei dati, in parole. Lista vuota: la pagina li può mostrare."""
    guasti = []
    if [p["nome"] for p in f["persone"]] != ORDINE:
        guasti.append("le persone non sono le undici, nell'ordine di sempre")
    guasti += [f"{p['nome']}: il posto «{p['luogo']}» non è fra i luoghi della mappa" for p in f["persone"] if p["luogo"] and p["luogo"] not in f["luoghi"]]
    if not 1 <= len(f["turni"]) <= 6 or not all(TURNO.fullmatch(x["id"]) for x in f["turni"]):
        guasti.append("i turni non sono fra uno e sei, o uno ha un nome sbagliato")
    conosciuti = {x["id"] for x in f["turni"]}
    guasti += [f"{p['nome']}: ordine per un turno che la pagina non mostra, {o['turno']}" for p in f["persone"] for o in p["ordini"] if o["turno"] not in conosciuti]
    for chiave in ("quando", "giro"):
        try:
            datetime.fromisoformat(f["prossimo"][chiave])
        except (KeyError, TypeError, ValueError):
            guasti.append(f"prossimo.{chiave} non è una data")
    guasti += [f"esito di {r['chi']}, {x['id']}: segno «{r['segno']}»" for x in f["turni"] for r in x["esiti"] if r["segno"] not in ("ok", "parte", "no")]
    for o in f["obiettivi"]:
        if not (PAGINA / "arte" / f"{o['scena']}.webp").is_file():
            guasti.append(f"obiettivo «{o['titolo']}»: manca il dipinto pagina/arte/{o['scena']}.webp")
        guasti += [f"obiettivo «{o['titolo']}», pezzo «{x['nome']}»: segno «{x['segno']}»" for x in o["pezzi"] if x["segno"] not in SEGNI.values()]
    return guasti


def unica(f):
    """La pagina in un file solo, con stile, dati e dipinti dentro: per guardarla senza pubblicare niente."""
    dipinto = lambda n: "data:image/webp;base64," + base64.b64encode((PAGINA / "arte" / f"{n}.webp").read_bytes()).decode()
    h = (PAGINA / "index.html").read_text(encoding="utf-8")
    foglio_stile, programma_ = '<link rel="stylesheet" href="pagina.css">', '<script type="module" src="pagina.js"></script>'
    assert h.count(foglio_stile) == 1 and h.count(programma_) == 1, "index.html non ha più le righe di pagina.css e pagina.js"
    h = re.sub(r'src="arte/(\w+)\.webp"', lambda mm: f'src="{dipinto(mm.group(1))}"', h)
    h = h.replace(foglio_stile, "<style>\n" + (PAGINA / "pagina.css").read_text(encoding="utf-8") + "</style>")
    scene = {o["scena"]: dipinto(o["scena"]) for o in f["obiettivi"]}
    return h.replace(programma_, '<script type="application/json" id="dati">' + json.dumps(f, ensure_ascii=False).replace("</", "<\\/") + "</script>\n"
                     "<script>self.ARTE=" + json.dumps(scene) + "</script>\n"
                     '<script type="module">\n' + (PAGINA / "pagina.js").read_text(encoding="utf-8") + "</script>")


def scrivi(con_unica=False):
    f = foglio(dati())
    guasti = controlla(f)
    if guasti:
        sys.exit("pagina/dati.json non toccato, i dati hanno un guasto:\n- " + "\n- ".join(guasti))
    (PAGINA / "dati.json").write_text(json.dumps(f, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("pagina/dati.json:", f["turno"]["id"], "risolto,", f["prossimo"]["id"], "in arrivo,", (PAGINA / "dati.json").stat().st_size, "byte")
    if con_unica:
        (PAGINA / "unica.html").write_text(unica(f), encoding="utf-8")
        print("pagina/unica.html:", (PAGINA / "unica.html").stat().st_size, "byte")


if __name__ == "__main__":
    scrivi("--unica" in sys.argv)
