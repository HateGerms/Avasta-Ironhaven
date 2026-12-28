"""Pagina «Ironhaven oggi» per il telefono di Davide. Elaborazione locale, senza rete.

Davide, 28 dicembre 2026, 02:02: una pagina da aprire dal telefono con chi fa cosa, i numeri, le decisioni che
aspettano lui, le macchine in scadenza e una ricerca su tutti gli zaini. Si rigenera a ogni giro con
`python3 strumenti/pagina.py` e si aggiorna come nuova versione dell'artefatto (operativa/pagina.md).

Dall'alto: a che punto è la giornata, che cosa aspetta Davide, i sei turni da toccare (ordini di quello che arriva,
esiti di quelli passati), gli obiettivi con i pezzi fatti, in lavorazione e da fare, il magazzino con la ricerca.
"""
import csv
from datetime import datetime, timedelta
import html
import json
from pathlib import Path
import re
from zoneinfo import ZoneInfo

import manutenzione as m

RADICE = Path(__file__).resolve().parents[1]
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
ESITI = {"❌": ("no", "non riuscito", "×"), "⚠️": ("parte", "in parte", "½"), "✅": ("ok", "riuscito", "✓")}
ARTICOLI = {"Midnight": "la ", "Afternoon": "l'", "Evening": "l'"}
POSTI = [("forge terrace", "In terrazza"), ("secondary", "Nei tunnel secondari"), ("old ore workings", "Nei tunnel secondari"),
         ("gatehouse", "Al cancello"), ("zone d", "In Zone D"), ("promenade", "In Zone D"), ("laborator", "In Zone D"),
         ("zone a", "Negli alloggi"), ("zone b", "Negli alloggi"), ("zone c", "Negli alloggi")]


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


def aspettano():
    """Le righe di «In attesa di Davide»; a quella su Ratiba si attaccano i messaggi ancora da mandare."""
    messaggi = [r["Testo"] for tab in tabelle(leggi("allineamenti/segnalazioni.md")) if tab and "Testo" in tab[0]
                for r in tab if r["Testo"].startswith("Hi ") and not r.get("Chiusura e fonte", "").startswith("Chiusa")]
    righe = [x[2:] for x in sezione(leggi("stato.md"), "In attesa di Davide").splitlines() if x.startswith("- ")]
    return [dict(testo=x, messaggi=messaggi if "Ratiba" in x else []) for x in righe]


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
    return dict(turno=t, piano=piano, prossimi=prossimi, passati=passati[-(6 - max(len(prossimi), 1)):], lettura=lettura,
                progetti=lavori, coda=coda, scorte=scorte, finendo=finendo.group(1) if finendo else "",
                aspettano=aspettano(), programma=programma(), zone=m.confermate(beni, tm), beni=beni,
                scadute=m.scadute(beni, tm), domani=domani)


# --- la pagina ---

CDN = "https://cdn.jsdelivr.net/npm/@fontsource/"
CARATTERI = "".join(f'<link rel="stylesheet" href="{CDN}{x}.css">\n' for x in (
    "saira-stencil-one@5.3.1/latin-400", "barlow@5.3.1/latin-400", "barlow@5.3.1/latin-600", "barlow-condensed@5.3.1/latin-600"))

