"""Pagina «Ironhaven oggi» per il telefono di Davide. Elaborazione locale, senza rete.

Davide, 28 dicembre 2026, 02:02: una pagina da aprire dal telefono con chi fa cosa, i numeri, le decisioni
che aspettano lui, le macchine in scadenza e una ricerca su tutti gli zaini. Si rigenera a ogni giro con
`python3 strumenti/pagina.py` e si pubblica come nuova versione dell'artefatto (operativa/pagina.md).
"""
import csv
import html
import json
from pathlib import Path
import re

import manutenzione as m

RADICE = Path(__file__).resolve().parents[1]
USCITA = RADICE / "pagina" / "index.html"
ORDINE = ["Vera", "Nyx", "Iris", "Julia", "Varrik", "Aeryth", "Drogath", "Nymeris", "Gromm", "Baldrik", "Durin"]
FASI = {"02": "Pre-dawn", "06": "Morning", "10": "Noon", "14": "Afternoon", "18": "Evening", "22": "Midnight"}
MESI = ["gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio", "agosto", "settembre", "ottobre",
        "novembre", "dicembre"]


def turno_in_parole(t):
    """2026-12-28_06 -> Morning del 28 dicembre."""
    return f"{FASI[t[-2:]]} del {int(t[8:10])} {MESI[int(t[5:7]) - 1]}"


def leggi(percorso):
    p = RADICE / percorso
    return p.read_text(encoding="utf-8") if p.exists() else ""


def riga(testo):
    """Una riga di markdown in HTML: via i collegamenti, grassetto e codice tenuti."""
    testo = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", testo)
    testo = html.escape(testo.strip(), quote=False)
    testo = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", testo)
    return re.sub(r"`([^`]+)`", r"<code>\1</code>", testo)


def celle(r):
    return [c.strip() for c in re.split(r"(?<!\\)\|", r.strip().strip("|"))]


def tabelle(testo):
    """Tutte le tabelle del testo: liste di dizionari intestazione -> cella."""
    fuori, righe = [], testo.splitlines()
    i = 0
    while i < len(righe) - 1:
        if righe[i].startswith("|") and re.match(r"^\|[\s:|-]+\|$", righe[i + 1].strip()):
            teste = celle(righe[i])
            j, corpo = i + 2, []
            while j < len(righe) and righe[j].startswith("|"):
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


def ultimo_piano():
    piani = sorted(p for p in (RADICE / "piani").glob("*.json") if re.fullmatch(r"\d{4}-\d\d-\d\d_\d\d", p.stem))
    return json.loads(piani[-1].read_text(encoding="utf-8"))


