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
FUORI = ("Scorta",)  # fuori casa, elencate a parte: Aron ci va da solo, senza scorta (Davide, 28 dicembre 2026)
# Davide, 31 dicembre 2026: il service si fa una zona intera per volta, in quest'ordine.
TERRAZZA = ("Upper forge terrace", "Fonderia", "Banchi della terrazza")
GIRI = {"terrazza": "Upper forge terrace", "casa": "Resto della casa", "fuori": "Fuori casa"}
DATI = ("id", "settore", "bene", "fonte", "menzione", "accesso", "critico", "condizione", "postazione")
NOMI = "allineamenti/nomi.csv"  # id, gruppo, modello: la categoria sulla pagina e come il narratore chiama ogni macchina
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
    """In rotazione, oppure fuori casa: Aron può ricevere l'incarico e riferire."""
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
                            "risolti", "accessi", "spostati", "rapporto", "nota", "nuovi", "postazioni", "assenze", "chiarite",
                            "scartati"},
              "Campo ignoto " + t)
        for campo in ("citati", "incarichi", "risolti"):
            v = e.get(campo, [])
            esigi(isinstance(v, list) and all(testo(x) for x in v) and len(v) == len(set(v)), campo)
        for campo in ("stati", "ispezioni", "guasti", "accessi", "spostati", "nuovi", "postazioni",
                      "assenze", "chiarite", "scartati"):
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
        scartati = e.get("scartati", {})
        esigi(set(scartati) <= set(beni) and not set(scartati) & citati
              and all(len(m.split()) >= 2 for m in scartati.values()), "Scarto senza motivo o in conflitto con citati")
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
            # Davide, 28 dicembre 2026: chi chiude un'assenza dice nello stesso evento che fine ha fatto la macchina.
            # Ritrovata, o rimessa da Ratiba: va anche in citati e vale come nominata, senza visita apposta di Aron.
            # Persa per sempre: accessi con Sospeso. «Chiusa ma ancora da far nominare» non si può scrivere.
            esigi(k in citati or e.get("accessi", {}).get(k) == "Sospeso",
                  "Assenza chiusa senza dire che fine ha fatto " + k + ": metterla anche in citati (ritrovata o rimessa da "
                  "Ratiba, vale come nominata) oppure in accessi come Sospeso (persa per sempre)")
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


def oggi(t):
    """Il giorno del prossimo turno: dopo la Midnight si guarda al giorno seguente."""
    return max(AVVIO, giorno(t) + timedelta(days=t.endswith("_22")))


def scadenza(b):
    """Primo giorno in cui la macchina non è più confermata: ultima menzione più FRESCA giorni."""
    c = citata(b)
    return c + timedelta(days=FRESCA) if c else None


def seguite(beni):
    """Le macchine intere che il narratore deve continuare a nominare. Fuori i progetti sospesi."""
    return {k: b for k, b in beni.items() if macchina(b) and b["accesso"] != "Sospeso"}


def confermate(beni, t):
    """Davide, 28 dicembre 2026, 01:20: lo scopo è far ammettere al narratore che le macchine esistono;
    se le nomina, è come se le avessimo controllate. Per zona: (nominate di recente, da far nominare)."""
    d = oggi(t)
    zone = {}
    for k, b in seguite(beni).items():
        zone.setdefault(b["settore"], ([], []))[0 if viva(b, d) and not b["assenza"] else 1].append(k)
    return zone


def scadute(beni, t):
    """Da far nominare adesso: prima quelle mai nominate, poi le scadute da più tempo."""
    d = oggi(t)
    v = [k for k, b in seguite(beni).items() if not b["assenza"] and not viva(b, d)]
    return sorted(v, key=lambda k: (scadenza(beni[k]) or date.min, k))


def giro(b):
    """La zona del service di Aron a cui appartiene la macchina."""
    return "fuori" if b["accesso"] in FUORI else "terrazza" if b["settore"] in TERRAZZA else "casa"


def della_zona(beni, z):
    """Le macchine che Aron può fare in una zona, dalla scadenza più vicina."""
    return sorted((k for k in seguite(beni) if visitabile(beni[k]) and giro(beni[k]) == z),
                  key=lambda k: (scadenza(beni[k]) or date.min, k))


def proposta(beni, t):
    """(zona, tutte le sue macchine, quelle scadute o che scadono domani): prima la terrazza, poi il resto della
    casa, poi fuori. None se da qui a domani non scade niente."""
    limite = oggi(t) + timedelta(days=1)
    for z in GIRI:
        tutte = della_zona(beni, z)
        dovute = [k for k in tutte if (scadenza(beni[k]) or date.min) <= limite]
        if dovute:
            return z, tutte, dovute
    return None


