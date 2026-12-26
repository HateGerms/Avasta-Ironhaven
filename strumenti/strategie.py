"""Revisione del piano per casella. Le motivazioni rimangono nel piano privato."""
from copy import deepcopy
from pathlib import Path
import re

from check import NANI, ORDINE, espandi


def integra(voci, lezioni):
    """Le righe approvate integrano attività esistenti, senza sostituire i precedenti."""
    voci = dict(voci)
    viste = set()
    for riga in lezioni.splitlines():
        if not riga.startswith("|") or riga.startswith(("| Attività |", "| ---")):
            continue
        celle = [c.strip() for c in riga.strip("|").split("|")]
        if len(celle) != 4 or celle[0] not in voci or not all(celle):
            raise ValueError(f"Lezione incompleta o attività sconosciuta in {riga}")
        tipo, lezione, esito, approvazione = celle
        if not re.search(r"registri/\d{4}-\d\d-\d\d_(?:02|06|10|14|18|22)\.md", esito) or not re.search(
                r"\bDavide\b.*\d{4}-\d\d-\d\d", approvazione):
            raise ValueError("Occorrono il registro del riscontro e l'approvazione datata di Davide")
        chiave = (tipo, " ".join(lezione.casefold().split()))
        if chiave in viste:
            raise ValueError(f"Lezione duplicata per {tipo}")
        viste.add(chiave)
        voci[tipo] += f"\n{lezione} · {esito} · {approvazione}"
    return voci


def base():
    """Un'unica tabella per la consultazione e per i codici accettati."""
    testo = Path(__file__).with_name("strategie.md").read_text(encoding="utf-8")
    righe = testo.split("## Indice delle attività\n", 1)[-1].split("\n## ", 1)[0].splitlines()
    voci = {}
    for riga in righe:
        if not re.match(r"^\| [a-z]", riga):
            continue
        celle = [c.strip() for c in riga.strip("|").split("|")]
        if len(celle) != 3 or not all(celle) or celle[0] in voci:
            raise ValueError(f"Indice strategie incoerente in {riga}")
        voci[celle[0]] = " ".join(celle[1:])
    if not {"rilievo", "scavo", "produzione", "delega", "esplorazione", "tecnologia"} <= voci.keys():
        raise ValueError("Rileggere la tabella completa in strategie.md")
    return voci


def indice():
    lezioni = Path(__file__).resolve().parents[1] / "allineamenti" / "strategie.md"
    return integra(base(), lezioni.read_text(encoding="utf-8"))


def _nota(valore):
    return (isinstance(valore, str) and valore.strip().casefold() not in
            {"", "ok", "n/a", "fatto", "da fare", "verificato", "todo"}
            and any(c.isalpha() for c in valore))


def _lista(valore):
    return (isinstance(valore, list) and valore and all(_nota(v) for v in valore)
            and len({v.strip().casefold() for v in valore}) == len(valore))


CAMPI_CRITICA = ("squadra", "dipendenze", "deleghe", "ostacolo", "richiami", "alternativa", "esito")


def _generica(testo):
    return bool(re.fullmatch(r"(?:va bene|tutto ok|nessun (?:rilievo|problema)|nessuna alternativa|"
                             r"nessuna criticità|come sopra|da verificare|nessun cambiamento)(?: \w+){0,2}", testo))


def verifica_critica(critiche, destinazioni, *, riesame=False):
    """Controlla la documentazione della revisione. Il gestore valuta fatti e scelte."""
    if not isinstance(critiche, dict) or set(critiche) != set(destinazioni):
        raise ValueError("Revisione critica richiesta per ogni destinazione del piano")
    viste = set()
    for dest in destinazioni:
        note = critiche[dest]
        if not isinstance(note, dict) or set(note) != set(CAMPI_CRITICA):
            raise ValueError(f"{dest}: revisione critica incompleta. Servono " + ", ".join(CAMPI_CRITICA))
        normalizzate = []
        for campo in CAMPI_CRITICA:
            valore = note[campo]
            testo = " ".join(re.findall(r"\w+", valore.casefold())) if isinstance(valore, str) else ""
            if (not _nota(testo) or " " not in testo or testo == "n a"
                    or (riesame and _generica(testo))
                    or testo in {"tutto ok", "come sopra", "da verificare", "nessun problema"}):
                raise ValueError(f"{dest}: motivare la revisione critica nel campo {campo}")
            if testo in normalizzate:
                raise ValueError(f"{dest}: nota duplicata nella revisione critica per {campo}")
            normalizzate.append(testo)
        if tuple(normalizzate) in viste:
            raise ValueError(f"{dest}: valutare separatamente Pre-dawn e Morning nella revisione critica")
        viste.add(tuple(normalizzate))