STILE = """
/* Ferro alla forgia: caldo ciò che si lavora adesso, freddo ciò che è fatto, vuoto ciò che manca. Lo zolfo è per Davide. */
:root{color-scheme:light dark;--fondo:light-dark(#fff,#171211);--ink:light-dark(#241c19,#f1e9e5);--fioco:light-dark(#66574f,#b6a69e);
--filo:light-dark(#ded5d0,#3b302c);--piano:light-dark(#f4f0ee,#231b19);--caldo:light-dark(#c2370d,#ff8147);--freddo:light-dark(#3b302c,#d2c5be);
--zolfo:#ffd21f;--nero:#241c19;--titoli:'Barlow Condensed','Arial Narrow',sans-serif;--testo:Barlow,system-ui,-apple-system,sans-serif}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
@media (prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition:none!important}}
*{box-sizing:border-box;min-width:0}[hidden]{display:none!important}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--fondo);color:var(--ink);font:17px/1.42 var(--testo);overflow-x:clip}
h1,h2,h3,p,ul{margin:0}ul{list-style:none;padding:0}
h2{font:600 30px/1.05 var(--titoli)}h3{font:600 23px/1.1 var(--titoli)}
button,input{font:inherit;color:inherit}button{cursor:pointer}
:focus-visible{outline:3px solid var(--caldo);outline-offset:2px}
.fioco{color:var(--fioco);font-size:15px}
.fascia{padding:26px max(16px,calc(50vw - 560px))}
/* testata */
.cielo{position:relative;overflow:hidden;min-height:208px;color:#fff;background:linear-gradient(#241c19,#241c19) 0 100%/100% 10px no-repeat,linear-gradient(#5a120b,#a5260d 48%,#e8602a 88%);padding-block:18px 26px}
.cielo svg{position:absolute;inset:auto 0 0;width:100%;height:195px}
.cielo>:not(svg){position:relative}
h1{font:400 clamp(35px,9.6vw,52px)/1 'Saira Stencil One',Impact,sans-serif}
#adesso{font:600 22px/1.2 var(--titoli);margin-top:8px;max-width:25ch}
.cielo .fioco{color:#ffe3d6;max-width:30ch;margin-top:4px}
.cielo nav{display:flex;gap:18px;margin-top:4px}.cielo nav a{color:#fff;font-weight:600;padding:10px 0;text-underline-offset:4px}
/* tocca a te */
.tue{background:var(--zolfo);color:var(--nero);padding-block:18px 20px;display:grid;gap:10px}
.tue li+li{border-top:1px solid #a98500;padding-top:10px;margin-top:10px}
.tue button{min-height:44px;padding:8px 16px;margin-top:10px;border:0;border-radius:6px;background:var(--nero);color:#fff;font-weight:600}
.tue textarea{display:block;width:100%;height:9em;margin-top:10px;padding:10px;font:16px/1.4 var(--testo);color:var(--nero);background:#fff3bf;border:1px solid var(--nero);border-radius:6px}
/* righe che si aprono */
.voce{border-bottom:1px solid var(--filo)}
.voce>summary{list-style:none;cursor:pointer;display:grid;grid-template-columns:1.5em 1fr 16px;gap:8px;align-items:baseline;padding:11px 0;min-height:44px}
.voce>summary::-webkit-details-marker{display:none}
.voce>summary::after{content:'+';color:var(--fioco);font:600 22px/1 var(--titoli);text-align:right}
.voce[open]>summary::after{content:'\\2212'}
.voce>summary>b{font:600 20px/1.1 var(--titoli);color:var(--fioco)}
.voce>div{padding:0 24px 14px calc(1.5em + 8px);color:var(--fioco);font-size:16px;overflow-wrap:anywhere}
.voce>div p+p{margin-top:6px}
.nome{font:600 20px/1.1 var(--titoli);margin-right:4px}
.bollo{display:inline-block;background:var(--zolfo);color:var(--nero);font-size:14px;font-weight:600;padding:0 8px;border-radius:4px;margin-right:6px}
.no .bollo{background:var(--nero);color:#fff}
/* i sei turni */
.turni{display:grid;grid-template-columns:repeat(6,1fr);gap:3px}
.turni button{border:0;border-radius:6px 6px 0 0;padding:9px 0 8px;min-height:72px;background:var(--piano);color:var(--fioco);display:grid;justify-items:center;align-content:start;gap:1px;font:600 14px/1.15 var(--titoli)}
.turni b{font-size:25px;line-height:1;color:var(--ink)}
.turni [aria-selected=true]{background:var(--freddo);color:var(--fondo)}.turni [aria-selected=true] b{color:var(--fondo)}
.turni .arriva b{color:var(--caldo)}
.turni .arriva[aria-selected=true]{background:var(--caldo);color:light-dark(#fff,#1d0a02)}.turni .arriva[aria-selected=true] b{color:light-dark(#fff,#1d0a02)}
[role=tabpanel]{border-top:4px solid var(--freddo);padding-top:14px}.arriva-p[role=tabpanel]{border-color:var(--caldo)}
[role=tabpanel]>.fioco{margin:4px 0 6px}
.posti{margin-top:14px;font-size:16px;color:var(--fioco)}.posti b{color:var(--ink)}
/* obiettivi */
#obiettivi,#magazzino,#resto{display:grid;gap:18px;align-content:start;margin-top:40px}
#magazzino label{display:block;margin-bottom:6px}
.meta{display:grid;gap:8px;padding-bottom:16px;border-bottom:1px solid var(--filo)}
.meta header{display:flex;gap:10px;justify-content:space-between;align-items:baseline}
.meta header span{font:600 19px/1 var(--titoli);white-space:nowrap;color:var(--fioco)}
.barra{display:flex;gap:3px;height:16px}
.barra i,.pezzi li::before{background:var(--freddo);border:2px solid var(--freddo);border-radius:2px}
.barra i{flex:1}
.barra .adesso,.pezzi .adesso::before{background:var(--caldo);border-color:var(--caldo)}
.barra .manca,.pezzi .manca::before{background:none;border-color:var(--fioco)}
.pezzi h4{font:600 16px/1.2 var(--testo);margin:6px 0 2px}.pezzi h4.adesso{color:var(--caldo)}
.pezzi li{display:grid;grid-template-columns:12px 1fr;gap:9px;align-items:baseline;padding:2px 0}
.pezzi li::before{content:'';height:12px}
.meta .voce,.resto .voce:last-child{border:0}.meta .voce>summary,.gruppo>summary{grid-template-columns:1fr 16px;color:var(--fioco)}
.meta .voce>div,.gruppo>div{padding-left:0;padding-right:0}
.dettagli li{padding:7px 0;border-top:1px solid var(--filo)}.dettagli strong:first-child{color:var(--ink)}
/* magazzino */
input[type=search]{width:100%;min-height:48px;padding:10px 14px;font-size:17px;background:var(--piano);border:2px solid var(--freddo);border-radius:6px}
.finendo{background:var(--piano);padding:11px 14px;border-radius:6px}
.gruppo>summary{color:var(--ink);font:600 21px/1.2 var(--titoli)}
.gruppo>div{font-size:17px;color:var(--ink)}
.scorta>summary{grid-template-columns:11fr 12fr 16px;padding:8px 0;min-height:0}
.scorta>summary span:first-child{font-weight:600}
.scorta>div{padding-left:0}
.scorta:last-child{border:0}
#trovati li{padding:8px 0;border-bottom:1px solid var(--filo);overflow-wrap:anywhere}
@media (min-width:900px){.due{display:grid;grid-template-columns:1fr 1fr;gap:0 44px;padding-top:30px;align-items:start}.due>*{padding-inline:0}.due>#obiettivi{margin-top:0}.cielo{min-height:250px;padding-top:34px}.cielo svg{left:auto;width:513px;height:250px;-webkit-mask:linear-gradient(90deg,#0000,#000 45%);mask:linear-gradient(90deg,#0000,#000 45%)}}
"""

