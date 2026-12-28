"""Pagina «Ironhaven oggi» per il telefono di Davide. Elaborazione locale, senza rete.

Davide, 28 dicembre 2026, 02:02: una pagina da aprire dal telefono con chi fa cosa, i numeri, le decisioni che
aspettano lui, le macchine in scadenza e una ricerca su tutti gli zaini. Si rigenera a ogni giro con
`python3 strumenti/pagina.py` e si aggiorna come nuova versione dell'artefatto (operativa/pagina.md).

Lo stile è quello dell'Atlante di Davide (28 dicembre, 16:19): i suoi dipinti stanno in strumenti/arte, i colori e le
cornici in pagina.css, i tocchi in pagina.js. In testa la mappa con le persone dove sono adesso; poi i sei turni o una
persona sola, i messaggi per Ratiba, gli obiettivi a pezzi, il magazzino.

`--unica` scrive un file solo, coi dipinti dentro, da guardare senza l'artefatto.
"""
import base64
import csv
from datetime import datetime, timedelta
import html
import json
from pathlib import Path
import re
import shutil
import sys
from zoneinfo import ZoneInfo

import manutenzione as m

RADICE = Path(__file__).resolve().parents[1]
QUI = Path(__file__).resolve().parent
USCITA = RADICE / "pagina" / "index.html"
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


def riga(testo):
    """Una riga di markdown in HTML: via i collegamenti e i segni, grassetto e codice tenuti."""
    testo = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", testo)
    testo = re.sub(r"[📜📝🗣]\s*", "", testo)
    testo = html.escape(testo.strip(), quote=False)
    testo = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", testo)
    return re.sub(r"`([^`]+)`", r"<code>\1</code>", testo)


def piano_testo(testo):
    """Solo le parole, senza markdown: per i titoli brevi e la ricerca."""
    return re.sub(r"<[^>]+>", "", html.unescape(riga(testo)))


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


# --- la pagina ---

CDN = "https://cdn.jsdelivr.net/npm/@fontsource/"
CARATTERI = "".join(f'<link rel="stylesheet" href="{CDN}{x}.css">\n' for x in (
    "cinzel@5.3.1/latin-600", "cinzel@5.3.1/latin-700", "alegreya@5.3.1/latin-400", "alegreya@5.3.1/latin-400-italic",
    "alegreya@5.3.1/latin-500-italic", "alegreya-sans@5.3.1/latin-400", "alegreya-sans@5.3.1/latin-500", "alegreya-sans@5.3.1/latin-700"))
FRECCIA = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" aria-hidden="true"><path d="{}"/></svg>'
RIPRISTINO = ("<script type=\"module\">const h=self.claude?.hot,$=i=>document.getElementById(i),v=e=>/checkbox|radio/.test(e.type)?e.checked:e.value,was={},t={},L=new Promise(r=>addEventListener('DOMContentLoaded',r)).then(()=>document.querySelectorAll('input,textarea,select').forEach(e=>{if(/^[cr]|-o/.test(e.type)||!/[^a-z](file|select-m.*|pass(wd|words?|code|phrase|port)?|pwd|[a-z]*(secret|token)|(api|private)[\\W_]*keys?|cc(n.*)?|(credit|debit)?card(n.*)?|cv[vc]|security[\\W_]*(code|num.*)|ssn|iban|pin(code)?|t?otp|(account|routing)[\\W_]*n(um(ber)?|o)|one-time)[^a-z]/i.test(['',e.type,e.id,e.name,e.autocomplete,e.ariaLabel,e.placeholder,e.labels?.[0]?.textContent,''].join().replace(/[A-Z]+/g,c=>' '+c)))was[e.id]=v(e)}));let n=0;for(const x of['keydown','pointerdown'])addEventListener(x,e=>e.isTrusted&&(n=0),true);addEventListener('input',e=>{t[e.target.id]=1;h?.snapshot(()=>({_:Object.keys(t).filter(i=>i in was&&$(i)).map(i=>[i,was[i],v($(i))]),n:n+1}))},true);h?.ready(async d=>{await L;if((n=d.n|0)<9)d._?.forEach(([i,a,b])=>{const e=$(i),c=e&&v(e);if(e&&was[i]===a&&c!==b)if(b===!!b)e.click();else if(e.value=b,e.value!==b)e.value=c;else for(const x of['input','change'])e.dispatchEvent(new Event(x,{bubbles:true}))})})</script>")


UNICA = False