def _parole(testo):
    return " ".join(re.findall(r"[^\W\d_]+", testo.casefold()))


def verifica_confronti(confronti, destinazioni, dopo):
    """Un confronto per persona anche per i testi comuni e le caselle da conservare."""
    if not isinstance(confronti, dict) or set(confronti) != set(destinazioni):
        raise ValueError("Riesame richiesto per ogni destinazione")
    precedenti = set()
    for i, dest in enumerate(destinazioni):
        gruppo = confronti[dest]
        if not isinstance(gruppo, dict) or set(gruppo) != set(ORDINE):
            raise ValueError(f"{dest}: servono i confronti degli undici")
        viste = set()
        for nome in ORDINE:
            r = gruppo[nome]
            if not isinstance(r, dict) or set(r) != {"alternativa", "motivo"}:
                raise ValueError(f"{dest} {nome}: indicare alternativa e motivo della scelta")
            for campo, valore in r.items():
                testo = _parole(valore) if isinstance(valore, str) else ""
                if not _nota(testo) or len(set(testo.split())) < 3 or _generica(testo):
                    raise ValueError(f"{dest} {nome}: precisare {campo} nel confronto")
            alternativa, motivo = _parole(r["alternativa"]), _parole(r["motivo"])
            if not isinstance(dopo[nome][i], str):
                raise ValueError(f"{dest} {nome}: manca il testo da confrontare")
            if alternativa in (motivo, _parole(dopo[nome][i])):
                raise ValueError(f"{dest} {nome}: descrivere una scelta diversa e il suo costo")
            coppia = tuple(re.sub(r"\b" + nome.casefold() + r"\b", "*", s) for s in (alternativa, motivo))
            if coppia in viste:
                raise ValueError(f"{dest} {nome}: confronto duplicato, valutare il contributo individuale")
            viste.add(coppia)
        if frozenset(viste) in precedenti:
            raise ValueError(f"{dest}: ripetere i confronti per la seconda destinazione")
        precedenti.add(frozenset(viste))


# Segnali circoscritti. Una faccenda accessoria o una delega non identificano
# il risultato personale. Evitare di classificare automaticamente i casi dubbi.
_RIORDINO = re.compile(r"\b(?:(?<!each )sort|tidy|organize|organise|reorder|rearrange|straighten|"
                       r"put away|set [^.!?]{1,60} apart|arrange [^.!?]{1,55} by (?:size|type|grade))\b")
_RIPIEGO = re.compile(r"\b(?:wait|stand by|do nothing|stay idle|pass the time|tidy up|sweep|"
                      r"(?:count|check) (?:the )?(?:stock|inventory)|clean (?:your |the )?(?:work)?bench|"
                      r"prepare (?:the |spare |hardwood |wooden |winding )*(?:reels|spools))\b")
_AZIONE = re.compile(r"\b(?:make|build|cut|shape|forge(?! terrace)|cast|produce|craft|weave|spin|draw|pull|"
                     r"finish|fill|pack into|assemble|connect|wire up|fit|install|mount|repair|restore|"
                     r"replace|wind|solder|insulate|test(?! (?:leads|cables|bench))|calibrate|prove|measure|"
                     r"extract|gather|mine|harvest|teach|translate|escort|guard|patrol|protect|treat|heal|"
                     r"sleep|rest(?! of)|travel|scout|hunt|deliver|sew|stitch|bake|brew|smelt|drive|train)\b")
_DELEGA = re.compile(r"\b(?:have|tell|ask|send|order) (?:kacia|aron|arzazi|fabbro|lollino)\b"
                     r"[^.!?]*?(?=[.!?]|$|\bwhile you\b|, then\b)")


