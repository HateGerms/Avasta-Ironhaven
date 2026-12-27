"""Confronta le caselle lette dal sito. Nessun accesso di rete o invio autonomo."""
from copy import deepcopy
from datetime import datetime, timedelta
from hashlib import sha1, sha256
import json
import re
from zoneinfo import ZoneInfo

import mandato as controllo_mandato
import scala
import efficienza
from strategie import valida, verifica_critica, verifica_confronti, verifica_lavori
from gear import confronta, impronte, verifica_ripresa
from check import ORDINE, TURNI, MARGINE, check, espandi

DUBLINO = ZoneInfo("Europe/Dublin")
ORE = (2, 6, 10, 14, 18, 22)
FORMATO = "%Y-%m-%d_%H"
# Chiave del turno risolto a Dublino. I piani precedenti restano immutati.
CRITICA_DA = "2026-12-26_10"
RIESAME_DA = "2026-12-26_14"


class Conflitto(ValueError):
    """Preservare il contenuto sul sito e verificare la discordanza."""


def _uniche(coppie):
    oggetto = {}
    for k, v in coppie:
        if k in oggetto:
            raise ValueError(f"Chiave duplicata: {k}")
        oggetto[k] = v
    return oggetto


def leggi(testo):
    """Usare anche per leggere il JSON delle bozze prima di creare il piano."""
    return json.loads(testo, object_pairs_hook=_uniche)


def _origine(turno):
    data = datetime.strptime(turno, FORMATO).replace(tzinfo=DUBLINO)
    if data.strftime(FORMATO) != turno or data.hour not in ORE:
        raise ValueError("ID del turno non valido")
    return data


def obiettivi(turno):
    data = _origine(turno)
    return [(data + timedelta(hours=h)).strftime(FORMATO)
            for h in ((4, 8) if data.hour == 22 else (4,))]


def _fase(turno):
    return TURNI[ORE.index(_origine(turno).hour)]


def _aperto(turno, fase_sito, ora):
    inizio = _origine(turno)
    adesso = datetime.now(DUBLINO) if ora is None else ora
    if adesso.tzinfo is None:
        raise ValueError("Serve un orario con fuso")
    if turno != fase_sito or not inizio <= adesso < inizio + timedelta(hours=4):
        raise Conflitto("Il turno risolto o la finestra di scrittura sono cambiati")


def _coppia(valori):
    """None solo in seconda posizione indica un campo non esposto dal sito."""
    if (not isinstance(valori, list) or len(valori) != 2
            or not isinstance(valori[0], str)
            or (valori[1] is not None and not isinstance(valori[1], str))):
        raise ValueError("Prima casella obbligatoria. Seconda con testo o None se nascosta")


def _griglia(griglia):
    if not isinstance(griglia, dict) or set(griglia) != set(ORDINE):
        raise ValueError("Servono le letture di tutti gli undici personaggi")
    for valori in griglia.values():
        _coppia(valori)


def _caselle(p):
    """Solo le differenze esplicitamente autorizzate da una richiesta del mandato."""
    if "rettifica" not in p:
        return set()
    r = p["rettifica"]
    if (p["versione"] != 4 or not isinstance(r, dict)
            or not {"piano", "verifiche", "direttiva", "richiesta", "caselle"} <= r.keys()
            or set(r) - {"piano", "verifiche", "direttiva", "richiesta", "caselle", "precisazione"}
            or any(not isinstance(r[k], str) or not re.fullmatch("[0-9a-f]{40}", r[k])
                   for k in ("piano", "verifiche", "direttiva", "precisazione") if k in r)
            or not isinstance(r["richiesta"], str) or not re.fullmatch(r"R[0-9]{2,}", r["richiesta"])
            or r["richiesta"] not in p["mandato"]["fonti"]):
        raise Conflitto("Rettifica priva di richiesta o di riferimenti verificabili")
    limiti = r["caselle"]
    if not isinstance(limiti, dict) or not limiti or set(limiti) - set(ORDINE):
        raise Conflitto("Indicare i destinatari della rettifica")
    autorizzate = set()
    for n, numeri in limiti.items():
        if (not isinstance(numeri, list) or not numeri
                or any(type(i) is not int or not 1 <= i <= len(p["destinazioni"]) for i in numeri)
                or len(set(numeri)) != len(numeri)):
            raise Conflitto(f"{n}: caselle non ammesse per questa fase")
        autorizzate.update((n, i-1) for i in numeri)
    cambiate = {(n, i) for n in ORDINE for i in range(2)
                if p["prima"][n][i] != p["dopo"][n][i]}
    if cambiate != autorizzate or any(not p["prima"][n][i] for n, i in cambiate):
        raise Conflitto("Cambiare soltanto gli ordini presenti indicati da Davide")
    return autorizzate


