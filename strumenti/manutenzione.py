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
PROVA = ("tornio", "fresa")
CARICO_INIZIALE = len(PROVA)
# Davide, 26 dicembre 2026: le visite di Aron servono a tenere vive nel racconto le macchine ferme.
FRESCA = 5  # giorni: una macchina citata di recente è già viva e non ha bisogno della visita
ROTAZIONE = ("Aron", "Affiancato", "Specialista", "Verifica")  # Specialista e Verifica: guardare e oliare, senza riparazioni
FUORI = ("Scorta",)  # fuori casa: solo abbinate a un'uscita con scorta, elencate a parte
DATI = ("id", "settore", "bene", "fonte", "menzione", "accesso", "critico", "condizione", "postazione")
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


def macchina(b):
    return b["postazione"] != "-"


def assegnabile(b):
    return (macchina(b) and not b["assenza"] and b["postazione"] != "Da localizzare"
            and b["accesso"] in ROTAZIONE)


def visitabile(b):
    """In rotazione, oppure fuori casa con la scorta: Aron può ricevere l'incarico e riferire."""
    return assegnabile(b) or (macchina(b) and not b["assenza"] and b["postazione"] != "Da localizzare"
                              and b["accesso"] in FUORI)


def citata(b):
    """Data dell'ultima menzione, o None se ignota."""
    m = b["menzione"]
    return date.fromisoformat(m[:10]) if m and m != "?" else None


def viva(b, d):
    """Citata negli ultimi FRESCA giorni: il racconto la ricorda già."""
    c = citata(b)
    return c is not None and c + timedelta(days=FRESCA) > d


def zona(beni, gruppo):
    return ", ".join(sorted({beni[k]["settore"] for k in gruppo}))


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
        beni[k] = dict(b, controllo="", incarico="", problema="", tentativi=0, assenza="", dichiarazione="")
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
                            "risolti", "accessi", "spostati", "rapporto", "nota", "nuovi", "postazioni", "assenze", "chiarite"},
              "Campo ignoto " + t)
        for campo in ("citati", "incarichi", "risolti"):
            v = e.get(campo, [])
            esigi(isinstance(v, list) and all(testo(x) for x in v) and len(v) == len(set(v)), campo)
        for campo in ("stati", "ispezioni", "guasti", "accessi", "spostati", "nuovi", "postazioni",
                      "assenze", "chiarite"):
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
            esigi(isinstance(b, dict) and set(b) - {"postazione"} == {"bene", "settore", "accesso", "critico", "condizione"}
                  and k not in beni and k in citati, "Nuovo bene non confermato o duplicato " + k)
            nuovo = {"postazione": "-", **b, "id": k, "fonte": t, "menzione": "?"}
            beni.update(carica([nuovo]))
        esigi((citati | incarichi) <= set(beni), "Bene assente dal catalogo")
        for campo in ("stati", "ispezioni", "guasti", "risolti", "spostati"):
            esigi(set(e.get(campo, [])) <= citati, "Manca la menzione confermata per " + campo)
        esigi(not set(e.get("guasti", {})).intersection(e.get("risolti", [])), "Esiti in conflitto")
        for k, accesso in e.get("accessi", {}).items():
            esigi(accesso in ACCESSI and k in beni and "nota" in e, "Cambio di accesso non motivato")
            beni[k]["accesso"] = accesso
        for k, postazione in e.get("postazioni", {}).items():
            esigi(k in beni and "nota" in e, "Cambio di postazione non motivato " + k)
            esigi(macchina(beni[k]) and postazione != "-", "Solo macchinari nelle postazioni di Aron")
            beni[k]["postazione"] = postazione
        assenze = e.get("assenze", {})
        chiarite = e.get("chiarite", {})
        esigi(not set(assenze).intersection(citati | set(chiarite)), "Presenza e assenza discordanti")
        for k, motivo in chiarite.items():
            esigi(k in beni and beni[k]["assenza"] and len(motivo.split()) >= 2,
                  "Chiusura senza caso o senza causa per " + k)
            beni[k].update(assenza="", dichiarazione="", incarico="", tentativi=0)
        for k in incarichi | set(visite):
            esigi(beni[k]["fonte"].isdecimal() or beni[k]["fonte"] <= t, "Incarico precedente alla costruzione")
            esigi(macchina(beni[k]), "Solo macchinari completi per Aron, escludere " + k)
            esigi(visitabile(beni[k]), "Accesso da verificare prima della delega " + k)
        for k in incarichi:
            # Il lavoro indicato dall'ispezione dello stesso giorno è il seguito di quel ciclo,
            # non un nuovo incarico: non apre deleghe e non conta come tentativo.
            if k not in visite and beni[k]["controllo"][:10] == t[:10]:
                continue
            if beni[k]["incarico"][:10] != t[:10]:
                beni[k]["tentativi"] += 1
            beni[k]["incarico"] = t
        # Lo stesso episodio può essere ripetuto a voce alla Midnight. Conservare la prima chiave.
        for k, frase in assenze.items():
            esigi(t >= "2026-12-24_10" and k in beni and macchina(beni[k]) and len(frase.split()) >= 2,
                  "Verificare la dichiarazione di assenza per " + k)
            if not beni[k]["assenza"]:
                beni[k].update(assenza=t, dichiarazione=frase, incarico="", tentativi=0)
        for k in citati:
            b = beni[k]
            esigi(not b["assenza"], "Chiarire il riscontro successivo per " + k)
            esigi(b["fonte"].isdecimal() or b["fonte"] <= t, "Bene non ancora disponibile " + k)
            b["menzione"] = t
            if k in e.get("spostati", {}):
                b["settore"] = e["spostati"][k]
                if macchina(b) and k not in e.get("postazioni", {}):
                    b["postazione"] = "Da localizzare"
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