# Il vulcano: cielo, creste lontane, cono con la bocca accesa e la colata, la terrazza con le luci della forgia.
VULCANO = """<svg viewBox="0 -45 400 195" preserveAspectRatio="xMaxYMax slice" aria-hidden="true">
<defs><radialGradient id="bagliore"><stop offset="0" stop-color="#ffd45c"/><stop offset=".45" stop-color="#ff8a2e" stop-opacity=".6"/><stop offset="1" stop-color="#ff8a2e" stop-opacity="0"/></radialGradient>
<linearGradient id="colata" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffe07a"/><stop offset="1" stop-color="#f2571c"/></linearGradient></defs>
<path d="M0 116c36-20 58-8 92-18s52 12 88 2 60-26 100-12 78-6 120 8v54H0z" fill="#a5300f"/>
<circle cx="319" cy="40" r="78" fill="url(#bagliore)"/>
<path d="M176 150c58-18 88-62 118-112l10 7 9-5 10 6 9-7 12 4c20 42 34 72 56 87v20z" fill="#2b1f1b"/>
<path d="M294 38l10 7 9-5 10 6 9-7 12 4c-4 9-46 8-50-5z" fill="#ffc94a"/>
<path d="M344 43c20 42 34 72 56 87v20h-22c-20-30-34-64-46-104z" fill="#40302a"/>
<path d="M314 45c-4 16 8 24 1 40s-14 26-9 65h20c-4-36 8-44 9-62s-8-26-7-43z" fill="url(#colata)"/>
<path d="M214 122h64v7h-74z" fill="#51403a"/><path d="M226 122v-9h9v9zM241 122v-13h9v13zM256 122v-9h9v9z" fill="#ffc94a"/>
<path d="M0 138c70-10 120 6 190-2s140 6 210-2v16H0z" fill="#241c19"/></svg>"""

