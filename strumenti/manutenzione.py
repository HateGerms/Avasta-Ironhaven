"""Registro di Aron. Elaborazione locale dei fatti convalidati dal giro, senza rete."""
import argparse
import csv
from copy import deepcopy
from datetime import date, timedelta
import json
from pathlib import Path
import re

RADICE = Path(__file__).resolve().parents[1]
AVVIO = date(2026, 12, 24)
PRIMO = "2026-12-23_10"
ORARI = ("02", "06", "10", "14", "18", "22")
ACCESSI = ("Aron", "Affiancato", "Scorta", "Specialista", "Riservato", "Verifica", "Sospeso", "Missione")
PROVA = ("banco_cuoio", "rast_cuoio")
DATI = ("id", "settore", "bene", "fonte", "menzione", "accesso", "critico", "condizione")
STORICO = {
    "2026-12-23_10": "07zzzzze-stato-23-dicembre-giorno",
    "2026-12-23_14": "07zzzzzf-stato-23-dicembre-pomeriggio",
    "2026-12-23_18": "07zzzzzg-stato-23-dicembre-sera",
    "2026-12-23_22": "07zzzzzh-stato-23-dicembre-notte",
}


def esigi(ok, motivo):
    if not ok:
        raise ValueError(motivo)


def unici(coppie):
    oggetto = {}
    for k, v in coppie:
        esigi(k not in oggetto, "Chiave ripetuta " + k)
        oggetto[k] = v
    return oggetto


def testo(v):
    return isinstance(v, str) and v == v.strip() and bool(v) and not re.search(r"[\n\r|<>]", v)


def giorno(t):
    esigi(isinstance(t, str) and re.fullmatch(r"\d{4}-\d\d-\d\d_(02|06|10|14|18|22)", t), "Turno errato")
    return date.fromisoformat(t[:10])