def _gia_fatto(testo):
    # Inventario, vasca dello zinco, Afternoon 24. Non inferire che sia la vasca
    # della fonte. Un intervento nuovo deve avere un riscontro nel mandato.
    vasca = (re.search(r"\b(?:dry|empty|zinc) (?:trough|vat)\b", testo)
             and re.search(r"\b(?:seat|seating|reseat|level|reinforce|reinforcing)\b", testo)
             and re.search(r"\bsupports?\b", testo))
    ripetizione = re.search(r"\b(?:redo|repeat|rebuild|remake|reassemble|recheck|refit)\b"
                            r"[^.!?]{0,60}\b(?:already (?:finished|completed|installed|tested|reinforced)|"
                            r"previously completed)\b", testo)
    if vasca:
        return "sostegni della vasca"
    if ripetizione:
        return "lavoro già documentato"


def _problemi(testo, scheda, fonti):
    t = testo.casefold()
    fatto = _gia_fatto(t)
    if fatto:
        fonte = scheda.get("ripresa")
        estratto = fonti.get(fonte, "") if isinstance(fonte, str) and re.fullmatch(r"[NR]\d{2,}", fonte) else ""
        if not isinstance(estratto, str) or not estratto.strip() or (fatto == "sostegni della vasca" and not re.search(
                r"\b(?:vasca|vasche|trough|tank|vat|sostegn[oi]|supports?)\b", estratto, re.I)):
            yield f"{fatto}, indicare in ripresa il nuovo fatto N o la richiesta R pertinente"
    rami = re.split(r"\b(?:otherwise|or else|if not|failing that),?\s+", t)
    if len(rami) == 1 and "attesa" in scheda["attivita"]:
        # E17 può avere una formulazione diversa da «otherwise».
        frase = scheda.get("ripiego")
        if not _nota(frase):
            raise ValueError("Ripiego E17 mancante")
        frase = frase.casefold().strip()
        punto = t.rfind(frase)
        if punto < 1:
            raise ValueError("Ripiego E17 assente dopo la condizione")
        rami = [t[:punto], t[punto:]]
    for i, ramo in enumerate(rami):
        lavoro = _DELEGA.sub("", ramo)
        if _AZIONE.search(lavoro):
            continue
        if _RIORDINO.search(lavoro) or (i and _RIPIEGO.search(lavoro)):
            yield "ripiego senza risultato" if i else "solo riordino come lavoro principale"


def verifica_lavori(destinazioni, prima, dopo, strategie, mandato):
    """Controllare entrambi i rami dei nuovi testi. Mai bloccare una casella preservata."""
    if not isinstance(mandato, dict) or not isinstance(mandato.get("fonti"), dict):
        raise ValueError("Serve il mandato con le fonti per il riesame")
    errori = []
    for i, dest in enumerate(destinazioni):
        for nome in ORDINE:
            t = dopo[nome][i]
            if t == prima[nome][i]:
                continue
            for problema in _problemi(t, strategie[dest][nome], mandato["fonti"]):
                errori.append(f"{dest} {nome}: {problema}")
    if errori:
        raise ValueError("\n".join(errori))


def _obiettivi(nome, r):
    if (nome not in NANI or not isinstance(r, dict) or not _nota(r.get("luogo"))
            or not _lista(r.get("minerali")) or r.get("estrattore") not in ORDINE):
        raise ValueError(f"{nome} E15: indicare nano, luogo, lista prioritaria e addetto allo scavo successivo")


def prepara(strategie):
    """Prima dei testi, recupera tutte le indicazioni associate alle attività scelte."""
    if not isinstance(strategie, dict) or set(strategie) != set(ORDINE):
        raise ValueError("Serve una revisione per ciascuno degli undici, anche nei viaggi comuni")
    voci, riferimenti, luoghi = indice(), {}, {}
    for nome in ORDINE:
        s = strategie[nome]
        tipi = s.get("attivita") if isinstance(s, dict) else None
        if not _lista(tipi) or set(tipi) - voci.keys():
            raise ValueError(f"{nome}: scegliere le attività in strategie.md")
        if not _nota(s.get("scelta")) or not _nota(s.get("riscontro")):
            raise ValueError(f"{nome}: motivare la scelta e precisare quale risultato sblocca il seguito")
        riferimenti[nome] = {tipo: voci[tipo] for tipo in tipi}
        if "rilievo" in tipi or "rilievo" in s:
            if "rilievo" not in tipi:
                raise ValueError(f"{nome} E15: inserire rilievo fra le attività")
            r = s.get("rilievo")
            _obiettivi(nome, r)
            luogo = " ".join(r["luogo"].casefold().split())
            if luogo in luoghi and not _nota(r.get("separazione")):
                raise ValueError(f"E15: unire il rilievo di {nome} a quello di {luoghi[luogo]} "
                                 "oppure documentare perché i due rilievi sono incompatibili")
            luoghi[luogo] = nome
    return riferimenti