RIPRISTINO = ("<script type=\"module\">const h=self.claude?.hot,$=i=>document.getElementById(i),v=e=>/checkbox|radio/.test(e.type)?e.checked:e.value,was={},t={},L=new Promise(r=>addEventListener('DOMContentLoaded',r)).then(()=>document.querySelectorAll('input,textarea,select').forEach(e=>{if(/^[cr]|-o/.test(e.type)||!/[^a-z](file|select-m.*|pass(wd|words?|code|phrase|port)?|pwd|[a-z]*(secret|token)|(api|private)[\\W_]*keys?|cc(n.*)?|(credit|debit)?card(n.*)?|cv[vc]|security[\\W_]*(code|num.*)|ssn|iban|pin(code)?|t?otp|(account|routing)[\\W_]*n(um(ber)?|o)|one-time)[^a-z]/i.test(['',e.type,e.id,e.name,e.autocomplete,e.ariaLabel,e.placeholder,e.labels?.[0]?.textContent,''].join().replace(/[A-Z]+/g,c=>' '+c)))was[e.id]=v(e)}));let n=0;for(const x of['keydown','pointerdown'])addEventListener(x,e=>e.isTrusted&&(n=0),true);addEventListener('input',e=>{t[e.target.id]=1;h?.snapshot(()=>({_:Object.keys(t).filter(i=>i in was&&$(i)).map(i=>[i,was[i],v($(i))]),n:n+1}))},true);h?.ready(async d=>{await L;if((n=d.n|0)<9)d._?.forEach(([i,a,b])=>{const e=$(i),c=e&&v(e);if(e&&was[i]===a&&c!==b)if(b===!!b)e.click();else if(e.value=b,e.value!==b)e.value=c;else for(const x of['input','change'])e.dispatchEvent(new Event(x,{bubbles:true}))})})</script>")