def _documento(doc):
    """Risultato fetch_file da main. Verifica gli stessi byte anche per le conferme."""
    if not isinstance(doc, dict) or not isinstance(doc.get("content"), str):
        raise Conflitto("Manca un file della rettifica")
    dati = doc["content"].encode("utf-8")
    sha = sha1(b"blob %d\0" % len(dati) + dati).hexdigest()
    if doc.get("sha") != sha:
        raise Conflitto("SHA del file riletto non corrispondente")
    return leggi(doc["content"])


def _ereditate(base, precedente, proprie):
    """Un ordine conservato resta nostro solo se era stato scritto e confermato."""
    if precedente is None:
        return set()
    if precedente["turno"] == base["turno"]:
        return {(n, i) for n, i in proprie
                if base["prima"][n][i] == precedente["dopo"][n][i]}
    if precedente["destinazioni"] != [base["turno"], *base["destinazioni"]]:
        raise Conflitto("Cambio di fase fuori dal riesame della Midnight")
    return {(n, 0) for n in ORDINE if (n, 1) in proprie
            and base["prima"][n][0] == precedente["dopo"][n][1]}


class _LettureNotte(dict):
    """Prove successive al piano. Si serializzano soltanto nelle verifiche."""

    def __init__(self, p, vuote):
        super().__init__(p)
        self.vuote = deepcopy(vuote)


def _letture_notte(p, stato):
    if "seconde_vuote" not in stato:
        return {}
    v = stato["seconde_vuote"]
    if (p["versione"] != 4 or len(p["destinazioni"]) != 2 or "rettifica" in p
            or not isinstance(v, dict) or not v or set(v) - set(ORDINE)
            or any(p["prima"][n] != ["", None] or v[n] != [p["dopo"][n][0], ""] for n in v)):
        raise Conflitto("Prova della riserva vuota non coerente con la Midnight")
    return v


def registra_vuota(p, nome, attuali, fase_sito, *, ora=None):
    """Memorizza la seconda inizialmente nascosta, vista vuota dopo la prima."""
    azione = prossima(p, nome, attuali, fase_sito, ora=ora)
    if (not azione or azione[0] != 2 or p["prima"][nome] != ["", None]
            or attuali != [p["dopo"][nome][0], ""]):
        raise Conflitto("Prima non confermata o seconda non visibilmente vuota")
    vuote = deepcopy(p.vuote) if isinstance(p, _LettureNotte) else {}
    vuote[nome] = list(attuali)
    return _LettureNotte(deepcopy(p), vuote)


def _provenienza(p, precedenti):
    """Dal piano iniziale all'ultima rettifica. Mai acquisire un testo manuale."""
    if not isinstance(precedenti, (list, tuple)) or not precedenti:
        raise Conflitto("Servono piano precedente e conferme riletti da main")
    proprie = set()
    precedente = None
    for coppia in precedenti:
        if not isinstance(coppia, (tuple, list)) or len(coppia) != 2:
            raise Conflitto("Attesa una coppia piano e conferme")
        piano, verifiche = coppia
        base, stato = _documento(piano), _documento(verifiche)
        _verifica(base)
        notte = base["destinazioni"] == [p["turno"], *p["destinazioni"]]
        if (base["versione"] != 4 or base["verificati"] or base.get("solo_archivio")
                or (not notte and (base["turno"] != p["turno"] or base["gear"] != p["gear"]))
                or not isinstance(stato, dict) or stato.get("piano") != piano["sha"]
                or stato.get("turno") != base["turno"]
                or set(stato) - {"seconde_vuote"} != {"turno", "piano", "verificati"}):
            raise Conflitto("Piano, turno, Gear o conferme incompatibili")
        viste = _letture_notte(base, stato)
        riprendi(base, dict(base, verificati=stato["verificati"]))
        if precedente is None or base["turno"] != precedente["turno"]:
            if "rettifica" in base:
                raise Conflitto("Manca il piano iniziale")
            # Una seconda inizialmente nascosta non dimostra che fosse vuota.
            proprie = _ereditate(base, precedente, proprie) | {
                (n, i) for n in ORDINE for i in range(len(base["destinazioni"]))
                if base["prima"][n][i] == ""}
            proprie.update((n, 1) for n in viste)
        else:
            _collega(base, precedente, proprie, riferimenti)
            proprie = _ereditate(base, precedente, proprie)
        proprie = {(n, i) for n, i in proprie if n in stato["verificati"]}
        precedente = base
        riferimenti = (piano["sha"], verifiche["sha"])
    _collega(p, precedente, proprie, riferimenti)
    return _ereditate(p, precedente, proprie)


