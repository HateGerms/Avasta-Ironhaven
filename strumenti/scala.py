"""Scala di Ironhaven. Solo file locali e contenuti già riletti dal connettore GitHub."""
import argparse
from copy import deepcopy
from hashlib import sha1
import json
from pathlib import Path
import re

from bilancio import efficienza
from check import ORDINE
from manutenzione import dopo, esigi, giorno, unici

RADICE = Path(__file__).resolve().parents[1]
SCALA = "allineamenti/scala.md"
DATI = "allineamenti/progetti.json"
INIZIO = "2026-12-24_02"
BLOCCO = "<!-- Inizio scala aggiornata -->"
FINE = "<!-- Fine scala aggiornata -->"
STATI = {"pronto": "✅", "in corso": "🔄", "bloccato": "⚠️", "da verificare": "❓",
         "superato": "↪", "da fare": "⏳"}
CHIUSI = {"pronto", "superato"}


def carica(testo):
    return json.loads(testo, object_pairs_hook=unici)


def _testo(t):
    return (isinstance(t, str) and t.strip() == t and any(c.isalpha() for c in t)
            and t.casefold() not in ("ok", "todo", "n/a", "tbd", "da definire", "da fare", "test", "fatto")
            and not re.search(r"[\n\r|<>]", t))


def _campi(r, campi, chiave):
    esigi(isinstance(r, dict) and all(_testo(r.get(k)) for k in campi.split()),
          f"{chiave} · completare {campi}")


def _valida_esito(e, turno):
    esigi(isinstance(e, dict) and set(e) == {"stato", "fonte", "turno"}
          and e["stato"] in STATI and _testo(e["fonte"]), "Esito incompleto")
    giorno(e["turno"])
    esigi(INIZIO < e["turno"] <= turno, "Data della prova incoerente")


def valida(d):
    esigi(isinstance(d, dict) and set(d) == {"turno", "storici", "schede", "ultimo"}, "Dati della scala incompleti")
    giorno(d["turno"])
    esigi(d["turno"] >= INIZIO and all(isinstance(d[k], dict) for k in ("storici", "schede", "ultimo")),
          "Indice della scala non valido")
    for n, e in d["storici"].items():
        esigi(n in {str(i) for i in range(1, 21)}, "Passo originario non valido")
        _valida_esito(e, d["turno"])
    viste = set()
    for n, s in d["schede"].items():
        esigi(re.fullmatch(r"[1-9]\d+", n) and int(n) > 20, "Numero di progetto già riservato")
        _campi(s, "nome obiettivo origine responsabile materiali attrezzi sequenza sblocca collaudo", n)
        esigi(s["responsabile"] in ORDINE and s["nome"].casefold() not in viste,
              f"{n} · responsabile o titolo non valido")
        viste.add(s["nome"].casefold())
        esigi(isinstance(s.get("passi"), list) and s["passi"], f"{n} · mancano i sottopassi")
        esigi(set(s) == set("nome obiettivo origine responsabile materiali attrezzi sequenza sblocca collaudo passi".split()),
              f"{n} · campi della scheda non riconosciuti")
        precedenti = set()
        for r in s["passi"]:
            _campi(r, "pezzo funzione base chi quando prova", n)
            esigi(set(r) - {"esito"} == set("id pezzo funzione base chi quando prova dopo".split()),
                  f"{n} · campi del sottopasso incoerenti")
            k = r["id"]
            esigi(isinstance(k, str) and re.fullmatch(n + r"\.[1-9]\d*", k) and k not in precedenti,
                  f"{n} · identificatore del passo duplicato o incoerente")
            esigi(isinstance(r["dopo"], list) and all(isinstance(a, str) and a in precedenti for a in r["dopo"])
                  and len(set(r["dopo"])) == len(r["dopo"]), f"{k} · dipendenza mancante, ciclica o ripetuta")
            precedenti.add(k)
            if "esito" in r:
                _valida_esito(r["esito"], d["turno"])
    esiti = _esiti(d)
    for k, r in _passi(d).items():
        if esiti.get(k, {}).get("stato") == "pronto" and esiti[k]["turno"] == d["turno"]:
            esigi(all(esiti.get(a, {}).get("stato") in CHIUSI for a in r["dopo"]),
                  f"{k} · indicare i prerequisiti riusciti o superati nella stessa cronaca")
    esigi(d["ultimo"] == {k: [e["stato"], e["fonte"]] for k, e in esiti.items() if e["turno"] == d["turno"]},
          "Ultimo aggiornamento incoerente")