def _cerca(frase, testo, inizio=0):
    return re.compile(r"(?<!\w)" + re.escape(frase.strip()) + r"(?!\w)", re.I).search(testo, inizio)


def _verifica_rilievo(nome, r, testo):
    if not _cerca("structural intuition", testo) or not _cerca(r["luogo"], testo):
        raise ValueError(f"{nome} E15: mancano intuito strutturale o luogo del rilievo")
    if not re.search(r"\b(?:read|survey|prospect|search|locate|seek|look for|find|trace|scout)\b", testo, re.I):
        raise ValueError(f"{nome} E15: manca la ricerca dei filoni")
    pos = 0
    for materiale in r["minerali"]:
        trovato = _cerca(materiale, testo, pos)
        if not trovato:
            raise ValueError(f"{nome} E15: {materiale} assente o fuori priorità rispetto alla richiesta")
        pos = trovato.end()
    segni = []
    for frase in re.split(r"[.?!]", testo.lower()):
        if re.search(r"\b(no|not|never|without|avoid|skip)\b.{0,36}\b(chalk|mark\w*)\b", frase):
            continue
        azione = re.search(r"\b(mark(?:ing)?|label(?:ling|ing)?|draw(?:ing)?|chalking|write|writing)\b", frase)
        if azione and re.search(r"\bchalk(?:ing)?\b", frase):
            segni.append(frase[azione.start():])
    if not segni or (len(r["minerali"]) > 1 and not any(
            re.search(r"\b(each|every|both|distinct|separate|individual|different)\b", f) for f in segni)):
        raise ValueError(f"{nome} E15: distinguere ogni filone con un segno di gesso")


def _sembra_rilievo(testo):
    # Richiamo anche se il redattore dimentica il codice. Un segno già noto non basta.
    return bool(re.search(
        r"\b(?:prospect(?:ing)? for|read the (?:rock|stone)|survey|search for|look for|find|locate|seek)\b"
        r"[^.!?]{0,135}\b(?:veins?|seams?|deposits?|gold|platinum|mineral[s]?|ores?)\b", testo, re.I))


def valida(blocco, *, invariati=()):
    """Controlli osservabili sul testo finale. Restano da verificare senso e fatti."""
    testi = espandi(blocco["testi"])
    schede = blocco.get("strategie")
    prepara(schede)
    for nome, t in testi.items():
        s = schede[nome]
        tipi = s["attivita"]
        # Il controllo strategico non autorizza mai a ritoccare una casella già confermata.
        if nome in invariati:
            continue
        if "rilievo" in tipi:
            _verifica_rilievo(nome, s["rilievo"], t)
        elif _sembra_rilievo(t) and not _nota(s.get("contesto")):
            raise ValueError(f"{nome} E15: verificare se è un rilievo o motivare il diverso contesto")
        if "scavo" not in tipi and re.search(
                r"\b(dig|mine|excavate)\b[^.!?]*\b(veins?|seams?|chalk marks?|ore)\b", t, re.I
        ) and not _nota(s.get("contesto")):
            raise ValueError(f"{nome} E14: verificare se è uno scavo o motivare il diverso contesto")
        if "scavo" in tipi:
            if not _nota(s.get("fonte")) or not _nota(s.get("riferimento")) or not _cerca(s["riferimento"], t):
                raise ValueError(f"{nome} E14: occorrono fonte precedente e riferimento del filone nel testo")
        if set(tipi) & {"precisione", "misura", "tecnologia", "attesa"}:
            if not _nota(s.get("prova")) or not _cerca(s["prova"], t):
                raise ValueError(f"{nome}: indicare la frase della prova o del controllo presente nel testo")
        if "attesa" in tipi:
            if (not _nota(s.get("ripiego")) or not _cerca(s["ripiego"], t, _cerca(s["prova"], t).end())
                    or s["ripiego"].casefold().strip() == s["prova"].casefold().strip()):
                raise ValueError(f"{nome} E17: manca il lavoro alternativo se il pezzo non è pronto")
    return deepcopy(schede)