def andamento(eventi):
    """Ripete le decisioni in ordine dai soli incarichi risolti e riscontri di Aron."""
    limite, esiti = CARICO_INIZIALE, []
    chiave = None
    for e in eventi:
        t = e["turno"]
        if chiave != t[:10]:
            chiave = t[:10]
            richiesti, confermati, extra = set(), set(), set()
        richiesti.update(e.get("incarichi", []))
        visite = set(e.get("ispezioni", {}))
        confermati |= visite & richiesti
        extra |= visite - richiesti
        if not t.endswith("_22") or "rapporto" not in e:
            continue
        r = e["rapporto"]
        n, m = len(richiesti), len(confermati)
        prima = limite
        if not n:
            motivo = "nessun incarico valutabile"
        elif r in ("assente", "rinviato"):
            motivo = "rapporto " + r + ", mantenere il carico"
        elif m < n:
            limite = max(1, min(limite, m))
            motivo = "riprendere le voci aperte"
        elif r == "ricevuto" and n >= limite:
            limite = n + 1
            motivo = "provare un macchinario in più"
        else:
            motivo = "prova ridotta o rapporto parziale"
        esiti.append(dict(turno=t, richiesti=sorted(richiesti), confermati=sorted(confermati),
                          extra=sorted(extra - richiesti), mancanti=sorted(richiesti - confermati),
                          prima=prima, dopo=limite, motivo=motivo))
    return limite, esiti


def postazione(beni, gruppo):
    return ", ".join(sorted({beni[k]["postazione"] for k in gruppo}))


