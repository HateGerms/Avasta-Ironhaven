"""Confronto locale di due osservazioni indipendenti delle schede aperte."""
import hashlib
import json
import re
from check import ORDINE


def _voci(scheda, nome, turno):
    if not isinstance(scheda, dict) or scheda.get("turno") != turno or scheda.get("nome") != nome:
        raise ValueError(f"{nome}: scheda o fase non corrispondente")
    if scheda.get("completo") is not True:
        raise ValueError(f"{nome}: Gear non verificato per intero")
    voci = scheda.get("voci")
    if not isinstance(voci, list) or not voci and scheda.get("vuoto_esplicito") is not True:
        raise ValueError(f"{nome}: Gear assente o vuoto da verificare")
    valori = []
    for riga in voci:
        if not isinstance(riga, str):
            raise ValueError(f"{nome}: voce illeggibile")
        valore = " ".join(riga.split())
        if not valore or re.fullmatch(r"(loading|caricamento|show more|mostra altro|\.{3}|…)[ .…]*", valore, re.I):
            raise ValueError(f"{nome}: caricamento o sezione incompleta")
        valori.append(valore)
    return valori


def confronta(turno, lettura, rilettura):
    """Il chiamante raccoglie le due serie dal sito senza riutilizzare i dati."""
    if lettura is rilettura:
        raise ValueError("Manca una seconda lettura")
    for serie in (lettura, rilettura):
        if not isinstance(serie, dict) or set(serie) != set(ORDINE):
            raise ValueError("Servono due letture per tutti gli undici personaggi")
    risultato = {}
    for nome in ORDINE:
        if lettura[nome] is rilettura[nome]:
            raise ValueError(f"{nome}: manca una seconda lettura")
        a = _voci(lettura[nome], nome, turno)
        b = _voci(rilettura[nome], nome, turno)
        if a != b:
            raise ValueError(f"{nome}: Gear discordante, riaprire la scheda e verificare")
        risultato[nome] = b
    return risultato


def impronte(gear):
    """Conserva una firma di confronto per nome senza ricopiare l'inventario nel piano."""
    return {n: hashlib.sha256(json.dumps(gear[n], ensure_ascii=False,
            separators=(",", ":")).encode("utf-8")).hexdigest() for n in ORDINE}


def verifica_ripresa(piano, lettura, rilettura):
    attuale = impronte(confronta(piano["turno"], lettura, rilettura))
    cambiati = [n for n in ORDINE if piano.get("gear", {}).get(n) != attuale[n]]
    if cambiati:
        raise ValueError("Gear diverso dal piano, riesaminare prima di procedere: " + ", ".join(cambiati))
    return True