def dati():
    piano = ultimo_piano()
    t = piano["turno"]
    stato = leggi("stato.md")
    lettura = json.loads(leggi(f"letture/{t}.json") or "{}")
    registro = leggi(f"registri/{t}.md")
    esiti = {}
    for tab in tabelle(registro):
        if tab and "Chi" in tab[0]:
            esiti = {r["Chi"]: r for r in tab}
            break
    progetti = []
    testo = leggi("allineamenti/progetti.md")
    for mm in re.finditer(r"(?m)^## (\d+)\. (.+)$", testo):
        corpo = sezione(testo, mm.group(1) + ". " + mm.group(2))
        ob = re.search(r"(?m)^\*\*Obiettivo\*\* · (.+)$", corpo)
        pausa = re.search(r"(?m)^> (.+)$", corpo)
        libero = [x.strip() for x in corpo.splitlines()
                  if x.strip() and not x.startswith(("|", ">", "**Obiettivo", "**Scorte"))]
        tab = tabelle(corpo)
        progetti.append(dict(titolo=mm.group(2), obiettivo=ob.group(1) if ob else "", pausa=pausa.group(1) if pausa else "",
                             nota=libero[0] if libero and not tab else "", pezzi=tab[0] if tab else []))
    scorte = (tabelle(sezione(leggi("allineamenti/scorte.md"), "Scorte")) or [[]])[0]
    with (RADICE / "allineamenti" / "beni.csv").open(encoding="utf-8", newline="") as f:
        elenco = list(csv.DictReader(f))
    eventi = [json.loads(r) for r in leggi("allineamenti/aron.jsonl").splitlines() if r.strip()]
    beni = m.ricostruisci(elenco, eventi)
    tm = eventi[-1]["turno"]
    zone = m.confermate(beni, tm)
    oggi = m.oggi(tm)
    domani = [beni[k]["bene"] for k, b in m.seguite(beni).items()
              if not b["assenza"] and m.scadenza(b) and (m.scadenza(b) - oggi).days == 1]
    programma = []
    for r in leggi("attese.md").splitlines():
        mm = re.match(r"^\| \*\*(.+?)\*\*", r)
        quando = re.search(r"\[scade (\d{4}-\d\d-\d\d_\d\d)\]\s*(.*?)\s*\|?\s*$", r)
        if mm and quando:
            cosa = re.sub(r"\(\[[^\]]+\]\([^)]*\)(, \[[^\]]+\]\([^)]*\))*\)", "", quando.group(2)).strip()
            cosa = re.split(r"(?<=[.;])\s", cosa)[0].rstrip(";")
            programma.append(dict(titolo=mm.group(1), turno=quando.group(1),
                                  cosa=cosa if len(cosa) <= 220 else cosa[:217].rsplit(" ", 1)[0] + "…"))
    programma.sort(key=lambda x: x["turno"])
    prossimo = re.search(r"(?m)^\*\*Prossimo turno\*\* · (.+)$", stato)
    aspettano = [x[2:] for x in sezione(stato, "In attesa di Davide").splitlines() if x.startswith("- ")]
    return dict(turno=t, piano=piano, lettura=lettura, esiti=esiti, progetti=progetti, scorte=scorte, zone=zone, beni=beni,
                scadute=m.scadute(beni, tm), domani=domani, programma=programma, aspettano=aspettano,
                prossimo=prossimo.group(1) if prossimo else "")


STILE = """
:root{--bg:#eceff1;--surface:#fff;--ink:#1b2125;--muted:#58646b;--line:#d2d8dc;--accent:#a3531a;--ok:#1d7548;--warn:#8a5d00;--bad:#b3261e;
--font-d:'Barlow Condensed','Arial Narrow',sans-serif;--font-b:'IBM Plex Sans',system-ui,-apple-system,sans-serif}
/* Una colonna da telefono: righe piatte separate da filetti, un solo blocco in evidenza per le decisioni di Davide. */
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){color-scheme:dark;--bg:#14181b;--surface:#1d2327;--ink:#e7eaec;--muted:#9aa5ab;--line:#2f383e;--accent:#e59150;--ok:#58c08a;--warn:#e0b44c;--bad:#f0857c}}
:root[data-theme="dark"]{color-scheme:dark;--bg:#14181b;--surface:#1d2327;--ink:#e7eaec;--muted:#9aa5ab;--line:#2f383e;--accent:#e59150;--ok:#58c08a;--warn:#e0b44c;--bad:#f0857c}
@media (prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition:none!important}}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.45 var(--font-b)}
main{max-width:680px;margin:0 auto;padding:16px 16px 48px;display:flex;flex-direction:column;gap:28px}
h1,h2{font-family:var(--font-d);font-weight:600;letter-spacing:.02em;margin:0;text-wrap:balance}
h1{font-size:2.3rem;line-height:1}
h2{font-size:1.45rem;text-transform:uppercase;color:var(--accent);padding-bottom:6px;border-bottom:2px solid var(--accent)}
p{margin:0}
.sotto{color:var(--muted);font-size:.92rem}
nav{display:flex;flex-wrap:wrap;gap:6px 14px;font-size:.92rem}
nav a{color:var(--accent);text-decoration:none;border-bottom:1px solid currentColor}
a:focus-visible,summary:focus-visible,input:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
section{display:flex;flex-direction:column;gap:10px;scroll-margin-top:12px}
ul{list-style:none;margin:0;padding:0;display:flex;flex-direction:column}
li{padding:9px 0;border-bottom:1px solid var(--line)}
li:last-child{border-bottom:0}
.nome{font-family:var(--font-d);font-size:1.2rem;font-weight:600;letter-spacing:.02em}
.riga{display:flex;gap:8px;align-items:baseline;justify-content:space-between}
.pill{font-size:.78rem;font-weight:600;padding:1px 8px;border-radius:999px;border:1px solid currentColor;white-space:nowrap}
.ok{color:var(--ok)}.warn{color:var(--warn)}.bad{color:var(--bad)}
.num{font-variant-numeric:tabular-nums;color:var(--ink);font-weight:500}
.tue{background:var(--surface);border-left:5px solid var(--accent);padding:12px 14px;gap:6px}
.tue li{border:0;padding:3px 0}
details{border-bottom:1px solid var(--line);padding:8px 0}
details:last-of-type{border-bottom:0}
summary{cursor:pointer;font-family:var(--font-d);font-size:1.2rem;font-weight:600;letter-spacing:.02em}
details p,details ul{margin-top:8px}
.en{font-size:.85rem;color:var(--muted);margin-top:4px}
input[type=search]{width:100%;font:inherit;padding:11px 12px;border:2px solid var(--accent);border-radius:6px;background:var(--surface);color:var(--ink)}
#trovati li{padding:7px 0}
table{width:100%;border-collapse:collapse;font-size:.94rem}
td{padding:7px 0;border-bottom:1px solid var(--line);vertical-align:top}
td:first-child{padding-right:12px;font-weight:500;width:38%}
.scroll{overflow-x:auto}
"""

