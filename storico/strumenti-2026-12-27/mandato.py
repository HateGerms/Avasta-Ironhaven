"""Confronto fra fonti anteriori al piano e caselle effettive. Nessun accesso al gioco."""
from copy import deepcopy
from hashlib import sha1
from pathlib import Path
import re

from check import ORDINE, TURNI

ORE = ("02", "06", "10", "14", "18", "22")
# In attese.md, a classificazione finita, una riga con questo commento attiva le righe facoltative.
CLASSIFICATE = re.compile(r"<!--\s*scadenze-marcate\s*-->")
# Marcatori nelle righe delle attese, di solito nella colonna «Quando si guarda».
SCADE = re.compile(r"\[scade (\d{4}-\d\d-\d\d_(?:02|06|10|14|18|22))\]")
OGNI_GIRO = re.compile(r"\[ogni giro\]")
OGNI_FASE = re.compile(r"\[ogni (" + "|".join(TURNI) + r")\]")

# Parole da verificare separatamente nelle richieste dirette, anche in un unico ordine.
# Nessuna inferenza dalle citazioni storiche, dalle condizioni o dalle scorte.
MINERALI = {
    "oro": ("gold",), "platino": ("platinum",), "ferro": ("iron",),
    "argento": ("silver",), "rame": ("copper",), "stagno": ("tin",),
    "zinco": ("zinc",), "nichel": ("nickel",), "grafite": ("graphite",),
    "bauxite": ("bauxite",), "cromite": ("chromite",), "quarzo": ("quartz",),
}
TERMINI = {
    **MINERALI,
    "gru": ("crane",), "cavo": ("cable", "wire rope"), "micrometro": ("micrometer",),
    "astuccio": ("case", "pouch"), "campione": ("sample", "specimen"),
    "cuoio": ("leather",), "sego": ("tallow",), "legna": ("firewood", "wood"),
    "pemmican": ("pemmican",), "carne secca": ("dried meat", "jerky"),
}


def _contiene(testo, parole):
    return any(re.search(r"(?<!\w)" + re.escape(p) + r"(?!\w)", testo, re.I) for p in parole)


def _documenti():
    radice = Path(__file__).resolve().parents[1]
    return tuple((radice / nome).read_text(encoding="utf-8") for nome in ("stato.md", "attese.md"))


def _righe(attese):
    colonne = None
    numero = 0
    for riga in map(str.strip, attese.splitlines()):
        if not riga.startswith("|"):
            if colonne and numero == 0:
                raise ValueError("Tabella delle attese incompleta")
            colonne = None
            continue
        celle = [c.strip() for c in re.split(r"(?<!\\)\|", riga.strip("|"))]
        if colonne is None:
            if celle[0] != "Cosa" or len(celle) < 2:
                raise ValueError("Intestazione delle attese da verificare")
            colonne, numero = len(celle), 0
            continue
        if len(celle) != colonne or not celle[0]:
            raise ValueError("Riga delle attese da verificare")
        if numero == 0 and not all(re.fullmatch(r":?-{3,}:?", c) for c in celle):
            raise ValueError("Separatore delle attese da verificare")
        if numero:
            yield riga
        numero += 1
    if colonne and numero == 0:
        raise ValueError("Tabella delle attese incompleta")


def raccogli(richieste, novita):
    """Estratti letterali pertinenti di Davide e dei resoconti, prima delle strategie."""
    stato, attese = _documenti()
    priorita = re.findall(r"^\*\*Priorità\*\*\s*·[ \t]*(.+)$", stato, re.M)
    if len(priorita) != 1 or not priorita[0].strip():
        raise ValueError("Priorità nello stato da verificare")
    fonti = {"P": priorita[0]}
    fonti.update({f"A{i:02}": r for i, r in enumerate(_righe(attese), 1)})
    if "A01" not in fonti:
        raise ValueError("Nessuna riga di attese riconosciuta")
    for prefisso, estratti in (("R", richieste), ("N", novita)):
        if not isinstance(estratti, list):
            raise ValueError("Esplicitare richieste e novità, anche se vuote")
        for i, testo in enumerate(estratti, 1):
            if not isinstance(testo, str) or not testo.strip():
                raise ValueError("Manca il testo originale")
            fonti[f"{prefisso}{i:02}"] = testo
    return fonti


def obiettivi(fonti):
    """Una voce per fonte. Se una richiesta cita più oggetti noti, distinguerli tutti."""
    voci = {}
    for chiave, testo in fonti.items():
        termini = [k for k, alias in TERMINI.items() if _contiene(testo, (k, *alias))] if chiave.startswith("R") else []
        if termini:
            for k in termini:
                voci[f"{chiave}.{k}"] = testo
        else:
            voci[chiave] = testo
    return voci


def _sha(testo):
    """Stesso SHA di Git per il contenuto del file."""
    dati = testo.encode("utf-8")
    return sha1(b"blob %d\0" % len(dati) + dati).hexdigest()