def testo_proposta(beni, v):
    z, tutte, dovute = v
    quante = "1 macchina" if len(tutte) == 1 else f"{len(tutte)} macchine"
    return (f"{GIRI[z]}, tutta la zona, {quante}. Scadute o in scadenza domani · " + ", ".join(beni[k]["bene"] for k in dovute[:4])
            + (f" e altre {len(dovute) - 4}" if len(dovute) > 4 else "") + ".")


def restanti(beni, z, da):
    """Le macchine della zona non nominate dal turno `da` in poi, cioè dall'ordine che ha mandato Aron."""
    return [k for k in della_zona(beni, z) if beni[k]["menzione"] == "?" or beni[k]["menzione"] < da]


def sezione_scadenze(beni, t):
    d = oggi(t)
    domani = d + timedelta(days=1)
    s = {k: b for k, b in seguite(beni).items() if not b["assenza"]}

    def voce(k, giorno_scadenza=True):
        b, sc = beni[k], scadenza(beni[k])
        coda = (f" · {sc:%d/%m}" if sc else " · ultima menzione ignota") if giorno_scadenza else ""
        return b["bene"] + (" (fuori casa)" if b["accesso"] in FUORI else "") + coda

    vecchie = scadute(beni, t)
    presto = sorted(k for k, b in s.items() if scadenza(b) == domani)
    poi = sorted((k for k, b in s.items() if scadenza(b) and scadenza(b) > domani), key=lambda k: (scadenza(beni[k]), k))
    linee = ["## Scadenze", "",
             f"Una macchina resta confermata per {FRESCA} giorni dall'ultima volta che il narratore l'ha nominata. "
             f"Giorno di riferimento {d:%d/%m/%y}. La data è il giorno della scadenza.", "",
             "- **Scadute, da far nominare** · " + ("; ".join(voce(k) for k in vecchie) or "nessuna"),
             f"- **Scadono domani, {domani:%d/%m}** · " + ("; ".join(voce(k, False) for k in presto) or "nessuna"),
             "- **Poi** · " + ("; ".join(voce(k) for k in poi) or "nessuna")]
    v = proposta(beni, t)
    if v:
        linee.extend(["", f"**Proposta per Aron** · {testo_proposta(beni, v)} Service della zona intera, con la parola "
                      "«service», e torna a dire quali ha fatto; al turno dopo gli si chiede quali e lo si manda alle restanti."
                      + (" Sono fuori casa: Aron ci va da solo, senza scorta." if v[0] == "fuori" else "")])
    return linee


def nomi(radice):
    """Le righe di allineamenti/nomi.csv: di ogni macchina intera la categoria e come la chiama il narratore."""
    p = Path(radice) / NOMI
    if not p.exists():
        return {}
    with p.open(encoding="utf-8", newline="") as f:
        righe = list(csv.DictReader(f))
    viste = {}
    for r in righe:
        esigi(set(r) == {"id", "gruppo", "modello"} and all(r.values()) and r["id"] not in viste,
              "Riga di nomi.csv incompleta o ripetuta")
        viste[r["id"]] = r
    return viste


def modelli(radice):
    """Come il narratore chiama ogni macchina: espressioni regolari da allineamenti/nomi.csv."""
    return {k: re.compile(r["modello"], re.I) for k, r in nomi(radice).items()}


RICHIESTA = "[ripete il nostro ordine] "
GIRO_DI_PAROLE = 8  # quante parole di fila, uguali a quelle dell'ordine, fanno di una battuta la nostra richiesta


def _parole(x):
    return " ".join(re.sub(r"[^a-z0-9 ]", " ", (x or "").lower()).split())


def _del_nostro_ordine(frase, dove, ordine):
    """Vero se il nome della macchina sta dentro un giro di parole che il narratore ha ripreso dal nostro ordine:
    è la richiesta fatta dal personaggio, non il narratore che dice che la macchina c'è."""
    parole = _parole(frase).split()
    a = len(_parole(frase[:dove.start()]).split())
    b = a + len(_parole(dove.group(0)).split())
    for da in range(max(0, b - GIRO_DI_PAROLE), a + 1):
        pezzo = parole[da:da + GIRO_DI_PAROLE]
        if len(pezzo) == GIRO_DI_PAROLE and " " + " ".join(pezzo) + " " in ordine:
            return True
    return False