RIPRISTINO = ("<script type=\"module\">const h=self.claude?.hot,$=i=>document.getElementById(i),v=e=>/checkbox|radio/.test(e.type)?e.checked:e.value,was={},t={},L=new Promise(r=>addEventListener('DOMContentLoaded',r)).then(()=>document.querySelectorAll('input,textarea,select').forEach(e=>{if(/^[cr]|-o/.test(e.type)||!/[^a-z](file|select-m.*|pass(wd|words?|code|phrase|port)?|pwd|[a-z]*(secret|token)|(api|private)[\\W_]*keys?|cc(n.*)?|(credit|debit)?card(n.*)?|cv[vc]|security[\\W_]*(code|num.*)|ssn|iban|pin(code)?|t?otp|(account|routing)[\\W_]*n(um(ber)?|o)|one-time)[^a-z]/i.test(['',e.type,e.id,e.name,e.autocomplete,e.ariaLabel,e.placeholder,e.labels?.[0]?.textContent,''].join().replace(/[A-Z]+/g,c=>' '+c)))was[e.id]=v(e)}));let n=0;for(const x of['keydown','pointerdown'])addEventListener(x,e=>e.isTrusted&&(n=0),true);addEventListener('input',e=>{t[e.target.id]=1;h?.snapshot(()=>({_:Object.keys(t).filter(i=>i in was&&$(i)).map(i=>[i,was[i],v($(i))]),n:n+1}))},true);h?.ready(async d=>{await L;if((n=d.n|0)<9)d._?.forEach(([i,a,b])=>{const e=$(i),c=e&&v(e);if(e&&was[i]===a&&c!==b)if(b===!!b)e.click();else if(e.value=b,e.value!==b)e.value=c;else for(const x of['input','change'])e.dispatchEvent(new Event(x,{bubbles:true}))})})</script>")

CERCA = """<script>
const zaini = JSON.parse(document.getElementById('zaini').textContent);
const campo = document.getElementById('cerca'), lista = document.getElementById('trovati'), conto = document.getElementById('conto');
function cerca() {
  const parole = campo.value.toLowerCase().split(/\\s+/).filter(Boolean);
  lista.textContent = '';
  if (!parole.length) { conto.textContent = zaini.length + ' voci in undici zaini. Scrivi una o più parole, anche in inglese.'; return; }
  const trovati = zaini.filter(z => parole.every(p => z[1].toLowerCase().includes(p)));
  conto.textContent = trovati.length ? trovati.length + (trovati.length === 1 ? ' voce trovata' : ' voci trovate') : 'Niente con queste parole. Prova il nome inglese, per esempio light stone.';
  for (const [chi, voce] of trovati.slice(0, 60)) {
    const li = document.createElement('li'), n = document.createElement('span');
    n.className = 'nome'; n.textContent = chi;
    li.append(n, document.createTextNode(' · ' + voce));
    lista.append(li);
  }
}
campo.addEventListener('input', cerca); cerca();
</script>"""


