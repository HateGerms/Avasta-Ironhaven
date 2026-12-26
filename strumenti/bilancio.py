"""Bilancio del Morning dai registri reali, senza scritture e senza chiamate di rete."""
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path
import re
import sys
from check import ORDINE
from efficienza import DA

ESITI = ("pieno", "con difetto", "parziale", "fallito", "senza istruzioni")
CAUSE = {"A": "regola già esistente ignorata", "B": "verifica del mondo mancata",
         "C": "testo interpretato diversamente", "D": "limite del narratore"}
BASE = "2026-12-24_02"
RACCORDO = dict(zip(("2026-12-23_10", "2026-12-23_14", "2026-12-23_18",
                     "2026-12-23_22", BASE),
                    ("Noon del 23", "Afternoon del 23", "Evening del 23",
                     "Midnight del 23", "Pre-dawn del 24")))


def finestra(morning):
    d = datetime.strptime(morning, "%Y-%m-%d_%H")
    if d.hour != 6 or d.strftime("%Y-%m-%d_%H") != morning:
        raise ValueError("Indicare la data del Morning e il suffisso _06")
    return [(d - timedelta(hours=h)).strftime("%Y-%m-%d_%H") for h in range(20, -1, -4)]


def _celle(riga):
    return [c.strip() for c in riga.strip().strip("|").split("|")]


def _raccordo(testo, turno):
    chiave = "| [" + RACCORDO[turno] + "]("
    righe = [r for r in testo.splitlines() if r.startswith(chiave)]
    if len(righe) != 1:
        raise ValueError(f"{turno}: manca una riga univoca nel raccordo")
    righe_esiti = [int(x) for x in _celle(righe[0])[1:6]]
    if len(righe_esiti) != 5 or sum(righe_esiti) != len(ORDINE) or min(righe_esiti) < 0:
        raise ValueError("Totali del raccordo incoerenti")
    return Counter(dict(zip(ESITI, righe_esiti))), Counter(), []


def analizza(testo, turno):
    """Una sola tabella di esiti per turno. Nessun voto desunto dalle icone nel racconto."""
    if turno in RACCORDO:
        return _raccordo(testo, turno)
    inizio = f"## Esiti {turno}"
    if testo.splitlines().count(inizio) != 1:
        raise ValueError(f"{turno}: sezione degli esiti assente o doppia")
    sezione = testo.split(inizio, 1)[1].split("\n## ", 1)[0].splitlines()
    righe = [_celle(r) for r in sezione if r.strip().startswith("|")]
    if (len(righe) != 2 + len(ORDINE) or
            righe[0] != ["Personaggio", "Esito", "Cause", "Fatti e rimedio"] or
            len(righe[1]) != 4 or any(not re.fullmatch(":?-{3,}:?", c) for c in righe[1])):
        raise ValueError(f"{turno}: tabella incompleta o non valida")
    visti, esiti, cause, casi = set(), Counter(), Counter(), []
    for r in righe[2:]:
        if len(r) != 4:
            raise ValueError("Servono quattro colonne")
        nome, esito, motivo, nota = r
        if nome not in ORDINE or nome in visti or esito not in ESITI or not nota:
            raise ValueError(f"{turno}: controllare la riga di {nome}")
        visti.add(nome)
        esiti[esito] += 1
        if esito == "pieno":
            if motivo not in ("-", "—"):
                raise ValueError(f"{nome}: usare un trattino per un pieno")
            continue
        codici = [c.strip() for c in motivo.split(",")]
        if motivo == "?":
            codici = []
        if len(set(codici)) != len(codici) or any(c not in CAUSE for c in codici):
            raise ValueError(f"{nome}: causa non valida")
        cause.update(codici)
        casi.append((turno, nome, esito, motivo, nota))
    return esiti, cause, casi


