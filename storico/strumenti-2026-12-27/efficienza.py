"""Priorità, alternative compatibili e rilievi sulla bozza. Solo letture locali."""
from copy import deepcopy
from datetime import datetime, timedelta
import json
import re

from check import CATFOLK, ELFI, ESECUTORI, ORDINE
from strategie import _DELEGA, _generica, _gia_fatto, _parole
from mandato import _sha

DA = "2026-12-26_18"
CLASSI = ("vincolo", "sblocco", "produzione", "accessorio")
IMPEGNI = ("breve", "leggero", "normale", "pesante")
REQUISITI = {"scavo", "precisione", "riposo", "trasporto"}
_PESI = re.compile(r"\b(?:carichi pesanti|pesi pesanti|heavy loads?|heavy lifting)\b", re.I)
_LUNGO = re.compile(r"\b(?:viaggi[oa]|spedizione|trasferta|tutto il turno|trip|all shift|haul)\b", re.I)
_MANO = re.compile(r"\b(?:spin|weave|grind|mill|saw|pump|draw|roll|twist|drill)\b[^.!?]{0,80}"
                   r"\b(?:by hand|manually|with (?:a |the )?(?:pebble|hand spindle))\b|"
                   r"\b(?:hand (?:spin|grind|weave)|manually (?:spin|weave|grind|pump|draw|roll))\b", re.I)
_MACCHINA = re.compile(r"\b(?:spinning (?:wheel|machine|frame)|motor|powered|mechanical|electric)\b", re.I)
_EXTRA = re.compile(r"\b(?:protective guard|switch cover|button cover|toolbox|oiler|bench brush)\b", re.I)


def attiva(turno, rettifica=False):
    return turno >= DA or (rettifica and turno == "2026-12-26_14")


def _nota(testo):
    t = _parole(testo) if isinstance(testo, str) else ""
    return len(set(t.split())) >= 3 and not _generica(t)


def ordina(fonti, lavori):
    """Prima dei nomi. A pari classe conservare la precedenza decisa sui fatti."""
    if not isinstance(lavori, list) or not lavori:
        raise ValueError("Manca la lista delle priorità")
    indice, risultati = {}, set()
    campi = {"id", "risultato", "fonte", "classe", "impegno"}
    for j in lavori:
        if (not isinstance(j, dict) or not campi <= j.keys() or j.keys() - campi - {"stato", "richiede", "requisiti"}
                or j["classe"] not in CLASSI or j["impegno"] not in IMPEGNI
                or j.get("stato", "aperto") not in ("aperto", "chiuso", "bloccato")
                or not isinstance(j["fonte"], str) or j["fonte"] not in fonti
                or not isinstance(j["id"], str) or not re.fullmatch(r"[\w-]+", j["id"])
                or not isinstance(j.get("requisiti", []), list)
                or any(not isinstance(x, str) or x not in REQUISITI for x in j.get("requisiti", []))
                or not _nota(j["risultato"])):
            raise ValueError(f"Priorità incompleta o fonte assente dal mandato: {j}")
        risultato = " ".join(re.findall(r"\w+", j["risultato"].casefold()))
        if j["id"] in indice or risultato in risultati:
            raise ValueError("Priorità duplicata")
        risultati.add(risultato)
        indice[j["id"]] = j
    for k, j in indice.items():
        richiesti = j.get("richiede", [])
        if (not isinstance(richiesti, list) or any(not isinstance(x, str) or x == k or x not in indice
                                                   for x in richiesti)):
            raise ValueError(f"{k}: indicare i prerequisiti della lista")
    return sorted(deepcopy(lavori), key=lambda j: CLASSI.index(j["classe"]))


def _aperto(j, indice):
    return j.get("stato", "aperto") == "aperto" and all(
        indice[x].get("stato") == "chiuso" for x in j.get("richiede", []))


def _compatibile(j, nome, limite, riposo):
    requisiti = j.get("requisiti", [])
    if (("riposo" in requisiti and not riposo) or (nome in ELFI and "scavo" in requisiti)
            or (nome in ELFI + CATFOLK and "trasporto" in requisiti)
            or (nome in ESECUTORI and "precisione" in requisiti)):
        return False
    if IMPEGNI.index(j["impegno"]) > IMPEGNI.index(limite):
        return False
    if (limite == "breve" and _LUNGO.search(j["risultato"])) or (
            (nome in ELFI + CATFOLK or limite != "pesante")
            and (j["impegno"] == "pesante" or _PESI.search(j["risultato"]))):
        return False
    return True