def arte(nome):
    """Il dipinto: un file accanto alla pagina, oppure dentro la pagina con --unica."""
    if UNICA:
        return "data:image/webp;base64," + base64.b64encode((QUI / "arte" / f"{nome}.webp").read_bytes()).decode()
    return f"arte/{nome}.webp"


def e(testo):
    return html.escape(testo, quote=False)


def oro(testo):
    return f'<span class="oro">{testo}</span>'


def voce(davanti, sommario, dentro, classe=""):
    prima = f"<b>{davanti}</b>" if davanti else ""
    return f'<details class="voce{" " + classe if classe else ""}"><summary>{prima}<span>{sommario}</span></summary><div>{dentro}</div></details>'


def quadro(classe, scena, corpo):
    return (f'<article class="quadro {classe}"><img class="scena" src="{arte(scena)}" alt="" width="720" height="343" loading="lazy">'
            f'<div class="corpo">{corpo}</div></article>')


def luogo(d, n):
    """La chiave del posto sulla mappa e le parole della scheda."""
    detto = (d["lettura"].get(n) or {}).get("luogo") or ""
    return next((v for k, v in POSTI if k in detto.lower()), ""), detto


def esito(r, testa):
    """Una riga d'esito: il segno, chi o quando, che lavoro era e il numero; dentro, il racconto."""
    c, parola = ESITI.get(r["Segno"].strip(), ("parte", "da leggere"))
    numeri = piano_testo(r.get("Numeri", "")).strip("— ")
    corto = in_breve(piano_testo(r.get("Ordine", "")), 80) + (f": {numeri}" if numeri else "")
    bollo = f'<span class="bollo">{parola}</span> ' if c != "ok" else ""
    return voce(f'<span class="segno {c}"></span><span class="solo-voce">{parola}</span>', f"{testa} {bollo}{e(corto)}",
                f"<p>{riga(r.get('Che cosa è successo', ''))}</p>", c)


def ordine(d, n, i):
    """L'ordine di un personaggio per la casella i: la riga in italiano e il testo inglese."""
    testo = (d["piano"]["testi"].get(n) or [None] * (i + 1))[i]
    return (d["piano"].get("in_breve", {}).get(n) or [""] * (i + 1))[i] or "", testo


def pannello_ordini(d, i, t):
    righe = []
    for k, n in enumerate(ORDINE, 1):
        it, testo = ordine(d, n, i)
        if testo:
            righe.append(voce(k, f'<span class="nome">{n}</span> {e(it)}', f'<p lang="en">{e(testo)}</p>'))
    return (f"<h2>{oro('Ordini')}</h2>" f'<p class="sotto">{fase(t)}. Per cambiarne uno dimmi il numero.</p>'
            + "".join(righe))


def pannello_esiti(d, t):
    tutti, chiave = d["esiti"][t], {k: i for i, k in enumerate(ESITI)}
    conta = {k: sum(r["Segno"].strip() == k for r in tutti) for k in ESITI}
    parole = [f"{conta[k]} {p if conta[k] == 1 else q}" for k, p, q in (("✅", "riuscito", "riusciti"), ("⚠️", "in parte", "in parte"),
                                                                       ("❌", "non riuscito", "non riusciti")) if conta[k]]
    return (f"<h2>{oro(fase(t))}</h2>" f'<p class="sotto">{int(t[8:10])} {MESI[int(t[5:7]) - 1]}: {", ".join(parole)}.</p>'
            + "".join(esito(r, f'<span class="nome">{r["Chi"]}</span>') for r in sorted(tutti, key=lambda r: chiave.get(r["Segno"].strip(), 1))))


def scheda(d, k, n):
    """Una persona: dov'è, che cosa fa adesso, com'è andata negli ultimi turni, lo zaino."""
    dove, detto = luogo(d, n)
    pezzi = [f'<div class="capo"><span>{e(LUOGHI[dove][0] if dove else detto or "Posto non letto")}</span><span>{k} di {len(ORDINE)}</span></div>',
             f"<h3>{oro(n)}</h3>"]
    for i, t in d["prossimi"]:
        it, testo = ordine(d, n, i)
        if testo:
            pezzi.append(f'<h4>{fase(t)}, alle {int(t[-2:])}:00</h4><p class="ordine">{e(it)}</p>' + voce("", "Il testo inglese", f'<p lang="en">{e(testo)}</p>', "largo"))
    righe = "".join(esito(r, f'<span class="quando">{fase(t)}</span>') for t in reversed(d["passati"]) for r in d["esiti"][t] if r["Chi"] == n)
    if righe:
        pezzi.append("<h4>Com'è andata</h4>" + righe)
    quante = len((d["lettura"].get(n) or {}).get("voci") or [])
    pezzi.append(voce("", f"Lo zaino, {quante} voci", '<ul class="dettagli zaino" lang="en"></ul>', "largo"))
    pezzi.append('<button type="button" class="torna">Torna a tutti</button>')
    return f'<article class="scheda" id="scheda-{n}" hidden>{"".join(pezzi)}</article>'