def nominate(radice, t, mod):
    """Macchine nominate nelle cronache salvate del turno: {id: [(personaggio, frase)]}. None se manca la lettura.
    Si leggono solo le scene, cioè il testo del narratore: non l'intestazione, che ripete il nostro ordine."""
    p = Path(radice) / "letture" / (t + ".json")
    if not p.exists():
        return None
    schede = json.loads(p.read_text(encoding="utf-8"))
    trovate = {}
    for nome, scheda in schede.items():
        ordine = " " + _parole(scheda.get("intestazione")) + " " if isinstance(scheda, dict) else ""
        for scena in (scheda.get("scene") or []) if isinstance(scheda, dict) else []:
            for frase in re.split(r'(?<=[.!?"”])\s+', scena):
                for k, m in mod.items():
                    dove = m.search(frase)
                    if dove:
                        nostra = RICHIESTA if _del_nostro_ordine(frase, dove, ordine) else ""
                        trovate.setdefault(k, []).append((nome, nostra + " ".join(frase.split())[:220]))
    return trovate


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
             "", "**Lo scopo è far ammettere al narratore che le macchine esistono** (Davide, 28 dicembre 2026). "
             "Una macchina che il narratore nomina, in qualunque cronaca, vale come controllata. "
             f"Dopo {FRESCA} giorni senza una menzione torna fra quelle da far nominare.", ""]
    linee.extend(sezione_confermate(beni, t) + [""] + sezione_scadenze(beni, t))
    fuori = sorted((b for b in beni.values() if b["accesso"] in FUORI and not b["assenza"]),
                   key=lambda b: (citata(b) or date.min, b["id"]))
    if fuori:
        linee.extend(["", "## Dimenticate fuori casa", "",
                      "Aron ci va da solo, senza scorta e senza aspettare un sì di Davide (Davide, 28 dicembre 2026). Prima le meno citate.", ""])
        linee.extend(f"- {b['bene']} · {b['condizione']} · ultima menzione {data(b['menzione'])}" for b in fuori)
    def aperto(b):
        """Un incarico è chiuso anche quando il narratore nomina la macchina dall'incarico in poi."""
        return b["incarico"] and not (b["menzione"] != "?" and b["menzione"] >= b["incarico"])

    for titolo, campo in (("Guasti aperti", "problema"), ("Incarichi senza esito", "incarico")):
        voci = [f"- {b['bene']} · " + (data(b[campo]) if campo == "incarico" else b[campo])
                for b in beni.values() if (aperto(b) if campo == "incarico" else b[campo])]
        if voci:
            linee.extend(["", "### " + titolo, "", *voci])
    dubbi = [b["bene"] for b in beni.values() if b["tentativi"] >= 2 and aperto(b)]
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
    linee.extend(["", "## Riscontri agli incarichi di Aron", ""])
    if not esiti:
        linee.append("In attesa del primo resoconto di fine giornata.")
    for v in reversed(esiti[-7:]):
        n, m = len(v["richiesti"]), len(v["confermati"])
        copertura = f"{m}/{n}" if n else "—"
        linee.append(f"- [{data(v['turno'])}]({origine(v['turno'])}) · Riscontri **{copertura}**.")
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
        linee.extend(["### " + nome, "", luoghi, "", "| Macchinario | Menzione | Controllo di Aron | Scadenza | Accesso | Stato noto |",
                      "|---|---|---|---|---|---|"])
        for k in gruppo:
            b = beni[k]
            f = b["fonte"]
            link = "../fonti/05.md#L" + f if f.isdecimal() else origine(f)
            def rimando(v):
                return f"[{data(v)}]({origine(v)})" if v and v != "?" and v >= PRIMO else data(v)
            sc = scadenza(b)
            prossima = "Vincolo" if b["accesso"] == "Sospeso" else (sc.strftime("%d/%m/%y") if sc else "ignota")
            problema = " · **Aperto** " + b["problema"] if b["problema"] else ""
            if b["assenza"]:
                problema += " · **Assenza segnalata** " + data(b["assenza"])
                prossima = "Da chiarire"
            priorita = " ★" if b["critico"] == "1" else ""
            linee.append(f"| [{b['bene']}]({link}){priorita} · {k} | {rimando(b['menzione'])} | "
                         f"{rimando(b['controllo'])} | {prossima} | {b['accesso']} | {b['condizione']}{problema} |")
        linee.append("")
    linee.extend(["★ Macchinario prioritario.",
                  "", "## Storico recente delle ispezioni", ""])
    visite = [f"- [{data(e['turno'])}]({origine(e['turno'])}) · {beni[k]['bene']} · {v}"
              for e in reversed(eventi) for k, v in e.get("ispezioni", {}).items()]
    linee.extend(visite[:30] or ["Nessun controllo di Aron confermato nella prova."])
    return "\n".join(linee) + "\n"