COMANDI = """<script>
{
const $ = i => document.getElementById(i);
// A che punto è la giornata: si ricalcola da sola finché la pagina è aperta.
const a = $('adesso'), T = new Date(a.dataset.turno), G = new Date(a.dataset.giro), {nome, oragiro, orafine} = a.dataset;
const dico = () => {
  const n = Date.now(), min = Math.ceil((T - n) / 6e4), h = Math.floor(min / 60), r = min % 60;
  if (n < T) a.textContent = nome + ' fra ' + [h ? h + (h > 1 ? ' ore' : ' ora') : '', r || !h ? r + (r === 1 ? ' minuto' : ' minuti') : ''].filter(Boolean).join(' e ');
  else if (n < G) a.textContent = nome + ' in calcolo sul sito. Il giro parte alle ' + oragiro;
  else if (n - G < 40 * 6e4) a.textContent = nome + ' risolto. Il giro delle ' + oragiro + ' aggiorna la pagina entro le ' + orafine;
  else a.textContent = 'Il giro delle ' + oragiro + ' non ha aggiornato la pagina. Se manca anche il suo messaggio, scrivi «giro» in chat';
};
dico(); setInterval(dico, 3e4);
// I sei turni.
const tasti = [...document.querySelectorAll('[role=tab]')];
const apri = t => tasti.forEach(x => { const s = x === t; x.setAttribute('aria-selected', s); x.tabIndex = s ? 0 : -1; $(x.getAttribute('aria-controls')).hidden = !s; });
tasti.forEach((t, i) => {
  t.onclick = () => apri(t);
  t.onkeydown = e => { const d = {ArrowRight: 1, ArrowLeft: -1}[e.key]; if (d) { e.preventDefault(); const x = tasti[(i + d + tasti.length) % tasti.length]; apri(x); x.focus(); } };
});
// Copia dei messaggi pronti.
document.querySelectorAll('[data-copia]').forEach(b => b.onclick = async () => {
  const t = $(b.dataset.copia);
  try { await navigator.clipboard.writeText(t.value); b.textContent = 'Copiato'; }
  catch { t.hidden = false; t.focus(); t.select(); b.textContent = 'Tieni premuto sul testo e copia'; }
});
// Dove sta: zaini e magazzino insieme.
const cose = JSON.parse($('cose').textContent), campo = $('cerca'), lista = $('trovati'), conto = $('conto');
const cerca = () => {
  const parole = campo.value.toLowerCase().split(/\\s+/).filter(Boolean);
  lista.textContent = '';
  if (!parole.length) { conto.textContent = ''; return; }
  const trovati = cose.filter(z => parole.every(p => z[1].toLowerCase().includes(p)));
  conto.textContent = trovati.length ? trovati.length + (trovati.length === 1 ? ' voce' : ' voci') : 'Niente con queste parole. Negli zaini i nomi sono in inglese, per esempio light stone.';
  for (const [chi, voce] of trovati.slice(0, 60)) {
    const li = document.createElement('li'), n = document.createElement('span');
    n.className = 'nome'; n.textContent = chi; li.append(n, ' ' + voce); lista.append(li);
  }
};
campo.addEventListener('input', cerca); cerca();
}
</script>"""


def e(testo):
    return html.escape(testo, quote=False)


def voce(davanti, sommario, dentro, classe=""):
    prima = f"<b>{davanti}</b>" if davanti else ""
    return f'<details class="voce{" " + classe if classe else ""}"><summary>{prima}<span>{sommario}</span></summary><div>{dentro}</div></details>'


def pannello_ordini(d, i, t):
    testi, breve = d["piano"]["testi"], d["piano"].get("in_breve", {})
    righe = []
    for k, n in enumerate(ORDINE, 1):
        testo = (testi.get(n) or [None] * (i + 1))[i]
        it = (breve.get(n) or [None] * (i + 1))[i]
        if testo:
            righe.append(voce(k, f'<span class="nome">{n}</span> {e(it or "")}', f'<p lang="en">{e(testo)}</p>'))
    return (f"<h2>{fase(t)}, ordini delle {int(t[-2:])}:00</h2>"
            '<p class="fioco">Per cambiarne uno dimmi il numero in chat. Tocca una riga per il testo in inglese.</p>' + "".join(righe))