def confronto(lavori, nome, scheda, testo, protetta=False):
    """Primo lavoro diverso ancora praticabile. Ogni esclusione va motivata."""
    indice = {j["id"]: j for j in lavori}
    lavoro = scheda.get("lavoro")
    esclusi = scheda.get("esclusi", {})
    limite = scheda.get("limite", "pesante")
    if (not isinstance(lavoro, str) or lavoro not in indice or limite not in IMPEGNI
            or not isinstance(esclusi, dict) or lavoro in esclusi or esclusi.keys() - indice.keys()
            or any(not _nota(m) for m in esclusi.values())):
        raise ValueError(f"{nome}: controllare lavoro, limite ed esclusioni motivate")
    riposo = "riposo" in scheda["attivita"] or re.search(r"\bsleep\b", testo, re.I)
    if riposo:
        limite = "breve"
    scelto = indice[lavoro]
    if not protetta:
        if not _aperto(scelto, indice):
            raise ValueError(f"{nome}: {lavoro} già concluso, bloccato o senza prerequisiti")
        if not _compatibile(scelto, nome, limite, riposo):
            raise ValueError(f"{nome}: {lavoro} incompatibile con i requisiti o il riposo")
        frase = scheda.get("azione")
        if (not isinstance(frase, str) or len(_parole(frase).split()) < 2
                or frase.casefold() not in testo.casefold()):
            raise ValueError(f"{nome}: citare l'azione effettiva nella bozza")
    for j in lavori:
        if (j != scelto and j["id"] not in esclusi and _aperto(j, indice)
                and _compatibile(j, nome, limite, riposo)):
            return j
    if protetta or riposo:
        return None
    raise ValueError(f"{nome}: manca un'alternativa praticabile nella lista delle priorità")


def _ripiego(testo, s):
    if s.get("ripiego"):
        return s["ripiego"]
    rami = re.split(r"\b(?:otherwise|or else|if not|failing that),?\s+", testo, flags=re.I)
    return rami[-1].split(".")[0] if len(rami) > 1 else ""


def _stesso(a, b):
    def parole(t):
        return {p.rstrip("s") for p in _parole(t).split() if len(p) > 3
                and p not in {"make", "more", "some", "then", "your", "from", "with", "have"}}
    x, y = parole(a), parole(b)
    return bool(a and b and (_parole(a) == _parole(b) or (x & y and (x <= y or y <= x))))


def precedenti(radice, turno):
    """Risalire alla versione verificata più recente per persona, incluse le rettifiche."""
    base = radice / "piani"
    data = datetime.strptime(turno, "%Y-%m-%d_%H")
    fonti = [data - timedelta(hours=4)]
    if data.hour == 6:
        fonti.insert(0, data - timedelta(hours=8))  # Riserva, poi conferma dopo il Pre-dawn.
    esiti = {}
    for origine in fonti:
        chiave = origine.strftime("%Y-%m-%d_%H")
        catena = {}
        for file in [base / (chiave + ".json"), *(base / "rettifiche").glob(chiave + "_*.json")]:
            v = file.with_suffix(".verifiche.json")
            if not v.exists():
                # Un piano privo di verifiche non dimostra l'invio.
                continue
            if not file.exists():
                raise ValueError(f"Rileggere il piano per {chiave}")
            raw = file.read_text(encoding="utf-8")
            p, stato = json.loads(raw), json.loads(v.read_text(encoding="utf-8"))
            if (stato.get("piano") != _sha(raw) or p.get("turno") != chiave or stato.get("turno") != chiave
                    or not isinstance(stato.get("verificati"), list)
                    or any(n not in ORDINE for n in stato["verificati"])):
                raise ValueError(f"Rileggere piano e verifiche per {chiave}")
            padre = p.get("rettifica", {}).get("piano")
            if padre in catena:
                raise ValueError(f"Rettifiche ambigue per {chiave}")
            catena[padre] = p, stato
        padre = None
        while padre in catena:
            p, stato = catena.pop(padre)
            padre = stato["piano"]
            if turno in p["destinazioni"]:
                i = p["destinazioni"].index(turno)
                for n in stato["verificati"]:
                    esiti[n] = _ripiego(p["dopo"][n][i], p.get("strategie", {}).get(turno, {}).get(n, {}))
        if catena:
            raise ValueError(f"Rileggere la catena dei piani per {chiave}")
    return {n: v for n, v in esiti.items() if v}


