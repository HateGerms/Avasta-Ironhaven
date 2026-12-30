"""Registro dei componenti alieni da lucidare ed esaminare prima del sonno. Elaborazione locale, senza rete.

Davide, 26 dicembre 2026, 18:51: prima di dormire Baldrik lucida e analizza i componenti alieni del suo Gear,
Varrik fa lo stesso col Volt; 19:37: una piccola lista come quella della manutenzione di Aron, per tenere traccia.
"""
import argparse
import csv
import json
from pathlib import Path
import re

RADICE = Path(__file__).resolve().parents[1]
CATALOGO = "allineamenti/componenti.csv"
DIARIO = "allineamenti/componenti.jsonl"
VISTA = "allineamenti/componenti.md"
CAMPI = ("id", "chi", "gruppo", "nome")
PER_SERA = {"Baldrik": 3, "Varrik": 1}  # due o tre per sera a Baldrik, senza elenchi; uno a Varrik quando il Volt è suo
USCITI = ("Gundren",)  # componenti passati ad altri: restano nel catalogo ma fuori dalla rotazione
TURNO = re.compile(r"^\d{4}-\d\d-\d\d_(?:02|06|10|14|18|22)$")
# Nei blocchi passano solo lettere, numeri, spazi e . , ' ! ?: il trattino e le parentesi del Gear vanno tolti.
# Dall'Evening del 29 dicembre il Volt è smontato: si nominano i pezzi alieni rimasti, senza il nome dell'insieme.
BLOCCO = {"volt": "the sealed alien power cell block and the power distribution control unit from your old pack frame"}
# Pezzi montati sulla centrale aliena del Brak II: non si propongono, perché al Pre-dawn del 30 dicembre Baldrik
# per lucidarli ne ha smontati tre. Se un pezzo torna nello zaino si toglie da qui.
MONTATI = {"instradamento", "regolatori_motore", "rele_regolatore", "gimbal", "control_unit_intatta",
           "modulo_controllo", "pompa", "valvola", "control_ambiente", "condotti_niobio", "celle_attive", "rele_denso", "sottopannello_monitor"}
# Pezzi fuori dalla lucidatura per decisione di Davide, 30 dicembre 2026, 15:23: il Volt non esiste più.
FERMI = {"volt"}
ID = re.compile(r"^[a-z0-9_]+$")


def esigi(ok, motivo):
    if not ok:
        raise ValueError(motivo)


def catalogo(radice=RADICE):
    with open(Path(radice) / CATALOGO, encoding="utf-8", newline="") as f:
        lettore = csv.DictReader(f)
        esigi(tuple(lettore.fieldnames or ()) == CAMPI, f"{CATALOGO}: colonne attese {', '.join(CAMPI)}")
        righe = list(lettore)
    visti = set()
    for r in righe:
        esigi(ID.match(r["id"] or ""), f"{CATALOGO}: ID non valido {r['id']!r}")
        esigi(r["id"] not in visti, f"{CATALOGO}: ID ripetuto {r['id']}")
        esigi(r["chi"] in (*PER_SERA, *USCITI), f"{CATALOGO}: {r['id']}: chi deve essere uno fra {', '.join((*PER_SERA, *USCITI))}")
        esigi((r["nome"] or "").strip() and (r["gruppo"] or "").strip(), f"{CATALOGO}: {r['id']}: nome e gruppo obbligatori")
        visti.add(r["id"])
    esigi(righe, f"{CATALOGO}: catalogo vuoto")
    return righe


def diario(radice=RADICE):
    p = Path(radice) / DIARIO
    if not p.exists():
        return []
    return [json.loads(riga) for riga in p.read_text(encoding="utf-8").splitlines() if riga.strip()]


def _controlla_evento(evento, ids):
    esigi(isinstance(evento, dict), "evento: serve un oggetto JSON")
    esigi(set(evento) <= {"turno", "esaminati", "nota"}, "evento: chiavi ammesse turno, esaminati, nota")
    t = evento.get("turno")
    esigi(isinstance(t, str) and TURNO.match(t), f"evento: turno non valido {t!r}, formato AAAA-MM-GG_HH")
    es = evento.get("esaminati")
    esigi(isinstance(es, dict) and es, "evento: esaminati deve essere un dizionario ID -> breve esito, non vuoto")
    for k, v in es.items():
        esigi(k in ids, f"evento {t}: ID sconosciuto {k}, aggiungerlo prima al catalogo")
        esigi(isinstance(v, str) and len(v.split()) >= 3, f"evento {t}: {k}: esito concreto di almeno tre parole")
    esigi(isinstance(evento.get("nota", ""), str), f"evento {t}: la nota deve essere testo")


def valida(evento, cat, eventi):
    """True se l'evento va aggiunto, False se è una ripetizione identica. Errore se è incoerente."""
    _controlla_evento(evento, {r["id"] for r in cat})
    t = evento["turno"]
    for e in eventi:
        if e["turno"] == t:
            esigi(e == evento, f"evento: il turno {t} è già nel diario con dati diversi; correggere nel turno seguente")
            return False
    if eventi:
        esigi(t > eventi[-1]["turno"], f"evento: il turno {t} precede l'ultimo del diario ({eventi[-1]['turno']})")
    return True


def controlla_diario(cat, eventi):
    ids = {r["id"] for r in cat}
    precedente = ""
    for e in eventi:
        _controlla_evento(e, ids)
        esigi(e["turno"] > precedente, f"{DIARIO}: turni non in ordine crescente ({e['turno']})")
        precedente = e["turno"]