def _passi(d):
    return {r["id"]: r for s in d["schede"].values() for r in s["passi"]}


def _esiti(d):
    return {**d["storici"], **{k: r["esito"] for k, r in _passi(d).items() if "esito" in r}}


def _fonte(e):
    if not e:
        return "⏳ da fare"
    t = e["turno"]
    return f'{STATI[e["stato"]]} {e["stato"]} · {e["fonte"]} [{t}](../registri/{t}.md)'


def sezione(d):
    valida(d)
    t = d["turno"]
    righe = [BLOCCO, f"**Ultimo turno verificato** · [{t}](../registri/{t}.md)", "",
             "Aggiornamenti del turno · " + (", ".join(d["ultimo"]) or
             ("passaggio iniziale" if t == INIZIO else "nessuna variazione tecnologica confermata")), ""]
    if d["storici"]:
        righe += ["### Ultimi risultati sui passi da 1 a 20", "",
                  "Prevalgono sulla situazione di partenza riportata sotto.", ""]
        for n in sorted(d["storici"], key=int):
            righe.append(f'- **{n}** · {_fonte(d["storici"][n])}')
        righe.append("")
    for n in sorted(d["schede"], key=int):
        s = d["schede"][n]
        righe += [f'### {n}. {s["nome"]}', "", s["obiettivo"], "",
                  f'- **Origine** · {s["origine"]}', f'- **Responsabile** · {s["responsabile"]}',
                  f'- **Materiali** · {s["materiali"]}', f'- **Attrezzi e postazioni** · {s["attrezzi"]}',
                  f'- **Ordine e alternative** · {s["sequenza"]}', f'- **Sblocca** · {s["sblocca"]}',
                  f'- **Collaudo finale** · {s["collaudo"]}', "",
                  "| Pezzo | A che cosa serve | Stato e fonte | Poggia su | Chi e quando | Prova di riuscita |",
                  "|---|---|---|---|---|---|"]
        for r in s["passi"]:
            base = " · ".join([r["base"], *r["dopo"]])
            righe.append(f'| {r["id"]} {r["pezzo"]} | {r["funzione"]} | {_fonte(r.get("esito"))} '
                         f'| {base} | {r["chi"]} · {r["quando"]} | {r["prova"]} |')
        righe.append("")
    return "\n".join(righe + [FINE])


def _documento(md, d):
    esigi(md.count(BLOCCO) == md.count(FINE) == 1 and md.index(BLOCCO) < md.index(FINE),
          "Sezione della scala assente o duplicata")
    return md.split(BLOCCO)[0] + sezione(d) + md.split(FINE)[1]


def leggi():
    d = carica((RADICE / DATI).read_text(encoding="utf-8"))
    md = (RADICE / SCALA).read_text(encoding="utf-8")
    esigi(md == _documento(md, d), "Scala e schede discordanti, ripartire dall'ultima coppia verificata")
    return d, md


def _salva(md, d):
    nuovo = _documento(md, d)
    for p, corpo in ((DATI, json.dumps(d, ensure_ascii=False, indent=2) + "\n"), (SCALA, nuovo)):
        f = RADICE / p
        tmp = f.with_suffix(f.suffix + ".tmp")
        tmp.write_text(corpo, encoding="utf-8")
        tmp.replace(f)
    leggi()