def segnali(testo, scheda, prima, scelto, migliore):
    """Indizi da risolvere sui fatti. Una delega breve non occupa il turno del delegante."""
    personale = _DELEGA.sub("", testo.casefold())
    if _MANO.search(testo) or any(
            re.search(r"\bspin\b[^.!?]{0,60}\byarn\b", frase, re.I) and not _MACCHINA.search(frase)
            for frase in re.split(r"[.!?]", testo)):
        yield "manuale"
    ripiego = _ripiego(testo, scheda)
    if ripiego:
        yield "ripiego ripetuto" if _stesso(ripiego, prima) else "necessità del ripiego"
    if _gia_fatto(testo.casefold()) or re.search(
            r"\b(?:remake|rebuild|redo|repeat|make another copy of)\b[^.!?]*\b(?:finished|tested|complete)\b",
            testo, re.I):
        yield "già fatto"
    if scelto["classe"] == "accessorio" or _EXTRA.search(personale):
        yield "accessorio"
    if migliore and CLASSI.index(migliore["classe"]) < CLASSI.index(scelto["classe"]):
        yield "priorità superata"


def apri(destinazioni, prima, dopo, strategie, mandato, priorita, storico):
    obiezioni, confronti = {}, {}
    ultimo = dict(storico)
    for i, d in enumerate(destinazioni):
        lavori = priorita[d]
        if ordina(mandato["fonti"], lavori) != lavori:
            raise ValueError(f"{d}: ordinare le priorità prima di assegnare")
        indice = {j["id"]: j for j in lavori}
        obiezioni[d], confronti[d] = {}, {}
        for n in ORDINE:
            t, s = dopo[n][i], strategie[d][n]
            protetta = prima[n][i] == t
            altra = confronto(lavori, n, s, t, protetta)
            scelta = indice[s["lavoro"]]
            rilievi = [] if protetta else segnali(t, s, ultimo.get(n, ""), scelta, altra)
            alternativa = altra["risultato"] if altra else (
                "Rinviare il cambiamento alla prima casella libera" if protetta
                else "Preservare il sonno senza aggiungere altre incombenze")
            confronti[d][n] = dict(alternativa=alternativa, motivo="")
            obiezioni[d][n] = dict(contro="", rilievi={k: ["", ""] for k in rilievi})
            ultimo[n] = _ripiego(t, s)
    return dict(confronti=confronti, obiezioni=obiezioni)


def verifica(p, storico):
    r, ds = p["riesame"], p["destinazioni"]
    attesi = apri(ds, p["prima"], p["dopo"], p["strategie"], p["mandato"], p["priorita"], storico)
    note = r["obiezioni"]
    if not isinstance(note, dict) or note.keys() != attesi["obiezioni"].keys():
        raise ValueError("Servono le obiezioni per ogni destinazione")
    for d in ds:
        if not isinstance(note[d], dict) or set(note[d]) != set(ORDINE):
            raise ValueError(f"{d}: rivalutare tutti gli undici")
        for n in ORDINE:
            c, o = r["confronti"][d][n], note[d][n]
            if c["alternativa"] != attesi["confronti"][d][n]["alternativa"]:
                raise ValueError(f"{d} {n}: confrontare la prima alternativa praticabile")
            if (not isinstance(o, dict) or set(o) != {"contro", "rilievi"}
                    or not _nota(o["contro"]) or _parole(o["contro"]) in {_parole(v) for v in c.values()}
                    or not isinstance(o["rilievi"], dict)
                    or o["rilievi"].keys() != attesi["obiezioni"][d][n]["rilievi"].keys()):
                raise ValueError(f"{d} {n}: precisare l'obiezione e conservare i rilievi")
            for codice, prova in o["rilievi"].items():
                if not isinstance(prova, list) or len(prova) != 2:
                    raise ValueError(f"{d} {n}: {codice}, indicare fonte ed estratto")
                fonte, estratto = prova
                if (not isinstance(fonte, str) or fonte not in p["mandato"]["fonti"]
                        or not _nota(estratto) or estratto not in p["mandato"]["fonti"][fonte]
                        or (codice in ("ripiego ripetuto", "già fatto")
                            and not re.fullmatch(r"[NR]\d{2,}", fonte))):
                    raise ValueError(f"{d} {n}: {codice}, correggere o indicare la fonte pertinente")