def _collega(p, precedente, proprie, riferimenti):
    r = p.get("rettifica")
    if (not r or precedente["turno"] != p["turno"]
            or (r["piano"], r["verifiche"]) != riferimenti):
        raise Conflitto("Rettifica non collegata all'ultima coppia riletta")
    for n, i in _caselle(p):
        if (n, i) not in proprie or p["prima"][n][i] != precedente["dopo"][n][i]:
            raise Conflitto(f"{n} casella {i+1}: provenienza incerta o intervento manuale")


class _RettificaRiletta(dict):
    """Il controllo di provenienza non si eredita deserializzando un JSON."""

    def __init__(self, p, sha, proprie):
        super().__init__(p)
        self.sha = sha
        self.proprie = frozenset(proprie)
        self.originale = deepcopy(dict(p, verificati=[]))


def _riserva_nostra(riserva, n):
    if "rettifica" in riserva:
        return (isinstance(riserva, _RettificaRiletta) and (n, 1) in riserva.proprie
                and dict(riserva, verificati=[], solo_archivio=True)
                == dict(riserva.originale, solo_archivio=True))
    if isinstance(riserva, _LettureNotte):
        viste = _letture_notte(riserva, {"seconde_vuote": riserva.vuote})
        if n in viste:
            return True
    return riserva["prima"][n][1] == ""


def _impronta_bozza(turno, prima, dopo, strategie, mandato, priorita=None, storico=None):
    # La squadra va rivalutata nel suo insieme anche se cambia un solo incarico.
    parti = [turno, prima, dopo, strategie, mandato]
    if priorita is not None:
        parti.extend([priorita, storico])
    dati = json.dumps(parti, sort_keys=True, ensure_ascii=False)
    return sha256(dati.encode("utf-8")).hexdigest()


def apri_revisione(turno, prima, blocchi, mandato):
    """Concludere la stesura prima di compilare confronti e sintesi. Nessun invio."""
    destinazioni = obiettivi(turno)
    _griglia(prima)
    if not isinstance(blocchi, list) or len(blocchi) != len(destinazioni):
        raise ValueError("Occorre una bozza per ogni destinazione")
    dopo, strategie = deepcopy(prima), {}
    for i, (dest, b) in enumerate(zip(destinazioni, blocchi)):
        if "critica" in b:
            raise ValueError(f"{dest}: aprire il riesame prima di scrivere la sintesi critica")
        testi = espandi(b["testi"])
        invariati = {n for n in ORDINE if testi[n] == prima[n][i]}
        strategie[dest] = valida(b, invariati=invariati)
        for n in ORDINE:
            dopo[n][i] = testi[n]
    verifica_lavori(destinazioni, prima, dopo, strategie, mandato)
    if efficienza.attiva(turno, any("priorita" in b for b in blocchi)):
        priorita = {d: b.get("priorita") for d, b in zip(destinazioni, blocchi)}
        storico = efficienza.precedenti(scala.RADICE, turno)
        r = efficienza.apri(destinazioni, prima, dopo, strategie, mandato, priorita, storico)
        r["storico"] = storico
        r["bozza"] = _impronta_bozza(turno, prima, dopo, strategie, mandato, priorita, storico)
        return r
    return dict(bozza=_impronta_bozza(turno, prima, dopo, strategie, mandato),
                confronti={dest: {n: dict(alternativa="", motivo="") for n in ORDINE}
                           for dest in destinazioni})


def _riesame_dovuto(turno, rettifica):
    # Il piano Noon è già immutabile. Un'eventuale nuova rettifica è distinta.
    return turno >= RIESAME_DA or (turno == CRITICA_DA and rettifica)