def mappa(d):
    gruppi, altrove = {}, []
    for n in ORDINE:
        dove, detto = luogo(d, n)
        gruppi.setdefault(dove, []).append(n) if dove else altrove.append(f"{n}, {detto or 'posto non letto'}")
    targhe = "".join(
        f'<div class="gente {k}" style="left:{x / 11.22:.1f}%;top:{y / 14.02:.1f}%;width:{w / 11.22:.1f}%">' + "".join(
            f'<button type="button" data-chi="{n}" aria-pressed="false" aria-label="{n}, {e(nome)}">{n}</button>' for n in gruppi[k]) + "</div>"
        for k, (nome, x, y, w) in LUOGHI.items() if k in gruppi)
    return (f'<figure class="mappa"><img src="{arte("mappa")}" width="1122" height="1402" alt="La mappa di Ironhaven, dipinta, con le persone dove sono adesso">'
            f"{targhe}</figure>"), altrove


def obiettivo(p):
    per = {k: [x for x in p["pezzi"] if x["segno"] == k] for k in ("fatto", "adesso", "manca", "fermo")}
    fatti, tutti = len(per["fatto"]), len(p["pezzi"])
    lingotti = "".join(f'<i class="{x["segno"]}"></i>' for k in per for x in per[k])
    elenco = "".join(f'<h4 class="{k}">{titolo}</h4><ul>' + "".join(f'<li class="{k}">{riga(x["nome"])}</li>' for x in per[k]) + "</ul>"
                     for k, titolo in (("adesso", "Si lavora adesso"), ("manca", "Da fare"), ("fermo", "Fermo")) if per[k])
    tutto = f"<p>{riga(p['obiettivo'])}</p>" + '<ul class="dettagli">' + "".join(
        f'<li><strong>{riga(x["nome"])}:</strong> {riga(x["testo"])}</li>' for k in ("adesso", "manca", "fermo", "fatto") for x in per[k]) + "</ul>"
    scena = next(v for k, v in SCENE if k in p["titolo"].lower())
    return quadro("meta", scena, f'<h3>{oro(riga(p["titolo"]))}</h3><p class="conto">{fatti} pezzi pronti su {tutti}</p>'
                  f'<div class="lingotti" role="img" aria-label="{fatti} pronti, {len(per["adesso"])} in lavorazione, {len(per["manca"])} da fare">{lingotti}</div>'
                  f'<div class="pezzi">{elenco}</div>' + voce("", "Tutti i pezzi, uno per uno", tutto, "largo"))


def posta(d):
    """La sezione per Ratiba: messaggi pronti da copiare, casi mandati, aperti e risolti."""
    casi, corpo = d["ratiba"], []
    pronti = [c for c in casi if c["tipo"] == "da mandare" and c["testo"]]
    if pronti:
        corpo.append(f"<h3>{oro('Da mandare')}</h3>")
        for x in d["aspettano"][0]:
            x = re.sub(r"^Messaggio a Ratiba:\s*|\s*Testo pronto in (\[[^\]]+\]\([^)]*\)|[^.]*)\.", "", x)
            corpo.append(f'<p class="domanda">{riga(x[:1].upper() + x[1:])}</p>')
        for k, c in enumerate(pronti, 1):
            corpo.append(f'<button type="button" class="copia" data-copia="messaggio{k}">Copia il messaggio</button>' + voce(
                "", "Leggi il messaggio", f'<textarea id="messaggio{k}" readonly lang="en" aria-label="Messaggio per Ratiba">{e(piano_testo(c["testo"]))}</textarea>'))
    for tipo, titolo, segno_ in (("mandato", "Mandati, aspetto la risposta", "mandato"), ("aperto", "Ancora aperti", "manca"), ("risolto", "Risolti", "fatto")):
        nomi = [c["nome"] for c in casi if c["tipo"] == tipo]
        if nomi:
            corpo.append(f"<h3>{titolo}</h3>" + '<ul class="pezzi">' + "".join(f'<li class="{segno_}">{riga(n)}</li>' for n in nomi) + "</ul>")
    return (f'<section id="ratiba"><h2>{oro("Per Ratiba")}</h2><p class="sotto">Le cose che nel gioco mancano o non tornano.</p>'
            + quadro("posta", "cancello", "".join(corpo) or "<p>Niente da segnalare.</p>") + "</section>")