def nel_blocco(r):
    """Il nome del Gear nella forma che i blocchi accettano."""
    if r["id"] in BLOCCO:
        return BLOCCO[r["id"]]
    testo = re.sub(r"[^A-Za-z0-9 .,'!?]", " ", r["nome"].replace("-", " "))
    return re.sub(r"\s+", " ", testo).strip(" ,.")


def stato(cat, eventi):
    ultimo = {r["id"]: (None, "") for r in cat}
    for e in eventi:
        for k, v in e["esaminati"].items():
            ultimo[k] = (e["turno"], v)
    return ultimo


def prossimi(cat, eventi, chi, n=None):
    """Prima i componenti mai esaminati, nell'ordine del catalogo, poi quelli esaminati da più tempo."""
    n = PER_SERA[chi] if n is None else n
    st = stato(cat, eventi)
    suoi = [(i, r) for i, r in enumerate(cat) if r["chi"] == chi and r["id"] not in MONTATI | FERMI]
    suoi.sort(key=lambda x: (st[x[1]["id"]][0] is not None, st[x[1]["id"]][0] or "", x[0]))
    return [r for _, r in suoi[:n]]


def _cella(s):
    return str(s).replace("|", "\\|")


def vista(cat, eventi):
    st = stato(cat, eventi)
    con_pezzi = [chi for chi in PER_SERA if prossimi(cat, eventi, chi)]  # chi non ha componenti non compare
    righe = [
        "# Componenti alieni da lucidare ed esaminare",
        "",
        "[Attese](../attese.md) · [Procedura](../strumenti/componenti.md) · [Catalogo](componenti.csv) · [Diario](componenti.jsonl)",
        "",
        "**Davide, 26 dicembre 2026, 18:51.** Prima di dormire Baldrik lucida ed esamina i componenti alieni del suo Gear, "
        "Varrik faceva lo stesso col Volt. Due o tre per sera, a rotazione, col nome della scheda e senza elenchi; ciò che Baldrik "
        "capisce va nell'Alien Machine Handbook. Lo scopo è che il narratore non dimentichi i pezzi alieni. Pagina generata da "
        "`python3 strumenti/componenti.py`: non modificarla a mano."
        " **Davide, 30 dicembre 2026, 15:23:** il Volt non esiste più, i suoi pezzi non si lucidano più.",
        "",
        "**Montati sulla centrale, mai proposti** · " + "; ".join(r["nome"] for r in cat if r["id"] in MONTATI) + ".",
        "",
        "**Fermi, mai proposti** · " + "; ".join(r["nome"] for r in cat if r["id"] in FERMI) + ".",
        "",
        "**Prossimo Pre-dawn** · " + " · ".join(
            f"{chi}: " + "; ".join(f"«{r['nome']}»" for r in prossimi(cat, eventi, chi)) for chi in con_pezzi),
        "",
        "**Nei blocchi** · " + " · ".join(
            f"{chi}: " + "; ".join(nel_blocco(r) for r in prossimi(cat, eventi, chi)) for chi in con_pezzi),
        "",
        "| Componente nel Gear | Chi | Gruppo | Ultima volta | Che cosa si è visto |",
        "|---|---|---|---|---|",
    ]
    ordine = sorted(range(len(cat)), key=lambda i: (
        (*PER_SERA, *USCITI).index(cat[i]["chi"]), st[cat[i]["id"]][0] is not None, st[cat[i]["id"]][0] or "", i))
    for i in ordine:
        r = cat[i]
        t, v = st[r["id"]]
        righe.append(f"| {_cella(r['nome'])} | {r['chi']} | {r['gruppo']} | {t or 'mai'} | {_cella(v) if v else '—'} |")
    return "\n".join(righe) + "\n"


def aggiorna(radice=RADICE, evento=None, controlla=False):
    radice = Path(radice)
    cat = catalogo(radice)
    eventi = diario(radice)
    controlla_diario(cat, eventi)
    nuovo = valida(evento, cat, eventi) if evento is not None else False
    if nuovo:
        eventi = eventi + [evento]
    testo = vista(cat, eventi)
    if controlla:
        p = radice / VISTA
        esigi(p.exists() and p.read_text(encoding="utf-8") == testo,
              f"{VISTA} non è allineata: eseguire python3 strumenti/componenti.py")
    else:
        if nuovo:
            with open(radice / DIARIO, "a", encoding="utf-8") as f:
                f.write(json.dumps(evento, ensure_ascii=False, sort_keys=True) + "\n")
        (radice / VISTA).write_text(testo, encoding="utf-8")
    return {chi: [nel_blocco(r) for r in prossimi(cat, eventi, chi)] for chi in PER_SERA}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    gruppo = ap.add_mutually_exclusive_group()
    gruppo.add_argument("--evento", type=Path, help="Esiti di un Pre-dawn in un file JSON temporaneo")
    gruppo.add_argument("--controlla", action="store_true", help="Controlla catalogo, diario e pagina senza scrivere")
    a = ap.parse_args(argv)
    evento = json.loads(a.evento.read_text(encoding="utf-8")) if a.evento else None
    for chi, nomi in aggiorna(RADICE, evento, a.controlla).items():
        if nomi:
            print(f"{chi}: " + "; ".join(nomi))


if __name__ == "__main__":
    main()