def _verifica(p, *, nuovo=False):
    if p.get("versione") not in (1, 2, 3, 4) or p["destinazioni"] != obiettivi(p["turno"]):
        raise ValueError("Piano o destinazioni non validi")
    if p["versione"] >= 2:
        revisioni = p.get("strategie")
        if (not isinstance(revisioni, dict) or set(revisioni) != set(p["destinazioni"])
                or any(not isinstance(s, dict) or set(s) != set(ORDINE) for s in revisioni.values())):
            raise ValueError("Revisione strategica incompleta nel piano")
    elif "strategie" in p:
        raise ValueError("Versione del piano non coerente con le strategie")
    riesame = _riesame_dovuto(p["turno"], "rettifica" in p) or "riesame" in p
    if p["turno"] >= CRITICA_DA or "critica" in p:
        verifica_critica(p.get("critica"), p["destinazioni"], riesame=riesame)
    for chiave in ("prima", "dopo"):
        _griglia(p[chiave])
    if riesame:
        r = p.get("riesame")
        esteso = efficienza.attiva(p["turno"], "rettifica" in p)
        campi = {"bozza", "confronti"}
        if esteso:
            campi.update(("storico", "obiezioni"))
        if not isinstance(r, dict) or set(r) != campi:
            raise ValueError("Riesame separato mancante, usare apri_revisione sulla bozza completa")
        priorita, storico = p.get("priorita"), r.get("storico")
        if esteso:
            if (not isinstance(priorita, dict) or priorita.keys() != p["strategie"].keys()
                    or not isinstance(storico, dict) or storico.keys() - set(ORDINE)
                    or any(not isinstance(t, str) for t in storico.values())):
                raise ValueError("Priorità e ripieghi precedenti richiesti per la revisione")
            if nuovo and storico != efficienza.precedenti(scala.RADICE, p["turno"]):
                raise ValueError("Rileggere i ripieghi precedenti e ripetere la revisione")
        if r["bozza"] != _impronta_bozza(p["turno"], p["prima"], p["dopo"], p["strategie"],
                                          p["mandato"], priorita, storico):
            raise ValueError("Bozza cambiata, ripetere il riesame degli undici")
        verifica_confronti(r["confronti"], p["destinazioni"], p["dopo"])
        verifica_lavori(p["destinazioni"], p["prima"], p["dopo"], p["strategie"], p["mandato"])
        if esteso:
            efficienza.verifica(p, storico)
    if p["versione"] >= 3:
        controllo_mandato.verifica(p, nuovo=nuovo)
    elif "mandato" in p:
        raise ValueError("Versione del piano non coerente con il mandato")
    if p["versione"] == 4:
        scala.verifica(p, corrente=nuovo)
    elif "scala" in p or nuovo:
        raise ValueError("Versione del piano non coerente con la scala")
    verificati = p["verificati"]
    if not isinstance(verificati, list) or len(set(verificati)) != len(verificati) or set(verificati) - set(ORDINE):
        raise ValueError("Elenco verifiche alterato")
    modificabili = _caselle(p)
    for nome in ORDINE:
        for i, t in enumerate(p["dopo"][nome]):
            if i >= len(p["destinazioni"]):
                if t != p["prima"][nome][i]:
                    raise Conflitto("La seconda casella va lasciata invariata di giorno")
                continue
            if i == 1 and p["prima"][nome][1] is None and p["prima"][nome][0] != "":
                raise Conflitto(f"{nome}: alla Midnight con prima presente leggere anche la seconda")
            if (not isinstance(t, str) or not re.fullmatch(r"[a-zA-Z0-9 .,'!?]{1,%d}" % MARGINE, t)
                    or not re.search("[a-zA-Z]", t) or t != t.strip() or "  " in t):
                raise ValueError(f"Testo non valido per {nome} nella casella {i+1}")
            precedente = p["prima"][nome][i]
            if (precedente and precedente != t and (nome, i) not in modificabili
                    and not (_fase(p["turno"]) == "Pre-dawn" and i == 0)):
                raise Conflitto(f"{nome} ha già un ordine diverso")