def _controlla(fonti, decisioni):
    if not isinstance(fonti, dict) or "P" not in fonti or not all(
            isinstance(k, str) and re.fullmatch(r"P|[ARN]\d{2,}", k) and isinstance(v, str) and v.strip()
            for k, v in fonti.items()):
        raise ValueError("Fonti del mandato mancanti o incomplete")
    if not isinstance(decisioni, dict):
        raise ValueError("Manca la revisione delle fonti")
    scarti = set(obiettivi(fonti)) ^ set(decisioni)
    if scarti:
        raise ValueError("Obiettivi da riconciliare: " + ", ".join(sorted(scarti)))
    for k, d in decisioni.items():
        if isinstance(d, list) and len(d) == 3 and d[0] in ORDINE and type(d[1]) is int and d[1] in (1, 2):
            if isinstance(d[2], str) and re.search("[a-zA-Z]{3}", d[2]):
                continue
        if (isinstance(d, list) and len(d) == 2 and d[0] in ("attesa", "verificato", "vincolo", "decisione")
                and isinstance(d[1], str) and len(set(re.findall(r"\w+", d[1].lower()))) >= 3
                and d[1].strip().lower() not in ("da verificare dopo", "non so ancora", "da fare dopo")):
            continue
        raise ValueError(f"{k}: indicare nome, casella e frase oppure stato e riscontro concreto")


def _obbligatorie(complete, attese, destinazioni):
    righe = {k: v for k, v in complete.items() if k.startswith("A")}
    if not CLASSIFICATE.search(attese):
        return set(righe)  # transizione: finché le righe non sono marcate, si decidono tutte
    if not isinstance(destinazioni, (list, tuple)) or not destinazioni or not all(
            isinstance(d, str) and re.fullmatch(r"\d{4}-\d\d-\d\d_(?:02|06|10|14|18|22)", d) for d in destinazioni):
        raise ValueError("Servono le destinazioni del piano per le righe obbligatorie")
    fasi = {TURNI[ORE.index(d[-2:])] for d in destinazioni}
    ultima = max(destinazioni)
    return {k for k, v in righe.items()
            if OGNI_GIRO.search(v) or any(f in fasi for f in OGNI_FASE.findall(v))
            or any(s <= ultima for s in SCADE.findall(v))}


def obbligatorie(fonti, destinazioni):
    """Righe delle attese da decidere per queste destinazioni: le marcate in scadenza, le ricorrenti
    e quelle di ogni giro. Prima della classificazione, tutte."""
    return _obbligatorie(fonti, _documenti()[1], destinazioni)


def assegna(fonti, decisioni, destinazioni=None):
    """Preparare prima dei testi. Rileggere le fonti locali anche alla creazione del piano.

    Priorità, richieste e novità richiedono sempre una decisione. Le righe delle attese sono
    obbligatorie finché attese.md non dichiara la classificazione delle scadenze; dopo, solo le
    marcate per le destinazioni del piano e quelle che il gestore collega a esiti o ordini.
    Nel piano restano le righe decise, con lo SHA di attese.md."""
    if not isinstance(fonti, dict) or not isinstance(decisioni, dict):
        raise ValueError("Fonti del mandato mancanti o incomplete")
    def estratti(prefisso):
        return [fonti[k] for k in sorted(fonti, key=lambda x: int(x[1:] or 0)) if k.startswith(prefisso)]
    complete = raccogli(estratti("R"), estratti("N"))
    if (set(fonti) - set(complete) or any(complete[k] != v for k, v in fonti.items())
            or any(k not in fonti for k in complete if not k.startswith("A"))):
        raise ValueError("Fonti cambiate, riesaminare stato e attese")
    attese = _documenti()[1]
    if not CLASSIFICATE.search(attese) and fonti != complete:
        raise ValueError("Fonti cambiate, riesaminare stato e attese")
    if CLASSIFICATE.search(attese):
        scelte = {k: v for k, v in complete.items() if not k.startswith("A") or k in decisioni}
        if destinazioni is not None:
            mancano = _obbligatorie(complete, attese, destinazioni) - set(decisioni)
            if mancano:
                raise ValueError("Righe delle attese obbligatorie senza decisione: " + ", ".join(sorted(mancano)))
    else:
        scelte = dict(complete)
    _controlla(scelte, decisioni)
    return deepcopy({"fonti": scelte, "decisioni": decisioni, "attese": _sha(attese)})


def verifica(piano, *, nuovo=False):
    """In ripresa si usano solo le fonti già congelate nel piano salvato.

    I piani salvati prima dell'alleggerimento, senza SHA delle attese, restano validi."""
    m = piano.get("mandato")
    if not isinstance(m, dict) or set(m) not in ({"fonti", "decisioni"}, {"fonti", "decisioni", "attese"}):
        raise ValueError("Mandato obbligatorio per i nuovi piani")
    if "attese" in m and (not isinstance(m["attese"], str) or not re.fullmatch("[0-9a-f]{40}", m["attese"])):
        raise ValueError("SHA delle attese non valido")
    if nuovo:
        if assegna(m["fonti"], m["decisioni"], destinazioni=piano.get("destinazioni")) != m:
            raise ValueError("Fonti cambiate, riesaminare stato e attese")
    else:
        _controlla(m["fonti"], m["decisioni"])
    for k, d in m["decisioni"].items():
        if len(d) == 2:
            continue
        nome, casella, frase = d
        if casella > len(piano["destinazioni"]):
            raise ValueError(f"{k}: casella fuori dal piano")
        testo = piano["dopo"][nome][casella - 1]
        if not _contiene(testo, (frase.strip(),)):
            raise ValueError(f"{k}: riscontro assente nella casella {casella} di {nome}")
        termine = k.partition(".")[2]
        if not termine:
            continue
        if not _contiene(frase, TERMINI[termine]):
            raise ValueError(f"{k}: manca il termine nella frase di {nome}")
        s = piano["strategie"][piano["destinazioni"][casella - 1]][nome]
        if termine in MINERALI and "rilievo" in s["attivita"]:
            materiali = s["rilievo"]["minerali"]
            if not any(_contiene(m, TERMINI[termine]) for m in materiali):
                raise ValueError(f"{k}: manca il materiale nel rilievo di {nome}")