def richiami(testo_attese, beni, eventi):
    """Solo il segmento riservato della riga già presente nelle attese."""
    t = eventi[-1]["turno"]
    scorso = next((e for e in reversed(eventi) if e.get("ispezioni")), None)
    if scorso:
        ultimo = zona(beni, scorso["ispezioni"])
        riepilogo = f"Ultima verifica {data(scorso['turno'])} in {ultimo}."
    else:
        riepilogo = "Nessuna ispezione confermata."
    zone = confermate(beni, t)
    fatte = sum(len(v[0]) for v in zone.values())
    riepilogo += f" Confermate dal narratore {fatte} su {fatte + sum(len(v[1]) for v in zone.values())}."
    v = proposta(beni, t)
    if v:
        riepilogo += " Service da fare · " + testo_proposta(beni, v)
        if v[0] == "fuori":
            riepilogo += " Sono fuori casa: Aron ci va da solo, senza scorta."
    else:
        riepilogo += " Nessuna macchina scaduta, né in casa né fuori: Aron fa un lavoro di progetto."
        prossime = sorted((scadenza(b), b["bene"]) for b in seguite(beni).values()
                          if assegnabile(b) and scadenza(b) and viva(b, oggi(t)))
        if prossime:
            riepilogo += f" Prossima scadenza {prossime[0][0]:%d/%m/%y} · {prossime[0][1]}."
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
            trovate = nominate(radice, t, modelli(radice))
            if trovate:
                mancano = sorted(set(trovate) - set(evento.get("citati", [])) - set(evento.get("scartati", {})))
                esigi(not mancano, "Macchine nominate nelle cronache e assenti da citati o scartati: "
                      + ", ".join(mancano) + ". Vedere python3 strumenti/manutenzione.py --nomi " + t)
            eventi.append(deepcopy(evento))
            nuovo = True
    beni = ricostruisci(elenco, eventi)
    esigi(eventi[-1]["turno"] >= "2026-12-24_02", "Manca il raccordo con i cinque turni iniziali")
    mod = modelli(radice)
    if mod:
        senza = sorted(k for k, b in beni.items() if macchina(b) and k not in mod)
        esigi(not senza and set(mod) <= set(beni), "Allineare allineamenti/nomi.csv col catalogo: " + ", ".join(senza))
    vista = rapporto(beni, eventi)
    attese = radice / "attese.md"
    prima = attese.read_text(encoding="utf-8")
    attuali = richiami(prima, beni, eventi)
    if controlla:
        esigi(attuali == prima, "Prossimo controllo da allineare nelle attese")
        # stato.md lo scrive pagina.py dopo questo controllo: l'ultimo turno è quello dell'ultimo registro
        registri = sorted(p.stem for p in (radice / "registri").glob("*.md") if re.fullmatch(r"\d{4}-\d\d-\d\d_\d\d", p.stem))
        if registri:
            esigi(registri[-1] == eventi[-1]["turno"], "Diario e registri non allineati: l'ultimo evento del diario è di "
                  + eventi[-1]["turno"] + ", l'ultimo registro di " + registri[-1])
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
    gruppo.add_argument("--nomi", metavar="TURNO", help="Macchine nominate dal narratore nelle cronache salvate del turno")
    gruppo.add_argument("--restanti", nargs=2, metavar=("ZONA", "TURNO"), help="Macchine della zona (" + ", ".join(GIRI)
                        + ") non ancora nominate dal turno in cui Aron è stato mandato")
    a = ap.parse_args()
    if a.restanti:
        z, da = a.restanti
        esigi(z in GIRI, "Zone: " + ", ".join(GIRI))
        giorno(da)
        with (RADICE / "allineamenti" / "beni.csv").open(encoding="utf-8", newline="") as stream:
            elenco = list(csv.DictReader(stream))
        diario = (RADICE / "allineamenti" / "aron.jsonl").read_text(encoding="utf-8")
        beni = ricostruisci(elenco, [json.loads(r) for r in diario.splitlines()])
        v = restanti(beni, z, da)
        print(f"{GIRI[z]}: {len(della_zona(beni, z)) - len(v)} nominate su {len(della_zona(beni, z))} dal turno {da}.")
        print("Restano: " + ("; ".join(beni[k]["bene"] for k in v) or "nessuna"))
        raise SystemExit
    if a.nomi:
        trovate = nominate(RADICE, a.nomi, modelli(RADICE))
        esigi(trovate is not None, "Manca letture/" + a.nomi + ".json")
        for k, frasi in sorted(trovate.items()):
            print(f"{k} · {len(frasi)}")
            for nome, frase in sorted(frasi, key=lambda x: x[1].startswith(RICHIESTA))[:4]:  # prima ciò che dice il narratore
                print(f"   {nome}: {frase}")
        print("citati: " + json.dumps(sorted(trovate)))
        print("Leggere le frasi: una negazione o un altro oggetto col nome simile va in scartati col motivo. Dove la frase "
              "ripete il nostro ordine è la richiesta: guardare se nel turno il narratore conferma o smentisce la macchina.")
        raise SystemExit
    evento = json.loads(a.evento.read_text(encoding="utf-8"), object_pairs_hook=unici) if a.evento else None
    vista = aggiorna(RADICE, evento, a.controlla)
    print(vista.partition("## Macchinari per postazione")[0].strip())
