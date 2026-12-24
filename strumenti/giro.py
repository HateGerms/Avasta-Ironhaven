"""Confronta le caselle lette dal sito. Nessun accesso di rete o invio autonomo."""
from copy import deepcopy
from datetime import datetime, timedelta
import json
import re
from zoneinfo import ZoneInfo

import mandato as controllo_mandato
import scala
from strategie import valida
from gear import confronta, impronte, verifica_ripresa
from check import ORDINE, TURNI, MARGINE, check, espandi

DUBLINO = ZoneInfo("Europe/Dublin")
ORE = (2, 6, 10, 14, 18, 22)
FORMATO = "%Y-%m-%d_%H"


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
    for chiave in ("prima", "dopo"):
        _griglia(p[chiave])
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
            if precedente and precedente != t and not (_fase(p["turno"]) == "Pre-dawn" and i == 0):
                raise Conflitto(f"{nome} ha già un ordine diverso")


def crea(turno, prima, blocchi, dove, lettura, rilettura, *, mandato=None, riserva=None, riletti=None):
    """Un elemento di blocchi per casella dovuta. riserva è il piano della Midnight."""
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
            if prima_n and prima_n != t:
                # Solo il Morning della riserva confermata può essere rivisto dopo il Pre-dawn.
                if riserva is not None:
                    _verifica(riserva)
                if (not riserva or riserva["destinazioni"] != [turno, dest] or i != 0
                        or n not in riserva["verificati"] or riserva["dopo"][n][1] != prima_n
                        or riserva["prima"][n][1] != ""):
                    raise Conflitto(f"{n} casella {i+1}: ordine preesistente da preservare")
            dopo[n][i] = t
    p = dict(versione=4, scala=scala.rilettura(turno, riletti),
             mandato=deepcopy(mandato), strategie=revisioni, turno=turno, destinazioni=destinazioni, prima=deepcopy(prima),
             dopo=dopo, verificati=[], gear=impronte(gear))
    _verifica(p, nuovo=True)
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
    if not isinstance(sha_piano, str) or not re.fullmatch("[0-9a-f]{40}", sha_piano):
        raise ValueError("Occorre lo SHA del file del piano riletto su GitHub")
    return dict(turno=p["turno"], piano=sha_piano, verificati=list(p["verificati"]))


def ricarica(originale, sha_piano, stato, *, letture=None, solo_archivio=False):
    """stato=None solo se il file di avanzamento non è mai stato creato."""
    base = avanzamento(originale, sha_piano)
    if solo_archivio:
        if letture is not None or len(originale["destinazioni"]) != 2:
            raise ValueError("Solo consultazione della riserva della Midnight")
    else:
        if not isinstance(letture, (tuple, list)) or len(letture) != 2:
            raise ValueError("Per riprendere servono due letture Gear aggiornate")
        verifica_ripresa(originale, *letture)
        if originale["versione"] == 4:
            scala.verifica(originale, corrente=True)
    if base["verificati"]:
        raise Conflitto("Il piano iniziale deve avere verifiche vuote")
    if stato is None:
        stato = base
    if (not isinstance(stato, dict) or set(stato) != set(base)
            or stato["turno"] != base["turno"] or stato["piano"] != sha_piano):
        raise Conflitto("L’avanzamento si riferisce a un altro piano")
    copia = riprendi(originale, {**originale, "verificati": stato["verificati"]})
    if solo_archivio:
        copia["solo_archivio"] = True
    return copia


def prossima(p, nome, attuali, fase_sito, *, ora=None):
    """Restituisce (casella, testo), oppure None se le caselle dovute coincidono."""
    _verifica(p)
    if p.get("solo_archivio"):
        raise Conflitto("Il piano storico serve solo per il confronto con la riserva")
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