def efficienza(testo, turno):
    """Giudizio sulla scelta, indipendente dall'esecuzione del narratore."""
    if turno < DA:
        return {}
    titolo = f"## Efficienza {turno}"
    if testo.splitlines().count(titolo) != 1:
        raise ValueError(f"{turno}: sezione efficienza assente o doppia")
    sezione = testo.split(titolo, 1)[1].split("\n## ", 1)[0].splitlines()
    righe = [_celle(r) for r in sezione if r.strip().startswith("|")]
    if (len(righe) != len(ORDINE) + 2 or righe[0] != ["Personaggio", "Punti", "Motivo"]
            or len(righe[1]) != 3 or any(not re.fullmatch(":?-{3,}:?", c) for c in righe[1])):
        raise ValueError(f"{turno}: tabella di efficienza incompleta")
    voti = {}
    for r in righe[2:]:
        if (len(r) != 3 or r[0] not in ORDINE or r[0] in voti or r[1] not in {"0", "1", "2", "?"}
                or len(set(re.findall(r"[^\W\d_]+", r[2].casefold()))) < 3):
            raise ValueError(f"{turno}: controllare efficienza e motivo per {r[0]}")
        voti[r[0]] = (r[1], r[2])
    return voti


def bilancio(morning, registri):
    totale, cause, casi, mancanti, inclusi = Counter(), Counter(), [], [], []
    punti, rivedere = Counter(), []
    for turno in finestra(morning):
        fonte = BASE if turno in RACCORDO else turno
        if fonte not in registri:
            mancanti.append(turno)
            continue
        e, c, dettagli = analizza(registri[fonte], turno)
        for nome, (voto, motivo) in efficienza(registri[fonte], turno).items():
            punti[voto] += 1
            if voto != "2":
                rivedere.append((turno, nome, voto, motivo))
        totale.update(e)
        cause.update(c)
        casi.extend(dettagli)
        inclusi.append(turno)
    return dict(inclusi=inclusi, mancanti=mancanti, esiti={e: totale[e] for e in ESITI},
                efficienza=dict(punti), rivedere=rivedere,
                cause=dict(cause), casi=casi, attribuzioni_storiche_da_verificare=[
                    t for t in inclusi if t in RACCORDO])


def descrivi(b):
    e = b["esiti"]
    n = sum(e.values())
    testo = [f"Copertura di {len(b['inclusi'])}/6 turni. Pieni {e['pieno']}/{n}." if n
             else "Nessun turno disponibile."]
    if b["mancanti"]:
        testo.append("Bilancio parziale. Mancano " + ", ".join(b["mancanti"]) + ".")
    testo.append(f"Con difetto {e['con difetto']}, parziali {e['parziale']}, falliti {e['fallito']}, senza istruzioni {e['senza istruzioni']}.")
    if b["attribuzioni_storiche_da_verificare"]:
        testo.append("Nel raccordo storico contano solo gli esiti. Verificare le cause sui registri originali.")
    for codice, numero in sorted(b["cause"].items()):
        testo.append(f"{codice} · {CAUSE[codice]} · {numero}")
    for dati in b["casi"]:
        testo.append(" · ".join(dati))
    if b["efficienza"]:
        voti = Counter(b["efficienza"])
        n = sum(voti.values()) - voti["?"]
        risultato = f"{2*voti['2'] + voti['1']}/{2*n} punti" if n else "nessuna scelta valutabile"
        testo.append(f"Efficienza delle scelte · {risultato} · {n} valutate · {voti['?']} incerte.")
        for dati in b["rivedere"]:
            testo.append(" · ".join(dati))
    return "\n".join(testo)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Uso: python3 strumenti/bilancio.py AAAA-MM-GG_06")
    giorno = sys.argv[1]
    cartella = Path(__file__).resolve().parents[1] / "registri"
    fonti = {BASE if t in RACCORDO else t for t in finestra(giorno)}
    file = {t: cartella / (t + ".md") for t in fonti}
    print(descrivi(bilancio(giorno, {t: f.read_text(encoding="utf-8") for t, f in file.items() if f.exists()})))