def magazzino(d):
    per = {}
    for r in d["scorte"]:
        per.setdefault(r.get("Gruppo") or "Altro", []).append(r)
    corpo = ['<div class="cerca"><label for="cerca" class="solo-voce">Dove sta una cosa, nelle scorte o negli zaini</label>'
             '<input type="search" id="cerca" placeholder="Cerca nelle scorte e negli zaini" autocomplete="off"></div>'
             '<p id="conto" aria-live="polite"></p><ul id="trovati"></ul>']
    if d["finendo"]:
        corpo.append(f'<p class="finendo"><b>Sta finendo:</b> {riga(d["finendo"])}.</p>')
    for g in sorted(per, key=lambda g: GRUPPI.index(g) if g in GRUPPI else 99):
        corpo.append(voce("", "Grezzo, da lavorare" if g == "Grezzo" else g, "".join(
            f'<details class="voce scorta"><summary><span>{riga(r["Voce"])}</span><span>{e(quantita(r["Quanto"]))}</span></summary>'
            f'<div><p>{riga(r["Quanto"])}</p><p>{riga(r["Fonte"])}</p></div></details>' for r in per[g]), "gruppo"))
    return f'<section id="magazzino"><h2>{oro("Magazzino")}</h2>' + quadro("dispensa", "dispensa", "".join(corpo)) + "</section>"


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
    return f'<section id="resto" class="resto"><h2>{oro("Il resto")}</h2>' + "".join(voce("", titolo, '<ul class="dettagli">' + "".join(
        f"<li><strong>{riga(a)}:</strong> {riga(b)}</li>" for a, b in righe) + "</ul>", "gruppo") for titolo, righe in gruppi) + "</section>"