def pagina(d):
    t, piano = d["turno"], d["piano"]
    e = html.escape
    fuori = ["<!DOCTYPE html>", '<html lang="it">', "<head>", '<meta charset="utf-8">',
             '<meta name="viewport" content="width=device-width, initial-scale=1">',
             "<title>Ironhaven oggi</title>",
             '<meta name="claude:search" content="Pagina di stato di una partita al gioco Avasta, per il telefono. '
             'Mostra che cosa fa ogni personaggio nel turno, come è andato il turno prima, i progetti, le scorte e le '
             'macchine da tenere vive, con una ricerca fra gli oggetti negli zaini. Una colonna semplice, chiara o scura.">',
             '<link rel="preconnect" href="https://fonts.googleapis.com">',
             '<link href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@600&family=IBM+Plex+Sans:wght@400;500;600&display=swap" rel="stylesheet">',
             "<style>" + STILE + "</style>", "</head>", "<body>", "<main>",
             "<header>", "<h1>Ironhaven oggi</h1>",
             f'<p class="sotto">Aggiornata dopo la {e(turno_in_parole(t))}. Prossimo turno: {riga(d["prossimo"].split(". ")[0])}.</p>', "</header>",
             '<nav aria-label="Sezioni"><a href="#zaini-cerca">Cerca</a><a href="#ordini">Ordini</a><a href="#esiti">Esiti</a>'
             '<a href="#programma">In programma</a><a href="#progetti">Progetti</a><a href="#scorte">Scorte</a>'
             '<a href="#macchine">Macchine</a></nav>']
    # decisioni di Davide
    fuori.append('<section class="tue" aria-label="Aspettano te"><h2>Aspettano te</h2><ul>')
    fuori.extend(f"<li>{riga(x)}</li>" for x in d["aspettano"]) if d["aspettano"] else fuori.append("<li>Niente in attesa.</li>")
    fuori.append("</ul></section>")
    # ricerca
    voci = [[n, v] for n in ORDINE for v in (d["lettura"].get(n, {}).get("voci") or [])]
    fuori.extend(['<section id="zaini-cerca"><h2>Cerca negli zaini</h2>',
                  '<label class="sotto" for="cerca">Dove sta un oggetto: cerca nel Gear di tutti e undici.</label>',
                  '<input type="search" id="cerca" placeholder="light stone, ray gun, volt…" autocomplete="off">',
                  '<p class="sotto" id="conto"></p>', '<ul id="trovati" aria-live="polite"></ul>', "</section>"])
    # ordini
    fuori.append('<section id="ordini"><h2>Ordini scritti</h2>')
    breve = piano.get("in_breve", {})
    for i, dest in enumerate(piano["destinazioni"]):
        fuori.append(f"<details{' open' if i == 0 else ''}><summary>{e(turno_in_parole(dest))}</summary><ul>")
        for n in ORDINE:
            testo = (piano["testi"].get(n) or [None] * (i + 1))[i]
            it = (breve.get(n) or [None] * (i + 1))[i]
            if not testo:
                continue
            fuori.append(f'<li><span class="nome">{e(n)}</span> · {e(it) if it else ""}<p class="en" lang="en">{e(testo)}</p></li>')
        fuori.append("</ul></details>")
    fuori.append("</section>")
    # esiti
    fuori.append(f'<section id="esiti"><h2>Com\'è andata la {e(turno_in_parole(t))}</h2><ul>')
    classe = {"✅": ("ok", "riuscito"), "⚠️": ("warn", "in parte"), "❌": ("bad", "no")}
    for n in ORDINE:
        r, scheda = d["esiti"].get(n, {}), d["lettura"].get(n, {})
        c, parola = classe.get(r.get("Segno", "").strip(), ("warn", "da leggere"))
        salute = scheda.get("salute") or ""
        fuori.append(f'<li><div class="riga"><span class="nome">{e(n)}</span><span class="pill {c}">{parola}</span></div>'
                     f'<p>{riga(r.get("Che cosa è successo", "Nessun esito registrato."))}</p>'
                     + (f'<p class="num">{riga(r["Numeri"])}</p>' if r.get("Numeri") else "")
                     + f'<p class="sotto">{e(salute)}{" · " if salute else ""}{e(scheda.get("luogo") or "")}</p></li>')
    fuori.append("</ul></section>")
    # in programma
    fuori.append('<section id="programma"><h2>In programma</h2><ul>')
    for x in d["programma"]:
        fuori.append(f'<li><div class="riga"><span class="nome">{riga(x["titolo"])}</span>'
                     f'<span class="pill">{e(turno_in_parole(x["turno"]))}</span></div><p>{riga(x["cosa"])}</p></li>')
    fuori.append("</ul></section>")
    # progetti
    fuori.append('<section id="progetti"><h2>Progetti</h2>')
    for p in d["progetti"]:
        fuori.append(f"<details><summary>{riga(p['titolo'])}{' · in pausa' if p['pausa'] else ''}</summary>")
        for x in (p["pausa"], p["obiettivo"], p["nota"]):
            if x:
                fuori.append(f"<p>{riga(x)}</p>")
        if p["pezzi"]:
            fuori.append("<ul>")
            fuori.extend(f"<li><strong>{riga(r.get('Pezzo', ''))}</strong> · {riga(r.get('Stato', ''))}</li>" for r in p["pezzi"])
            fuori.append("</ul>")
        fuori.append("</details>")
    fuori.append("</section>")
    # scorte
    fuori.append('<section id="scorte"><h2>Scorte</h2><div class="scroll"><table>')
    fuori.extend(f'<tr><td>{riga(r.get("Voce", ""))}</td><td><span class="num">{riga(r.get("Quanto", ""))}</span>'
                 f'<br><span class="sotto">{riga(r.get("Fonte", ""))}</span></td></tr>' for r in d["scorte"])
    fuori.append("</table></div></section>")
    # macchine
    fatte = sum(len(v[0]) for v in d["zone"].values())
    tutte = fatte + sum(len(v[1]) for v in d["zone"].values())
    beni = d["beni"]
    fuori.append(f'<section id="macchine"><h2>Macchine</h2><p><span class="num">{fatte} su {tutte}</span> nominate dal narratore '
                 f"negli ultimi {m.FRESCA} giorni. Le altre vanno fatte nominare, o rischiano di sparire dal racconto.</p><ul>")
    casa = [beni[k]["bene"] for k in d["scadute"] if beni[k]["accesso"] not in m.FUORI]
    lontane = [beni[k]["bene"] for k in d["scadute"] if beni[k]["accesso"] in m.FUORI]
    for titolo, c, nomi in (("Scadute in casa", "bad", casa), ("Scadono domani", "warn", d["domani"]),
                            ("Scadute fuori dalle mura", "warn", lontane)):
        fuori.append(f'<li><div class="riga"><span class="nome">{titolo}</span><span class="pill {c if nomi else "ok"}">{len(nomi)}</span></div>'
                     f'<p>{e(", ".join(nomi)) if nomi else "Nessuna."}</p></li>')
    fuori.append("</ul></section>")
    fuori.extend(["</main>", '<script type="application/json" id="zaini">' + json.dumps(voci, ensure_ascii=False).replace("</", "<\\/")
                  + "</script>", CERCA, RIPRISTINO, "</body>", "</html>"])
    return "\n".join(fuori) + "\n"


if __name__ == "__main__":
    USCITA.parent.mkdir(exist_ok=True)
    USCITA.write_text(pagina(dati()), encoding="utf-8")
    print(USCITA, USCITA.stat().st_size, "byte")