def pannello_esiti(d, t):
    tutti = esiti(t)
    chiave = {k: i for i, k in enumerate(ESITI)}
    righe = []
    for r in sorted(tutti, key=lambda r: chiave.get(r["Segno"].strip(), 1)):
        c, parola, marca = ESITI.get(r["Segno"].strip(), ("parte", "da leggere", "½"))
        fatto, numeri = r.get("Che cosa è successo", ""), piano_testo(r.get("Numeri", "")).strip("— ")
        corto = in_breve(piano_testo(r.get("Ordine", "")), 80) + (f": {numeri}" if numeri else "")
        bollo = f'<span class="bollo">{parola}</span>' if c != "ok" else ""
        righe.append(voce(marca, f'<span class="nome">{r["Chi"]}</span> {bollo}{e(corto)}', f"<p>{riga(fatto)}</p>", c))
    conta = {k: sum(r["Segno"].strip() == k for r in tutti) for k in ESITI}
    parole = [f"{conta[k]} {p if conta[k] == 1 else q}" for k, p, q in (("✅", "riuscito", "riusciti"), ("⚠️", "in parte", "in parte"),
                                                                       ("❌", "non riuscito", "non riusciti")) if conta[k]]
    testa = f"<h2>{turno_in_parole(t)}</h2>" + f'<p class="fioco">{", ".join(parole)}. Tocca una riga per il racconto.</p>'
    if t == d["turno"]:
        dove = {}
        for n in ORDINE:
            luogo = (d["lettura"].get(n) or {}).get("luogo") or ""
            nome = next((v for k, v in POSTI if k in luogo.lower()), luogo or "Posto non letto")
            dove.setdefault(nome, []).append(n)
        righe.append('<p class="posti">' + "<br>".join(f"<b>{e(k)}</b> {', '.join(v)}" for k, v in dove.items()) + "</p>")
    return testa + "".join(righe)


def pannello_meta(p):
    per = {k: [x for x in p["pezzi"] if x["segno"] == k] for k in ("fatto", "adesso", "manca", "fermo")}
    fatti, tutti = len(per["fatto"]), len(p["pezzi"])
    barra = "".join(f'<i class="{x["segno"]}"></i>' for k in ("fatto", "adesso", "manca", "fermo") for x in per[k])
    elenco = ""
    for k, titolo in (("adesso", "Si lavora adesso"), ("manca", "Da fare"), ("fermo", "Fermo")):
        if per[k]:
            elenco += f'<h4 class="{k}">{titolo}</h4><ul>' + "".join(f'<li class="{k}">{riga(x["nome"])}</li>' for x in per[k]) + "</ul>"
    tutto = f"<p>{riga(p['obiettivo'])}</p>" + '<ul class="dettagli">' + "".join(
        f'<li><strong>{riga(x["nome"])}</strong> · {riga(x["testo"])}</li>' for k in ("adesso", "manca", "fermo", "fatto") for x in per[k]) + "</ul>"
    return (f'<article class="meta"><header><h3>{riga(p["titolo"])}</h3><span>{fatti} su {tutti}</span></header>'
            f'<div class="barra" role="img" aria-label="{fatti} pezzi fatti, {len(per["adesso"])} in lavorazione, {len(per["manca"])} da fare">{barra}</div>'
            f'<div class="pezzi">{elenco}</div>' + voce("", "Tutti i pezzi, uno per uno", tutto) + "</article>")