def pagina(d):
    t = d["turno"]
    prossimo = d["prossimi"][0][1] if d["prossimi"] else (quando(t) + timedelta(hours=4)).strftime("%Y-%m-%d_%H")
    giro = quando(t) + timedelta(hours=4, minutes=35)
    feriti = [f"{n}, {(d['lettura'].get(n) or {}).get('salute')}" for n in ORDINE
              if (d["lettura"].get(n) or {}).get("salute") not in (None, "Healthy")]
    figura, altrove = mappa(d)
    fuori = ["<!DOCTYPE html>", '<html lang="it">', "<head>", '<meta charset="utf-8">',
             '<meta name="viewport" content="width=device-width, initial-scale=1">', "<title>Ironhaven oggi</title>",
             '<meta name="claude:search" content="Pagina di stato di una partita al gioco Avasta, per il telefono. In testa una mappa '
             'dipinta della cittadella con le persone dove sono adesso, da toccare; poi gli ordini e gli esiti dei sei turni della '
             'giornata, i messaggi per lo sviluppatore, gli obiettivi con i pezzi pronti e quelli che mancano, il magazzino con una '
             'ricerca. Notte blu, cornici di rame, lettere d\'oro.">',
             CARATTERI + "<style>\n" + (QUI / "pagina.css").read_text(encoding="utf-8") + "</style>", "</head>", "<body>",
             f'<div class="atlante">{figura}<main>']
    # a che punto è la giornata
    pronti = sum(c["tipo"] == "da mandare" and bool(c["testo"]) for c in d["ratiba"])
    avvisi = [f'<a href="#ratiba">{"Un messaggio" if pronti == 1 else f"{pronti} messaggi"} per Ratiba</a>'] if pronti else []
    if d["aspettano"][1]:
        n = len(d["aspettano"][1])
        avvisi.append(f'<a href="#tocca">{"Una decisione tua" if n == 1 else f"{n} decisioni tue"}</a>')
    fuori.append(f'<header class="stato" id="stato" data-nome="{fase(prossimo)}" data-turno="{quando(prossimo).isoformat()}" data-giro="{giro.isoformat()}" '
                 f'data-oragiro="{giro:%H:%M}" data-orafine="{giro + timedelta(minutes=40):%H:%M}"><h1 class="solo-voce">Ironhaven oggi</h1>'
                 f'<p id="turno">{oro(fase(prossimo))}</p><p id="tra">alle {int(prossimo[-2:])}:00</p>'
                 f'<p class="salute">{e("Da curare: " + "; ".join(feriti)) if feriti else "Tutti e undici in salute"} dopo {con_articolo(t)}.'
                 f'{e(" Fuori dalla mappa: " + "; ".join(altrove) + ".") if altrove else ""}</p>'
                 + (f'<nav class="avvisi" aria-label="Tocca a te">{"".join(avvisi)}</nav>' if avvisi else "") + "</header>")
    # le persone e i sei turni
    fuori.append('<section id="giornata" style="margin-top:0"><div class="guida" id="guida">'
                 f'<button type="button" id="prima" aria-label="Persona prima">{FRECCIA.format("M20 12H4m7-7-7 7 7 7")}</button>'
                 '<div><select id="persona" aria-label="Scegli una persona"><option value="">Tutti e undici</option>'
                 + "".join(f'<option value="{n}">{n}</option>' for n in ORDINE) + "</select></div>"
                 f'<button type="button" id="dopo" aria-label="Persona dopo">{FRECCIA.format("M4 12h16m-7-7 7 7-7 7")}</button></div>')
    schede = [(x, f"{sum(y['Segno'].strip() == '✅' for y in d['esiti'][x])} su {len(d['esiti'][x])}", "", pannello_esiti(d, x)) for x in d["passati"]]
    schede += [(x, "in arrivo", "arriva", pannello_ordini(d, i, x)) for i, x in d["prossimi"]]
    scelta = d["prossimi"][0][1] if d["prossimi"] else t
    fuori.append('<div id="tutti"><div class="turni" role="tablist" aria-label="I turni della giornata">' + "".join(
        f'<button type="button" role="tab" id="t{x[-2:]}" aria-controls="p{x[-2:]}" aria-selected="{str(x == scelta).lower()}"'
        f'{"" if x == scelta else " tabindex=-1"} class="{c}"><b>{int(x[-2:])}</b><span>{fase(x)}</span><i>{sotto}</i></button>' for x, sotto, c, _ in schede) + "</div>")
    fuori.extend(f'<div role="tabpanel" id="p{x[-2:]}" aria-labelledby="t{x[-2:]}"{"" if x == scelta else " hidden"}>{corpo}</div>' for x, _, _, corpo in schede)
    fuori.append("</div>")
    fuori.extend(scheda(d, k, n) for k, n in enumerate(ORDINE, 1))
    fuori.append("</section>")
    if d["aspettano"][1]:
        fuori.append(f'<section id="tocca"><h2>{oro("Tocca a te")}</h2><ul class="dettagli">' + "".join(f"<li>{riga(x)}</li>" for x in d["aspettano"][1]) + "</ul></section>")
    fuori.append(posta(d))
    attivi = [p for p in d["progetti"] if p["tipo"] == "attivo"]
    fuori.append(f'<section id="obiettivi"><h2>{oro("Obiettivi")}</h2>' + "".join(obiettivo(p) for p in attivi) + "</section>")
    fuori.extend([magazzino(d), resto(d), "<footer>Dipinti dall'Atlante di Ironhaven. Le targhe dicono dove erano alla fine dell'ultimo turno letto.</footer></main></div>"])
    cose = [[n, v] for n in ORDINE for v in ((d["lettura"].get(n) or {}).get("voci") or [])]
    cose += [["Magazzino", piano_testo(r["Voce"]) + ": " + piano_testo(r["Quanto"])] for r in d["scorte"]]
    fuori.extend(['<script type="application/json" id="cose">' + json.dumps(cose, ensure_ascii=False).replace("</", "<\\/") + "</script>",
                  "<script>\n" + (QUI / "pagina.js").read_text(encoding="utf-8") + "</script>", RIPRISTINO, "</body>", "</html>"])
    return "\n".join(fuori) + "\n"


if __name__ == "__main__":
    UNICA = "--unica" in sys.argv
    USCITA.parent.mkdir(exist_ok=True)
    fine = USCITA.with_name("unica.html") if UNICA else USCITA
    fine.write_text(pagina(dati()), encoding="utf-8")
    if not UNICA:
        shutil.copytree(QUI / "arte", USCITA.parent / "arte", dirs_exist_ok=True)
    print(fine, fine.stat().st_size, "byte")