def crea(turno, prima, blocchi, dove, lettura, rilettura, *, mandato=None, riserva=None, riletti=None,
         rettifica=None, precedenti=None, riesame=None):
    """Riserva dopo il Pre-dawn oppure rettifica esplicita di un piano già verificato."""
    if (rettifica is None) != (precedenti is None) or (rettifica is not None and riserva is not None):
        raise Conflitto("Separare riesame della riserva e rettifica con provenienza")
    destinazioni = obiettivi(turno)
    _griglia(prima)
    gear = confronta(turno, lettura, rilettura)
    if not isinstance(blocchi, list) or len(blocchi) != len(destinazioni):
        raise ValueError("Numero di turni da compilare errato")
    dopo = deepcopy(prima)
    revisioni = {}
    for i, (dest, b) in enumerate(zip(destinazioni, blocchi)):
        espansi = espandi(b["testi"])
        invariati = {n for n, t in espansi.items() if prima[n][i] == t}
        try:
            revisioni[dest] = valida(b, invariati=invariati)
        except ValueError as ex:
            raise ValueError(f"{dest} da rivedere prima del piano. {ex}") from ex
        if not check(b["testi"], turno=_fase(dest), dove=dove, gear=gear,
                     sonno=b.get("sonno"), assenti=b.get("assenti"), dormono=b.get("dormono")):
            raise ValueError("Controllo fallito per " + dest)
        for n, t in espansi.items():
            prima_n = prima[n][i]
            if prima_n and prima_n != t and rettifica is None:
                # Solo il Morning della riserva confermata può essere rivisto dopo il Pre-dawn.
                if riserva is not None:
                    _verifica(riserva)
                if (not riserva or riserva["destinazioni"] != [turno, dest] or i != 0
                        or n not in riserva["verificati"] or riserva["dopo"][n][1] != prima_n
                        or not _riserva_nostra(riserva, n)):
                    raise Conflitto(f"{n} casella {i+1}: ordine preesistente da preservare")
            dopo[n][i] = t
    p = dict(versione=4, scala=scala.rilettura(turno, riletti),
             mandato=deepcopy(mandato), strategie=revisioni, turno=turno, destinazioni=destinazioni, prima=deepcopy(prima),
             dopo=dopo, verificati=[], gear=impronte(gear))
    if turno >= CRITICA_DA:
        p["critica"] = {dest: deepcopy(b.get("critica")) for dest, b in zip(destinazioni, blocchi)}
    if _riesame_dovuto(turno, rettifica is not None) or riesame is not None:
        p["riesame"] = deepcopy(riesame)
    if efficienza.attiva(turno, rettifica is not None):
        p["priorita"] = {d: deepcopy(b.get("priorita")) for d, b in zip(destinazioni, blocchi)}
    if rettifica is not None:
        p["rettifica"] = deepcopy(rettifica)
    _verifica(p, nuovo=True)
    if rettifica is not None:
        _provenienza(p, precedenti)
    return p


def riprendi(originale, salvato):
    """Solo le verifiche possono avanzare rispetto al primo commit del piano."""
    _verifica(originale)
    _verifica(salvato)
    if ({**salvato, "verificati": originale["verificati"]} != originale
            or not set(originale["verificati"]) <= set(salvato["verificati"])):
        raise Conflitto("Il piano è stato modificato o ha perso verifiche")
    return deepcopy(salvato)


def avanzamento(p, sha_piano):
    """Piccolo file di avanzamento associato alla versione immutabile del piano."""
    _verifica(p)
    if isinstance(p, _RettificaRiletta) and sha_piano != p.sha:
        raise Conflitto("Le verifiche vanno salvate sulla rettifica riletta")
    if not isinstance(sha_piano, str) or not re.fullmatch("[0-9a-f]{40}", sha_piano):
        raise ValueError("Occorre lo SHA del file del piano riletto su GitHub")
    stato = dict(turno=p["turno"], piano=sha_piano, verificati=list(p["verificati"]))
    if isinstance(p, _LettureNotte):
        stato["seconde_vuote"] = deepcopy(p.vuote)
        _letture_notte(p, stato)
    return stato