def pagina(d):
    t = d["turno"]
    prossimo = d["prossimi"][0][1] if d["prossimi"] else (quando(t) + timedelta(hours=4)).strftime("%Y-%m-%d_%H")
    giro = quando(t) + timedelta(hours=4, minutes=35)
    feriti = [f"{n}, {(d['lettura'].get(n) or {}).get('salute')}" for n in ORDINE
              if (d["lettura"].get(n) or {}).get("salute") not in (None, "Healthy")]
    fuori = ["<!DOCTYPE html>", '<html lang="it">', "<head>", '<meta charset="utf-8">',
             '<meta name="viewport" content="width=device-width, initial-scale=1">', "<title>Ironhaven oggi</title>",
             '<meta name="claude:search" content="Pagina di stato di una partita al gioco Avasta, per il telefono. In testa dice '
             'fra quanto arriva il prossimo turno e che cosa aspetta il giocatore; poi i sei turni della giornata da toccare, con '
             'gli ordini e gli esiti di ogni personaggio, gli obiettivi con i pezzi fatti e quelli che mancano, il magazzino e una '
             'ricerca fra zaini e scorte. Un vulcano acceso in testata, righe che si aprono, chiara o scura.">',
             CARATTERI + "<style>" + STILE + "</style>", "</head>", "<body>"]
    # testata
    fuori.append(f'<header class="cielo fascia">{VULCANO}<h1>Ironhaven oggi</h1>'
                 f'<p id="adesso" data-nome="{fase(prossimo)}" data-turno="{quando(prossimo).isoformat()}" data-giro="{giro.isoformat()}" '
                 f'data-oragiro="{giro:%H:%M}" data-orafine="{giro + timedelta(minutes=40):%H:%M}">{fase(prossimo)} alle {int(prossimo[-2:])}:00</p>'
                 f'<p class="fioco">{e("Da curare: " + "; ".join(feriti)) if feriti else "Tutti e undici in salute"} dopo {con_articolo(t)}</p>'
                 '<nav aria-label="Vai a"><a href="#obiettivi">Obiettivi</a><a href="#magazzino">Magazzino</a></nav></header>')
    # tocca a te
    if d["aspettano"]:
        fuori.append('<section class="tue fascia"><h2>Aspetta te</h2><ul>')
        k = 0
        for x in d["aspettano"]:
            detto = re.sub(r"\s*Testo pronto in (\[[^\]]+\]\([^)]*\)|[^.]*)\.", "", x["testo"]) if x["messaggi"] else x["testo"]
            fuori.append(f"<li><p>{riga(detto)}</p>")
            for testo in x["messaggi"]:
                k += 1
                fuori.append(f'<button type="button" data-copia="messaggio{k}">Copia il messaggio</button>'
                             f'<textarea id="messaggio{k}" readonly hidden aria-label="Messaggio da copiare">{e(piano_testo(testo))}</textarea>')
            fuori.append("</li>")
        fuori.append("</ul></section>")
    # i sei turni
    fuori.append('<main class="due fascia"><section id="turni" class="fascia-t"><div class="turni" role="tablist" aria-label="I turni della giornata">')
    schede = []
    for x in d["passati"]:
        r = esiti(x)
        schede.append((x, f"{sum(y['Segno'].strip() == '✅' for y in r)} su {len(r)}", "", pannello_esiti(d, x)))
    for i, x in d["prossimi"]:
        schede.append((x, "in arrivo", "arriva", pannello_ordini(d, i, x)))
    scelta = d["prossimi"][0][1] if d["prossimi"] else t
    for x, sotto, c, _ in schede:
        s = x == scelta
        fuori.append(f'<button type="button" role="tab" id="t{x[-2:]}" aria-controls="p{x[-2:]}" aria-selected="{str(s).lower()}"'
                     f'{"" if s else " tabindex=-1"} class="{c}"><b>{int(x[-2:])}</b>{fase(x)}<br>{sotto}</button>')
    fuori.append("</div>")
    for x, _, c, corpo in schede:
        fuori.append(f'<div role="tabpanel" id="p{x[-2:]}" aria-labelledby="t{x[-2:]}"{" class=arriva-p" if c else ""}{"" if x == scelta else " hidden"}>{corpo}</div>')
    fuori.append("</section>")
    # obiettivi
    attivi = [p for p in d["progetti"] if p["tipo"] == "attivo"]
    fuori.append('<section id="obiettivi"><h2>Obiettivi</h2>' + "".join(pannello_meta(p) for p in attivi) + "</section>")
    # magazzino
    fuori.append('<section id="magazzino"><h2>Magazzino</h2><div><label for="cerca" class="fioco">Dove sta una cosa, negli zaini o nelle scorte</label>'
                 '<input type="search" id="cerca" placeholder="mattoni, light stone, volt" autocomplete="off">'
                 '<p class="fioco" id="conto" aria-live="polite"></p><ul id="trovati"></ul></div>')
    if d["finendo"]:
        fuori.append(f'<p class="finendo"><strong>Sta finendo:</strong> {riga(d["finendo"])}</p>')
    fuori.append("<div>")
    per = {}
    for r in d["scorte"]:
        per.setdefault(r.get("Gruppo") or "Altro", []).append(r)
    for g in sorted(per, key=lambda g: GRUPPI.index(g) if g in GRUPPI else 99):
        corpo = "".join(
            f'<details class="voce scorta"><summary><span>{riga(r["Voce"])}</span><span>{e(quantita(r["Quanto"]))}</span></summary>'
            f'<div><p>{riga(r["Quanto"])}</p><p>{riga(r["Fonte"])}</p></div></details>' for r in per[g])
        titolo = "Grezzo, da lavorare" if g == "Grezzo" else g
        fuori.append(f'<details class="voce gruppo"{" open" if g == GRUPPI[0] else ""}><summary><span>{titolo} ({len(per[g])})</span></summary><div>{corpo}</div></details>')
    fuori.append("</div></section>")
    # il resto
    fermi = [p for p in d["progetti"] if p["tipo"] == "fermo"]
    finiti = [p for p in d["progetti"] if p["tipo"] == "finito"]
    beni = d["beni"]
    fatte = sum(len(v[0]) for v in d["zone"].values())
    tutte = fatte + sum(len(v[1]) for v in d["zone"].values())
    casa = [beni[k]["bene"] for k in d["scadute"] if beni[k]["accesso"] not in m.FUORI]
    lontane = [beni[k]["bene"] for k in d["scadute"] if beni[k]["accesso"] in m.FUORI]
    macchine = "".join(f"<li><strong>{a}</strong> · {e(', '.join(b)) if b else 'nessuna'}</li>" for a, b in
                       (("Scadute in casa", casa), ("Scadono domani", d["domani"]), ("Scadute fuori dalle mura", lontane)))
    fuori.append('<section id="resto"><h2>Il resto</h2><div class="resto">')
    fuori.append(voce("", "Fermi e in coda", '<ul class="dettagli">' + "".join(
        f"<li><strong>{riga(p['titolo'])}</strong> · {riga(p['pausa'])}</li>" for p in fermi) + "".join(
        f"<li><strong>{riga(x['titolo'])}</strong> · {riga(x['testo'])}</li>" for x in d["coda"]) + "</ul>", "gruppo"))
    fuori.append(voce("", "Finiti", '<ul class="dettagli">' + "".join(
        f"<li><strong>{riga(p['titolo'])}</strong> · {riga(p['obiettivo'] or p['nota'])}</li>" for p in finiti) + "</ul>", "gruppo"))
    fuori.append(voce("", "Cose che controllo ai prossimi giri", '<ul class="dettagli">' + "".join(
        f"<li><strong>{riga(x['titolo'])}</strong> · {e(turno_in_parole(x['turno']))}</li>" for x in d["programma"]) + "</ul>", "gruppo"))
    fuori.append(voce("", f"Macchine nominate dal narratore: {fatte} su {tutte}", f'<ul class="dettagli">{macchine}</ul>', "gruppo"))
    fuori.append("</div></section></main>")
    cose = [[n, v] for n in ORDINE for v in ((d["lettura"].get(n) or {}).get("voci") or [])]
    cose += [["Magazzino", piano_testo(r["Voce"]) + ": " + piano_testo(r["Quanto"])] for r in d["scorte"]]
    fuori.extend(['<script type="application/json" id="cose">' + json.dumps(cose, ensure_ascii=False).replace("</", "<\\/") + "</script>",
                  COMANDI, RIPRISTINO, "</body>", "</html>"])
    return "\n".join(fuori) + "\n"


if __name__ == "__main__":
    USCITA.parent.mkdir(exist_ok=True)
    USCITA.write_text(pagina(dati()), encoding="utf-8")
    print(USCITA, USCITA.stat().st_size, "byte")