def dopo(t):
    d = giorno(t)
    h = ORARI.index(t[-2:]) + 1
    return str(d + timedelta(days=h // 6)) + "_" + ORARI[h % 6]


def origine(t):
    if t in STORICO:
        return "../storico/registri/" + STORICO[t] + ".md"
    return "../registri/" + t + ".md"


def carica(dati):
    beni = {}
    for b in dati:
        esigi(set(b) == set(DATI) and all(testo(v) for v in b.values()), "Riga del catalogo incompleta")
        k, f, m = b["id"], b["fonte"], b["menzione"]
        esigi(re.fullmatch(r"[a-z][a-z0-9_]*", k) and k not in beni, "ID non valido o duplicato " + k)
        esigi(b["accesso"] in ACCESSI and b["critico"] in ("0", "1"), "Categoria errata " + k)
        if f.isdecimal():
            esigi(1 <= int(f) <= 151, "Riga del documento 05 inesistente")
        else:
            giorno(f)
        if m != "?":
            if len(m) == 10:
                date.fromisoformat(m)
            else:
                giorno(m)
            esigi(m < PRIMO, "Le novità vanno nel diario " + k)
        beni[k] = dict(b, controllo="", incarico="", problema="", tentativi=0)
    esigi(bool(beni), "Catalogo vuoto")
    return beni


def ricostruisci(catalogo, eventi):
    """Una versione per turno. Assenza di testo, incarico e ispezione sono eventi diversi."""
    beni = carica(catalogo)
    previsto = PRIMO
    for e in eventi:
        esigi(isinstance(e, dict) and e.get("turno") == previsto, "Atteso il turno " + previsto)
        t = previsto
        previsto = dopo(t)
        esigi(not set(e) - {"turno", "citati", "stati", "incarichi", "ispezioni", "guasti",
                            "risolti", "accessi", "spostati", "rapporto", "nota", "nuovi"}, "Campo ignoto " + t)
        for campo in ("citati", "incarichi", "risolti"):
            v = e.get(campo, [])
            esigi(isinstance(v, list) and all(testo(x) for x in v) and len(v) == len(set(v)), campo)
        for campo in ("stati", "ispezioni", "guasti", "accessi", "spostati", "nuovi"):
            v = e.get(campo, {})
            esigi(isinstance(v, dict) and (campo == "nuovi" or all(testo(x) for x in v.values())), campo)
        if "nota" in e:
            esigi(testo(e["nota"]), "Nota non valida")
        rap = e.get("rapporto")
        if giorno(t) >= AVVIO and t.endswith("_22"):
            esigi(rap in ("ricevuto", "parziale", "assente", "rinviato") and "nota" in e,
                  "Midnight richiede esito e nota, anche se il rapporto manca")
        else:
            esigi("rapporto" not in e, "Rapporto giornaliero solo alla Midnight")
        citati = set(e.get("citati", []))
        incarichi = set(e.get("incarichi", []))
        visite = e.get("ispezioni", {})
        if t < "2026-12-24_10":
            esigi(not (incarichi or visite), "Prova di Aron non ancora iniziata")
        for k, b in e.get("nuovi", {}).items():
            esigi(isinstance(b, dict) and set(b) == {"bene", "settore", "accesso", "critico", "condizione"}
                  and k not in beni and k in citati, "Nuovo bene non confermato o duplicato " + k)
            beni.update(carica([dict(b, id=k, fonte=t, menzione="?")]))
        esigi((citati | incarichi) <= set(beni), "Bene assente dal catalogo")
        for campo in ("stati", "ispezioni", "guasti", "risolti", "spostati"):
            esigi(set(e.get(campo, [])) <= citati, "Manca la menzione confermata per " + campo)
        esigi(not set(e.get("guasti", {})).intersection(e.get("risolti", [])), "Esiti in conflitto")
        for k, accesso in e.get("accessi", {}).items():
            esigi(accesso in ACCESSI and k in beni and "nota" in e, "Cambio di accesso non motivato")
            beni[k]["accesso"] = accesso
        for k in incarichi | set(visite):
            esigi(beni[k]["fonte"].isdecimal() or beni[k]["fonte"] <= t, "Incarico precedente alla costruzione")
            esigi(beni[k]["accesso"] in ACCESSI[:2], "Accesso da verificare prima della delega " + k)
        for k in incarichi:
            if beni[k]["incarico"][:10] != t[:10]:
                beni[k]["tentativi"] += 1
            beni[k]["incarico"] = t
        for k in citati:
            b = beni[k]
            esigi(b["fonte"].isdecimal() or b["fonte"] <= t, "Bene non ancora disponibile " + k)
            b["menzione"] = t
            if k in e.get("spostati", {}):
                b["settore"] = e["spostati"][k]
            if k in visite:
                esigi(len(visite[k].split()) >= 3, "Indicare il riscontro di Aron " + k)
                b["controllo"], b["incarico"], b["tentativi"] = t, "", 0
                b["condizione"] = visite[k]
            if k in e.get("stati", {}):
                b["condizione"] = e["stati"][k]
            if k in e.get("guasti", {}):
                b["problema"] = e["guasti"][k]
            if k in e.get("risolti", []):
                esigi(b["problema"] and (k in visite or k in e.get("stati", {})), "Chiusura senza esito " + k)
                b["problema"] = ""
    esigi(bool(eventi), "Diario vuoto")
    return beni


def calendario(beni, eventi):
    """Proiezione di un passaggio per bene. Mai promuovere le previsioni a ispezioni."""
    t = eventi[-1]["turno"]
    d = max(AVVIO, giorno(t) + timedelta(days=t.endswith("_22")))
    attivi = {k for k, b in beni.items() if b["accesso"] in ACCESSI[:2]}
    oggi = {k for e in eventi if e["turno"][:10] == str(d)
            for k in [*e.get("incarichi", []), *e.get("ispezioni", {})]}
    if d == AVVIO and oggi.intersection(PROVA):
        oggi.update(PROVA)
    assegnati = sorted(oggi & attivi)
    ultimo_settore = next((beni[k]["settore"] for e in reversed(eventi)
                           for k in e.get("ispezioni", {})), None)
    date_visita = {}
    def peso(k):
        b = beni[k]
        visto = b["menzione"] if b["menzione"] != "?" else ""
        # Un bene ordinario non deve restare escluso a ogni nuova rotazione.
        richiamo = b["tentativi"] == 1
        seguito = b["incarico"][:10] if b["tentativi"] >= 2 else b["controllo"][:10]
        return (not b["problema"], not richiamo, seguito,
                b["critico"] != "1", b["settore"] == ultimo_settore, visto, k)

    while attivi:
        if assegnati:
            gruppo, assegnati = assegnati, []
        elif d == AVVIO and set(PROVA) <= attivi and not any(beni[k]["problema"] for k in attivi):
            gruppo = list(PROVA)
        else:
            primo = min(attivi, key=peso)
            zona = beni[primo]["settore"]
            gruppo = sorted((k for k in attivi if beni[k]["settore"] == zona), key=peso)[:2]
        for k in gruppo:
            # Una visita già confermata oggi torna in fondo alla rotazione.
            if beni[k]["controllo"][:10] != str(d):
                date_visita[k] = d
                attivi.discard(k)
        ultimo_settore = beni[gruppo[0]]["settore"]
        d += timedelta(days=1)
    return date_visita


def data(s):
    if not s or s == "?":
        return "—" if not s else "?"
    giorno_breve = date.fromisoformat(s[:10]).strftime("%d/%m/%y")
    return giorno_breve + (" · " + s[-2:] if len(s) == 13 else "")


def rapporto(beni, eventi):
    t = eventi[-1]["turno"]
    agenda = calendario(beni, eventi)
    attivi = [k for k in beni if beni[k]["accesso"] in ACCESSI[:2]]
    confermati = [k for k in beni if beni[k]["controllo"]]
    linee = ["# Ironhaven · Manutenzione di Aron", "",
             f"**Aggiornato al [{data(t)}]({origine(t)})** · [Inventario e mappa](inventario.md) · "
             "[Diario](aron.jsonl) · [Criteri](../strumenti/manutenzione.md)", "",
             f"{len(beni)} voci tra beni, componenti e gruppi. {len(attivi)} in rotazione, "
             f"{len(beni)-len(attivi)} con vincoli. Beni controllati da Aron con riscontro documentato: **{len(confermati)}**.",
             "", "## Prossimi controlli", "",
             "Date di gioco indicative. Ogni turno può cambiare la priorità. Una delega senza esito resta aperta.", ""]
    for d in sorted(set(agenda.values()))[:4]:
        obiettivi = [beni[k] for k, data_visita in agenda.items() if data_visita == d]
        nomi = ", ".join(b["bene"] for b in obiettivi)
        tipo = " · con specialista" if any(b["accesso"] == "Affiancato" for b in obiettivi) else ""
        linee.append(f"- **{d:%d/%m} · {obiettivi[0]['settore']}** · {nomi}{tipo}")
    if not agenda:
        linee.append("Nessuna nuova ispezione pianificabile in questa fase.")
    for titolo, campo in (("Guasti aperti", "problema"), ("Incarichi senza esito", "incarico")):
        voci = [f"- {b['bene']} · " + (data(b[campo]) if campo == "incarico" else b[campo])
                for b in beni.values() if b[campo]]
        if voci:
            linee.extend(["", "### " + titolo, "", *voci])
    dubbi = [b["bene"] for b in beni.values() if b["tentativi"] >= 2]
    if dubbi:
        linee.extend(["", "**Chiedere un riscontro diretto sul posto** · " + ", ".join(dubbi)])
    linee.extend(["", "## Ultimi rapporti di fine giornata", ""])
    ultimi = [e for e in reversed(eventi) if e.get("rapporto")][:7]
    if not ultimi:
        linee.append("Primo rapporto atteso alla Midnight del 24 dicembre.")
    for e in ultimi:
        linee.append(f"- [{data(e['turno'])}]({origine(e['turno'])}) · **{e['rapporto']}** · {e['nota']}")
    linee.extend(["", "## Beni per settore", "",
                  "La menzione è l'ultima attestazione rintracciata nelle fonti esaminate. "
                  "Una data priva di fase indica precisione al giorno. **?** indica data incerta. "
                  "**—** indica assenza di ispezione documentata. I numeri dopo la data sono le ore del turno di Dublino.",
                  "", "Il nome rimanda alla fonte iniziale. Il collegamento sulla data rimanda al turno che ha fornito il riscontro. "
                  "L'accesso indica se Aron può intervenire da solo, con uno specialista o se occorre rinviare.", ""])
    for settore in dict.fromkeys(b["settore"] for b in beni.values()):
        linee.extend(["### " + settore, "", "| Bene | Menzione | Controllo di Aron | Prossima | Accesso | Stato noto |",
                      "|---|---|---|---|---|---|"])
        for k, b in beni.items():
            if b["settore"] != settore:
                continue
            f = b["fonte"]
            link = "../fonti/05.md#L" + f if f.isdecimal() else origine(f)
            def rimando(v):
                return f"[{data(v)}]({origine(v)})" if v and v != "?" and v >= PRIMO else data(v)
            prossima = agenda[k].strftime("%d/%m/%y") if k in agenda else ("Da ricalcolare" if k in attivi else "Vincolo")
            problema = " · **Aperto** " + b["problema"] if b["problema"] else ""
            priorita = " ★" if b["critico"] == "1" else ""
            linee.append(f"| [{b['bene']}]({link}){priorita} · {k} | {rimando(b['menzione'])} | "
                         f"{rimando(b['controllo'])} | {prossima} | {b['accesso']} | {b['condizione']}{problema} |")
        linee.append("")
    linee.extend(["★ Impianto o servizio prioritario. La cadenza è una proposta organizzativa per la partita.",
                  "", "## Storico recente delle ispezioni", ""])
    visite = [f"- [{data(e['turno'])}]({origine(e['turno'])}) · {beni[k]['bene']} · {v}"
              for e in reversed(eventi) for k, v in e.get("ispezioni", {}).items()]
    linee.extend(visite[:30] or ["Nessun controllo di Aron confermato nella prova."])
    return "\n".join(linee) + "\n"


def richiami(testo_attese, beni, eventi):
    """Solo il segmento riservato della riga già presente nelle attese."""
    agenda = calendario(beni, eventi)
    giorni = sorted(set(agenda.values()))
    scorso = next((e for e in reversed(eventi) if e.get("ispezioni")), None)
    if scorso:
        ultimo = ", ".join(sorted({beni[k]["settore"] for k in scorso["ispezioni"]}))
        riepilogo = f"Ultima verifica {data(scorso['turno'])} in {ultimo}."
    else:
        riepilogo = "Nessuna ispezione confermata."
    if giorni:
        d = giorni[0]
        nomi = ", ".join(beni[k]["bene"] for k in agenda if agenda[k] == d)
        riepilogo += f" Proposta per il {d:%d/%m/%y} · {nomi}."
    else:
        riepilogo += " Rivedere i vincoli prima di assegnare un settore."
    marker = r"<!--aron-->[^\n|]*<!--/aron-->"
    esigi(len(re.findall(marker, testo_attese)) == 1 and any(
        r.startswith("| **Aron · manutenzione") and re.search(marker, r)
        for r in testo_attese.splitlines()), "Verificare il richiamo di Aron in attese.md")
    return re.sub(marker, lambda m: "<!--aron-->" + riepilogo + "<!--/aron-->", testo_attese)


def aggiorna(radice, evento=None, controlla=False):
    cartella = radice / "allineamenti"
    diario = cartella / "aron.jsonl"
    pagina = cartella / "manutenzione.md"
    with (cartella / "beni.csv").open(encoding="utf-8", newline="") as stream:
        elenco = list(csv.DictReader(stream))
    esigi(set(str(i) for i in range(59, 95)) <= {b["fonte"] for b in elenco},
          "Verificare copertura delle 36 righe iniziali")
    base = diario.read_text(encoding="utf-8")
    eventi = [json.loads(r, object_pairs_hook=unici) for r in base.splitlines()]
    nuovo = False
    if evento is not None:
        esigi(isinstance(evento, dict), "Fornire un solo oggetto JSON")
        t = evento.get("turno")
        giorno(t)
        precedenti = {e["turno"]: e for e in eventi}
        if t in precedenti:
            esigi(precedenti[t] == evento, "Turno già presente con dati diversi, confrontare con il registro")
        else:
            esigi(t == dopo(eventi[-1]["turno"]), "Recuperare prima i turni mancanti")
            registro = radice / "registri" / (t + ".md")
            esigi(registro.is_file(), "Occorre il registro del turno, anche in bozza")
            cronaca = registro.read_text(encoding="utf-8")
            esigi(t in cronaca, "Chiave del registro discordante")
            esigi(isinstance(evento.get("ispezioni", {}), dict), "Ispezioni non valide")
            for k, frase in evento.get("ispezioni", {}).items():
                esigi(testo(frase) and f"Aron [{k}] {frase}" in cronaca.splitlines(),
                      "Manca la riga di riscontro di Aron nel registro per " + k)
            if evento.get("rapporto"):
                esigi(f"Rapporto Aron [{evento['rapporto']}] {evento.get('nota', '')}" in cronaca.splitlines(),
                      "Esito del rapporto di Aron assente dal registro")
            eventi.append(deepcopy(evento))
            nuovo = True
    beni = ricostruisci(elenco, eventi)
    esigi(eventi[-1]["turno"] >= "2026-12-24_02", "Manca il raccordo con i cinque turni iniziali")
    vista = rapporto(beni, eventi)
    attese = radice / "attese.md"
    prima = attese.read_text(encoding="utf-8")
    attuali = richiami(prima, beni, eventi)
    if controlla:
        esigi(attuali == prima, "Prossimo controllo da allineare nelle attese")
        stato = radice / "stato.md"
        if stato.is_file():
            marker = re.search(r"Ultimo turno verificato[^\n]*?(\d{4}-\d\d-\d\d_\d\d)", stato.read_text(encoding="utf-8"))
            esigi(marker and marker[1] == eventi[-1]["turno"], "Diario e stato vivo non allineati")
        esigi(not nuovo and pagina.read_text(encoding="utf-8") == vista, "Ricalcolare il registro di Aron")
    else:
        esigi(attese.read_text(encoding="utf-8") == prima, "Attese cambiate durante la lettura")
        if nuovo:
            esigi(diario.read_text(encoding="utf-8") == base, "Diario modificato durante la lettura")
            contenuto = base.rstrip("\n") + "\n" + json.dumps(evento, ensure_ascii=False, separators=(",", ":")) + "\n"
            tmp = diario.with_suffix(".jsonl.tmp")
            tmp.write_text(contenuto, encoding="utf-8")
            tmp.replace(diario)
        if not pagina.exists() or pagina.read_text(encoding="utf-8") != vista:
            tmp = pagina.with_suffix(".md.tmp")
            tmp.write_text(vista, encoding="utf-8")
            tmp.replace(pagina)
        if prima != attuali:
            tmp = attese.with_suffix(".md.tmp")
            tmp.write_text(attuali, encoding="utf-8")
            tmp.replace(attese)
    return vista


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    gruppo = ap.add_mutually_exclusive_group()
    gruppo.add_argument("--evento", type=Path, help="Nuova riga del diario in un file JSON temporaneo")
    gruppo.add_argument("--controlla", action="store_true", help="Controlla senza scrivere")
    a = ap.parse_args()
    evento = json.loads(a.evento.read_text(encoding="utf-8"), object_pairs_hook=unici) if a.evento else None
    vista = aggiorna(RADICE, evento, a.controlla)
    print(vista.partition("## Beni per settore")[0].strip())