def ricarica(originale, sha_piano, stato, *, letture=None, solo_archivio=False,
             precedenti=None, riletto=None):
    """stato=None solo se il file di avanzamento non è mai stato creato."""
    base = avanzamento(originale, sha_piano)
    if "rettifica" in originale:
        if _documento(riletto) != originale or riletto["sha"] != sha_piano:
            raise Conflitto("Rettifica non identica al piano su main")
        proprie = _provenienza(originale, precedenti)
    elif precedenti is not None:
        raise Conflitto("Ricaricare la rettifica, non il piano iniziale")
    if solo_archivio:
        if letture is not None or len(originale["destinazioni"]) != 2:
            raise ValueError("Solo consultazione della riserva della Midnight")
    else:
        if not isinstance(letture, (tuple, list)) or len(letture) != 2:
            raise ValueError("Per riprendere servono due letture Gear aggiornate")
        verifica_ripresa(originale, *letture)
        if originale["versione"] == 4:
            scala.verifica(originale, corrente=True)
    if base["verificati"] or "seconde_vuote" in base:
        raise Conflitto("Il piano iniziale deve avere verifiche vuote")
    if stato is None:
        stato = base
    if (not isinstance(stato, dict) or set(stato) - {"seconde_vuote"} != set(base)
            or stato["turno"] != base["turno"] or stato["piano"] != sha_piano):
        raise Conflitto("L’avanzamento si riferisce a un altro piano")
    copia = riprendi(originale, {**originale, "verificati": stato["verificati"]})
    viste = _letture_notte(originale, stato)
    if viste:
        copia = _LettureNotte(copia, viste)
    if "rettifica" in originale:
        copia = _RettificaRiletta(copia, sha_piano, proprie)
    if solo_archivio:
        copia["solo_archivio"] = True
    return copia


def prossima(p, nome, attuali, fase_sito, *, ora=None):
    """Restituisce (casella, testo), oppure None se le caselle dovute coincidono."""
    _verifica(p)
    if p.get("solo_archivio"):
        raise Conflitto("Il piano storico serve solo per il confronto con la riserva")
    if "rettifica" in p or isinstance(p, _RettificaRiletta):
        if not isinstance(p, _RettificaRiletta) or dict(p, verificati=[]) != p.originale:
            raise Conflitto("Ricaricare la rettifica immutabile e le sue fonti prima di agire")
    _aperto(p["turno"], fase_sito, ora)
    if p["versione"] != 4:
        raise Conflitto("Il piano precedente alla verifica della scala è solo storico")
    scala.verifica(p, corrente=True)
    _coppia(attuali)
    if nome not in ORDINE:
        raise ValueError("Personaggio non autorizzato")
    azione = None
    for i, (attuale, prima, dopo) in enumerate(zip(attuali, p["prima"][nome], p["dopo"][nome])):
        if i == 1:
            if len(p["destinazioni"]) == 1:
                # Mai scrivere la seconda di giorno. Se entrambe le osservazioni
                # sono leggibili resta attivo il controllo di modifica esterna.
                if prima is not None and attuale is not None and attuale != prima:
                    raise Conflitto(f"{nome} casella 2: modifica esterna, non sovrascrivere")
                continue
            if attuale is None:
                # La riserva si può leggere solo dopo il vero ordine Pre-dawn.
                if attuali[0] == "" and azione and azione[0] == 1 and prima in ("", None):
                    continue
                raise Conflitto(f"{nome}: leggere la riserva Morning prima di proseguire")
            if prima is None and attuale == "" and nome not in p["verificati"]:
                # Ora è visibilmente vuota. Prima di aprirla va riletta la prima.
                if azione is None:
                    azione = (2, dopo)
                continue
        if attuale == dopo:
            continue
        if attuale != prima or nome in p["verificati"]:
            raise Conflitto(f"{nome} casella {i+1}: modifica esterna, non sovrascrivere")
        if azione is None:
            azione = (i+1, dopo)
    return azione


def conferma(p, nome, rilettura, fase_sito, *, ora=None):
    """Chiamare dopo aver riaperto le caselle sul sito. Restituisce una nuova copia."""
    if prossima(p, nome, rilettura, fase_sito, ora=ora) is not None:
        raise Conflitto(f"{nome}: salvataggio incompleto")
    aggiornato = deepcopy(p)
    aggiornato["verificati"] = [n for n in ORDINE if n == nome or n in p["verificati"]]
    return aggiornato


def concluso(p, riletture, fase_sito, *, ora=None):
    _griglia(riletture)
    for n in ORDINE:
        if prossima(p, n, riletture[n], fase_sito, ora=ora) is not None:
            return False
    return set(p["verificati"]) == set(ORDINE)