def scheda(n, s):
    """Crea o rivede un progetto. Le prove sono esclusivamente del giro."""
    d, md = leggi()
    s = deepcopy(s)
    vecchia = d["schede"].get(n)
    esigi(isinstance(s, dict) and isinstance(s.get("passi"), list), "Scheda mancante")
    esigi(all(isinstance(r, dict) and "esito" not in r for r in s["passi"]), "Inserire le prove solo dal registro")
    if vecchia:
        esigi(s.get("nome") == vecchia["nome"], "Numero di progetto già utilizzato")
        nuovi = {r.get("id"): r for r in s["passi"]}
        for r in vecchia["passi"]:
            k = r["id"]
            esigi(k in nuovi and nuovi[k].get("pezzo") == r["pezzo"], "Conservare i passi precedenti e i loro ID")
            if "esito" in r:
                esigi(nuovi[k].get("prova") == r["prova"] and nuovi[k].get("funzione") == r["funzione"],
                      "Conservare prove e funzioni già documentate")
                nuovi[k]["esito"] = r["esito"]
    else:
        esigi(n == str(max([20] + list(map(int, d["schede"]))) + 1), "Usare il prossimo numero libero")
    d["schede"][n] = s
    _salva(md, d)


def _registro(d):
    t = d["turno"]
    reg = (RADICE / "registri" / (t + ".md")).read_text(encoding="utf-8")
    esigi(t in reg, "Registro del turno assente o errato")
    if t == INIZIO:
        return
    esigi(reg.count("## Tecnologia\n") == 1, "Serve una sola sezione Tecnologia nel registro")
    prove = reg.split("## Tecnologia\n")[1].split("\n## ")[0].splitlines()
    attese = [f"- [{k}] {v[0]} · {v[1]}" for k, v in d["ultimo"].items()]
    esigi(sorted(x.strip() for x in prove if x.strip()) == sorted(attese or ["- Nessuna variazione confermata."]),
          "Registro e scala non concordano sui risultati")


def aggiorna(evento):
    """Un evento per turno. Sono consentiti più risultati sullo stesso resoconto."""
    d, md = leggi()
    esigi(isinstance(evento, dict) and set(evento) == {"turno", "esiti"} and isinstance(evento["esiti"], dict),
          "Specificare turno ed esiti, anche vuoti")
    t, cambi = evento["turno"], evento["esiti"]
    if t == d["turno"]:
        esigi(cambi == d["ultimo"], "Turno già elaborato con altri fatti")
        _registro(d)
        return
    esigi(t == dopo(d["turno"]), "Turno saltato o fuori sequenza")
    d["turno"], d["ultimo"] = t, deepcopy(cambi)
    passi = _passi(d)
    for k, v in cambi.items():
        esigi(isinstance(v, list) and len(v) == 2, "Occorrono stato e riscontro per " + k)
        e = dict(stato=v[0], fonte=v[1], turno=t)
        if k in passi:
            passi[k]["esito"] = e
        else:
            esigi(k in {str(i) for i in range(1, 21)}, f"{k} · manca la scheda o il sottopasso")
            d["storici"][k] = e
    valida(d)
    _registro(d)
    _salva(md, d)


def controlla(turno):
    d, _ = leggi()
    esigi(turno == d["turno"], "Scala non aggiornata al turno risolto")
    _registro(d)
    return d


def chiusura(turno):
    """Confronto finale sulla copia ricaricata dopo il salvataggio dei dati del turno."""
    controlla(turno)
    efficienza((RADICE / "registri" / (turno + ".md")).read_text(encoding="utf-8"), turno)
    for f, label in (("stato.md", "Ultimo turno verificato"), ("attese.md", "Aggiornate al turno")):
        testo = (RADICE / f).read_text(encoding="utf-8")
        date = re.findall(r"^\*\*" + label + r"[^\n]*?(\d{4}-\d\d-\d\d_\d\d)", testo, re.M)
        esigi(date == [turno], f"{f} non allineato alla scala")
    eventi = (RADICE / "allineamenti/aron.jsonl").read_text(encoding="utf-8").splitlines()
    esigi(eventi and carica(eventi[-1]).get("turno") == turno, "Manutenzione e scala discordanti")