def calendario(beni, eventi):
    """Prima le macchine dimenticate: una zona al giorno, fino al limite, saltando quelle citate di recente.
    La previsione non presume futuri resoconti positivi."""
    t = eventi[-1]["turno"]
    d = max(AVVIO, giorno(t) + timedelta(days=t.endswith("_22")))
    limite, _ = andamento(eventi)
    attivi = {k for k, b in beni.items() if assegnabile(b)}
    # Tenere ferma la delega effettiva di oggi. Un riscontro spontaneo non è un ordine.
    oggi = {k for e in eventi if e["turno"][:10] == str(d) for k in e.get("incarichi", [])}
    assegnati = sorted(oggi & attivi)
    date_visita = {}

    def urgente(b):
        return bool(b["problema"]) or b["tentativi"] == 1

    def peso(k):
        b = beni[k]
        c = citata(b)
        chiave = c.toordinal() if c else 0
        if b["tentativi"] >= 2 and b["incarico"]:
            # Dopo due giornate senza esito la rotazione prosegue: l'ultimo incarico conta come una visita.
            chiave = max(chiave, giorno(b["incarico"]).toordinal())
        return (not b["problema"], b["tentativi"] != 1, chiave, b["critico"] != "1", k)

    fine = d + timedelta(days=FRESCA + len(attivi) + 1)
    while attivi and d <= fine:
        pronti = [k for k in attivi if urgente(beni[k]) or not viva(beni[k], d)]
        if assegnati:
            gruppo, assegnati = assegnati, []
        elif (d == AVVIO and set(PROVA) <= attivi and not any(beni[k]["problema"] for k in attivi)
              and len({beni[k]["postazione"] for k in PROVA}) == 1):
            gruppo = list(PROVA)
        elif pronti:
            primo = beni[min(pronti, key=peso)]["settore"]
            gruppo = sorted((k for k in pronti if beni[k]["settore"] == primo), key=peso)[:limite]
        else:
            gruppo = []
        for k in gruppo:
            if beni[k]["controllo"][:10] != str(d):
                date_visita[k] = d
                attivi.discard(k)
        d += timedelta(days=1)
    return date_visita


def confermate(beni, t):
    """Davide, 28 dicembre 2026, 01:20: lo scopo è far ammettere al narratore che le macchine esistono;
    se le nomina, è come se le avessimo controllate. Per zona: (nominate di recente, da far nominare)."""
    d = max(AVVIO, giorno(t) + timedelta(days=t.endswith("_22")))
    zone = {}
    for k, b in beni.items():
        if macchina(b) and b["accesso"] != "Sospeso":
            zone.setdefault(b["settore"], ([], []))[0 if viva(b, d) and not b["assenza"] else 1].append(k)
    return zone


def sezione_confermate(beni, t):
    zone = confermate(beni, t)
    fatte = sum(len(v[0]) for v in zone.values())
    tutte = sum(len(v[0]) + len(v[1]) for v in zone.values())
    linee = ["## Confermate dal narratore", "",
             "Davide, 28 dicembre 2026: lo scopo della manutenzione è far ammettere al narratore che le macchine esistono. "
             f"Se le nomina, è come se le avessimo controllate. Vale una menzione negli ultimi {FRESCA} giorni, "
             f"da chiunque venga. **{fatte} su {tutte} confermate.** Fuori conto i progetti sospesi.", ""]
    for settore, (ok, resto) in zone.items():
        riga = f"- **{settore}** · {len(ok)} su {len(ok) + len(resto)}"
        if resto:
            riga += " · da far nominare: " + ", ".join(
                beni[k]["bene"] + (" (assenza segnalata)" if beni[k]["assenza"] else "") for k in resto)
        linee.append(riga)
    return linee


def data(s):
    if not s or s == "?":
        return "—" if not s else "?"
    giorno_breve = date.fromisoformat(s[:10]).strftime("%d/%m/%y")
    return giorno_breve + (" · " + s[-2:] if len(s) == 13 else "")