def _sha(testo):
    dati = testo.encode("utf-8")
    return sha1(b"blob %d\0" % len(dati) + dati).hexdigest()


def rilettura(turno, github):
    """Riceve i due risultati fetch_file riletti su main dopo il commit."""
    controlla(turno)
    impronte = {}
    for p in (SCALA, DATI):
        doc = github.get(p) if isinstance(github, dict) else None
        locale = (RADICE / p).read_text(encoding="utf-8")
        esigi(isinstance(doc, dict) and doc.get("content") == locale and doc.get("sha") == _sha(locale),
              f"Rileggere su GitHub e verificare {p} prima del piano")
        impronte[p] = doc["sha"]
    return impronte


def verifica(p, *, corrente=False):
    """Controllo strutturale e, per creazione e invio, confronto con la scala effettiva."""
    firme = p.get("scala")
    esigi(isinstance(firme, dict) and set(firme) == {SCALA, DATI}
          and all(isinstance(v, str) and re.fullmatch("[a-f0-9]{40}", v) for v in firme.values()),
          "Manca la verifica della scala")
    passi = {}
    if corrente:
        d = controlla(p["turno"])
        esigi(all(_sha((RADICE / f).read_text(encoding="utf-8")) == h for f, h in firme.items()),
              "Scala o schede cambiate dopo la verifica")
        passi = _passi(d)
    for i, dest in enumerate(p["destinazioni"]):
        for nome in ORDINE:
            s = p["strategie"][dest][nome]
            progetti = s.get("progetti")
            esigi(isinstance(progetti, dict), f"{nome} · classificare i progetti anche quando assenti")
            testo = p["dopo"][nome][i]
            if "avvio" in s["attivita"]:
                esigi(any(isinstance(k, str) and "." in k for k in progetti),
                      f"{nome} · nuovo progetto senza scheda numerata")
            if "tecnologia" in s["attivita"] or re.search(
                    r"\b(?:prototype|invent|develop|design (?:a|an|the) |build (?:a |the )?(?:first |new )\w+)\b", testo, re.I):
                esigi(progetti, f"{nome} · manca il passo del progetto")
            for k, frase in progetti.items():
                esigi(isinstance(k, str) and _testo(frase) and frase.lower() in testo.lower(),
                      f"{nome} · citare il lavoro di {k} dall'ordine")
                if not corrente:
                    continue
                if k in {str(j) for j in range(1, 21)}:
                    esigi(d["storici"].get(k, {}).get("stato") not in CHIUSI | {"bloccato"},
                          f"{k} · non ripetere un passo chiuso o bloccato")
                    continue
                esigi(k in passi, f"{nome} · scheda o passo {k} mancante")
                r = passi[k]
                stato = r.get("esito", {}).get("stato")
                esigi(stato not in CHIUSI | {"bloccato"}, f"{k} · chiuso o bloccato, scegliere il lavoro utile")
                for a in r["dopo"]:
                    esigi(passi[a].get("esito", {}).get("stato") in CHIUSI,
                          f"{k} · manca il prerequisito {a}")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    azione = cli.add_mutually_exclusive_group(required=True)
    azione.add_argument("--evento", type=Path)
    azione.add_argument("--scheda", type=Path)
    azione.add_argument("--controlla", metavar="TURNO")
    azione.add_argument("--chiusura", metavar="TURNO")
    args = cli.parse_args()
    if args.evento:
        aggiorna(carica(args.evento.read_text(encoding="utf-8")))
    elif args.scheda:
        voce = carica(args.scheda.read_text(encoding="utf-8"))
        esigi(set(voce) == {"numero", "scheda"}, "Specificare numero e scheda")
        scheda(voce["numero"], voce["scheda"])
    elif args.chiusura:
        chiusura(args.chiusura)
    else:
        controlla(args.controlla)
    print("Scala verificata", leggi()[0]["turno"])