def rapporto(beni, eventi):
    t = eventi[-1]["turno"]
    agenda = calendario(beni, eventi)
    limite, esiti = andamento(eventi)
    beni = {k: b for k, b in beni.items() if macchina(b)}
    raggruppati = {}
    for k, b in beni.items():
        raggruppati.setdefault(b["postazione"], []).append(k)
    attivi = [k for k, b in beni.items() if assegnabile(b)]
    confermati = [k for k in beni if beni[k]["controllo"]]
    linee = ["# Ironhaven · Manutenzione di Aron", "",
             f"**Aggiornato al [{data(t)}]({origine(t)})** · [Inventario e mappa](inventario.md) · "
             "[Diario](aron.jsonl) · [Criteri](../strumenti/manutenzione.md)", "",
             f"**{len(raggruppati)} postazioni** · {len(beni)} macchinari registrati. {len(attivi)} in rotazione, "
             f"{len(beni)-len(attivi)} con vincoli. Macchinari verificati da Aron con riscontro documentato · **{len(confermati)}**.",
             "", f"**Prima le macchine dimenticate: una zona al giorno, fino a {limite} " +
             ("macchinario" if limite == 1 else "macchinari") +
             f".** Si saltano quelle citate negli ultimi {FRESCA} giorni, che il racconto ricorda già. "
             "Ogni macchina conta una volta. Alla Midnight il limite si adatta agli esiti confermati.",
             "", "## Prossimi controlli", "",
             "Date di gioco indicative. Ogni turno può cambiare la priorità. Una delega senza esito resta aperta.", ""]
    i = linee.index("## Prossimi controlli")
    linee[i:i] = sezione_confermate(beni, t) + [""]
    for d in sorted(set(agenda.values()))[:4]:
        obiettivi = [beni[k] for k, data_visita in agenda.items() if data_visita == d]
        nomi = ", ".join(b["bene"] for b in obiettivi)
        tipo = " · guardare e oliare, senza riparazioni" if any(
            b["accesso"] in ("Specialista", "Verifica") for b in obiettivi) else ""
        linee.append(f"- **{d:%d/%m} · {zona(beni, [b['id'] for b in obiettivi])}** · {nomi}{tipo}")
    if not agenda:
        linee.append("Nessuna macchina dimenticata da visitare in questa fase.")
    fuori = sorted((b for b in beni.values() if b["accesso"] in FUORI and not b["assenza"]),
                   key=lambda b: (citata(b) or date.min, b["id"]))
    if fuori:
        linee.extend(["", "## Dimenticate fuori casa", "",
                      "Da abbinare a un'uscita con scorta che va già da quelle parti. Prima le meno citate.", ""])
        linee.extend(f"- {b['bene']} · {b['condizione']} · ultima menzione {data(b['menzione'])}" for b in fuori)
    for titolo, campo in (("Guasti aperti", "problema"), ("Incarichi senza esito", "incarico")):
        voci = [f"- {b['bene']} · " + (data(b[campo]) if campo == "incarico" else b[campo])
                for b in beni.values() if b[campo]]
        if voci:
            linee.extend(["", "### " + titolo, "", *voci])
    dubbi = [b["bene"] for b in beni.values() if b["tentativi"] >= 2]
    if dubbi:
        linee.extend(["", "**Chiedere un riscontro diretto sul posto** · " + ", ".join(dubbi)])
    linee.extend(["", "## Macchinari segnalati come assenti", "",
                  "[Verifica delle prove e stato dei messaggi a Ratiba](segnalazioni.md)", ""])
    casi = [(k, b) for k, b in beni.items() if b["assenza"]]
    if not casi:
        linee.append("Nessuna assenza esplicita da verificare.")
    for k, b in casi:
        t0 = b["assenza"]
        linee.append(f"- **{b['bene']}** · [{t0}.{k}]({origine(t0)}) · "
                     f"Ultima menzione precedente {data(b['menzione'])}. Verificare data di costruzione o uso e luogo.")
    linee.extend(["", "## Come cambia il carico", ""])
    if not esiti:
        linee.append("Prova iniziale. In attesa del primo resoconto di fine giornata.")
    for v in reversed(esiti[-7:]):
        n, m = len(v["richiesti"]), len(v["confermati"])
        copertura = f"{m}/{n}" if n else "—"
        linee.append(f"- [{data(v['turno'])}]({origine(v['turno'])}) · Riscontri **{copertura}** · "
                     f"Limite {v['prima']} → {v['dopo']} · {v['motivo']}.")
        for titolo, campo in (("Senza riscontro", "mancanti"), ("Controlli aggiuntivi", "extra")):
            if v[campo]:
                linee.append(f"  - {titolo} · " + ", ".join(beni[k]["bene"] for k in v[campo]))
    linee.extend(["", "## Ultimi rapporti di fine giornata", ""])
    ultimi = [e for e in reversed(eventi) if e.get("rapporto")][:7]
    if not ultimi:
        linee.append("Primo rapporto atteso alla Midnight del 24 dicembre.")
    for e in ultimi:
        linee.append(f"- [{data(e['turno'])}]({origine(e['turno'])}) · **{e['rapporto']}** · {e['nota']}")
    linee.extend(["", "## Macchinari per postazione", "",
                  "La menzione è l'ultima attestazione rintracciata nelle fonti esaminate. "
                  "Una data priva di fase indica precisione al giorno. **?** indica data incerta. "
                  "**—** indica assenza di ispezione documentata. I numeri dopo la data sono le ore del turno di Dublino.",
                  "", "Il nome rimanda alla fonte iniziale. Il collegamento sulla data rimanda al turno che ha fornito il riscontro. "
                  "L'accesso indica se Aron può intervenire da solo, con uno specialista o se occorre rinviare.", ""])
    for nome, gruppo in raggruppati.items():
        luoghi = ", ".join(dict.fromkeys(beni[k]["settore"] for k in gruppo))
        linee.extend(["### " + nome, "", luoghi, "", "| Macchinario | Menzione | Controllo di Aron | Prossima | Accesso | Stato noto |",
                      "|---|---|---|---|---|---|"])
        for k in gruppo:
            b = beni[k]
            f = b["fonte"]
            link = "../fonti/05.md#L" + f if f.isdecimal() else origine(f)
            def rimando(v):
                return f"[{data(v)}]({origine(v)})" if v and v != "?" and v >= PRIMO else data(v)
            prossima = agenda[k].strftime("%d/%m/%y") if k in agenda else ("Da ricalcolare" if k in attivi else "Vincolo")
            problema = " · **Aperto** " + b["problema"] if b["problema"] else ""
            if b["assenza"]:
                problema += " · **Assenza segnalata** " + data(b["assenza"])
                prossima = "Da chiarire"
            priorita = " ★" if b["critico"] == "1" else ""
            linee.append(f"| [{b['bene']}]({link}){priorita} · {k} | {rimando(b['menzione'])} | "
                         f"{rimando(b['controllo'])} | {prossima} | {b['accesso']} | {b['condizione']}{problema} |")
        linee.append("")
    linee.extend(["★ Macchinario prioritario. La cadenza è una proposta organizzativa per la partita.",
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
        ultimo = zona(beni, scorso["ispezioni"])
        riepilogo = f"Ultima verifica {data(scorso['turno'])} in {ultimo}."
    else:
        riepilogo = "Nessuna ispezione confermata."
    if giorni:
        d = giorni[0]
        gruppo = [k for k in agenda if agenda[k] == d]
        nomi = ", ".join(beni[k]["bene"] for k in gruppo)
        limite, esiti = andamento(eventi)
        if esiti and esiti[-1]["richiesti"]:
            v = esiti[-1]
            riepilogo += f" Riscontri {len(v['confermati'])}/{len(v['richiesti'])}."
        riepilogo += f" Limite {limite}. Proposta per il {d:%d/%m/%y} · {zona(beni, gruppo)} · {nomi}."
    else:
        riepilogo += " Nessuna macchina dimenticata: Aron resta al suo mestiere."
    aperti = [f"{b['assenza']}.{k}" for k, b in beni.items() if b["assenza"]]
    if aperti:
        riepilogo += " Assenze da seguire in allineamenti/segnalazioni.md · " + ", ".join(aperti) + "."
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
            for campo, etichetta in (("assenze", "Assenza Aron"), ("chiarite", "Chiusura assenza")):
                esigi(isinstance(evento.get(campo, {}), dict), campo + " non valido")
                for k, frase in evento.get(campo, {}).items():
                    esigi(testo(frase) and f"{etichetta} [{k}] {frase}" in cronaca.splitlines(),
                          "Manca la riga di riscontro per " + campo + " " + k)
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
    print(vista.partition("## Macchinari per postazione")[0].strip())
