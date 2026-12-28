"""Lettura delle schede (Davide, 27 dicembre 2026): una lettura sola dalla pagina aperta, salvata per
intero in letture/<turno>.json e confrontata col turno prima. Nessun accesso al gioco.

    python3 strumenti/gear.py sito                  # la riga che riattiva sito.js dalla memoria del browser
    python3 strumenti/gear.py sito --intero         # sito.js da incollare, quando la riga risponde «manca» o «diverso»
    python3 strumenti/gear.py impronte              # ciò che si passa a window.__compatta(...) nella pagina
    python3 strumenti/gear.py ricomponi TURNO FILE  # dalla lettura leggera alla lettura intera: controlla e salva

Dalla pagina arriva solo ciò che il workspace non ha già (Davide, 28 dicembre 2026): le cronache, e il Gear di chi
l'ha cambiato. Il resto si riprende dal turno prima e dai piani, e deve tornare con l'impronta presa nella pagina.
"""
import hashlib
import json
import re
import sys
from datetime import datetime, timedelta
from pathlib import Path

from check import ORDINE

RADICE = Path(__file__).resolve().parents[1]
CAMPI = {"nome", "salute", "luogo", "zona", "prima", "seconda", "voci", "scene"}


def pulisci(v):
    return [" ".join(s.split()) for s in v if " ".join(s.split())]


MESI = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")
FASI = {"02": "Pre-dawn", "06": "Morning", "10": "Noon", "14": "Afternoon", "18": "Evening", "22": "Midnight"}
TURNO = re.compile(r"\d{4}-\d\d-\d\d_(?:02|06|10|14|18|22)")


def etichetta(turno):
    """Come il sito chiama un turno: 2026-12-28_14 è «Dec 28, 2026 · Afternoon»."""
    anno, mese, giorno = map(int, turno[:10].split("-"))
    return f"{MESI[mese - 1]} {giorno}, {anno} · {FASI[turno[-2:]]}"


def _sciolta(scritta):
    m = re.match(r"\s*([A-Za-z]{3})[a-z]*\.?\s+0?(\d{1,2}),?\s+(\d{4})\s*\W+\s*(.+?)\s*$", scritta or "")
    return m and (m.group(1).lower(), int(m.group(2)), int(m.group(3)), re.sub(r"[^a-z]", "", m.group(4).lower()))


def stesso_turno(scritta, turno):
    """Vero se l'intestazione letta sul sito è quella del turno atteso."""
    return bool(scritta) and _sciolta(scritta) == _sciolta(etichetta(turno))


def controlla(letture, precedente=None, turno=None):
    """Errori che impediscono di usare la lettura; avvisi da guardare a mano. Con `turno`, il turno appena
    risolto, la lettura deve essere proprio la sua: una scheda ferma al turno prima o ancora in calcolo è un errore."""
    errori, avvisi = [], []
    if set(letture) != set(ORDINE):
        errori.append("Mancano personaggi: " + ", ".join(sorted(set(ORDINE) - set(letture))))
    senza = []
    for n in ORDINE:
        s = letture.get(n)
        if not isinstance(s, dict) or CAMPI - set(s):
            errori.append(f"{n}: lettura incompleta")
            continue
        if not s["nome"] or s["nome"].split()[0] != n:
            errori.append(f"{n}: scheda di un altro personaggio ({s['nome']})")
        if not s["voci"]:
            errori.append(f"{n}: Gear vuoto o non caricato")
        if not (s["salute"] or "").strip():
            errori.append(f"{n}: salute non letta")
        if s.get("inCalcolo"):
            errori.append(f"{n}: il turno è ancora in calcolo sul sito, aspettare e rileggere")
        if turno and not stesso_turno(s.get("turno"), turno):
            errori.append(f"{n}: la scheda mostra «{s.get('turno') or 'nessun turno'}», non «{etichetta(turno)}»")
        if turno and s.get("inCalcolo") is None:
            avvisi.append(f"{n}: stato del calcolo non letto dalla scheda")
        if turno and s.get("turno"):  # una scheda che mostra un turno ha la sua cronaca, con l'ordine che è girato
            testa = s.get("intestazione") or ""
            if not testa.strip():
                errori.append(f"{n}: manca l'intestazione della cronaca, con l'ordine girato")
            elif s["nome"] and s["nome"] not in testa:
                errori.append(f"{n}: l'intestazione della cronaca non è la sua")
            elif FRASE not in testa:
                avvisi.append(f"{n}: la cronaca non porta un ordine girato")
        if precedente and n in precedente:
            prima = len(precedente[n].get("voci") or [])
            if prima and len(s["voci"]) < prima / 2:
                errori.append(f"{n}: Gear sceso da {prima} a {len(s['voci'])} voci, rileggere la scheda")
        if not s["scene"]:
            senza.append(n)
    if len(senza) == len(ORDINE):
        errori.append("Nessuna cronaca per nessuno: il turno non è ancora stato calcolato, oppure la pagina non è la sua")
    else:
        avvisi += [f"{n}: nessuna scena del turno risolto" for n in senza]
    return errori, avvisi


def differenze(precedente, attuale):
    """Per ciascuno: voci entrate e uscite dal Gear rispetto al turno prima."""
    out = {}
    for n in ORDINE:
        a = set(pulisci((precedente.get(n) or {}).get("voci") or []))
        b = set(pulisci((attuale.get(n) or {}).get("voci") or []))
        if a != b:
            out[n] = {"entrate": sorted(b - a), "uscite": sorted(a - b)}
    return out


def salva(turno, letture):
    f = RADICE / "letture" / f"{turno}.json"
    f.parent.mkdir(exist_ok=True)
    f.write_text(json.dumps(letture, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return f


def carica(turno):
    f = RADICE / "letture" / f"{turno}.json"
    if not f.exists():
        return None
    d = json.loads(f.read_text(encoding="utf-8"))
    return d.get("schede", d)


def ultima(prima_di=None):
    """Il turno dell'ultima lettura salvata, se serve prima di un turno dato."""
    turni = sorted(f.stem for f in (RADICE / "letture").glob("*.json") if TURNO.fullmatch(f.stem) and (not prima_di or f.stem < prima_di))
    return turni[-1] if turni else None


def _unita(s):
    """Le unità UTF-16 di un testo, come le conta JavaScript."""
    for ch in s:
        o = ord(ch)
        if o > 0xFFFF:
            yield 0xD800 + ((o - 0x10000) >> 10)
            yield 0xDC00 + ((o - 0x10000) & 0x3FF)
        else:
            yield o


def hh(s):
    """Impronta di un testo, uguale a window.__hh di sito.js (unità UTF-16, moltiplicatore 31, 32 bit)."""
    h = 0
    for u in _unita(s):
        h = (h * 31 + u) & 0xFFFFFFFF
    return h


def hf(s):
    """Seconda impronta, fatta in un altro modo (FNV-1a sulle unità UTF-16), uguale a window.__hf di sito.js:
    due testi diversi che ingannano la prima non ingannano anche questa."""
    h = 2166136261
    for u in _unita(s):
        h = ((h ^ u) * 16777619) & 0xFFFFFFFF
    return h


def stessa(a, b):
    """Vero se due impronte dicono lo stesso testo. Quelle prese fino al 28 dicembre 2026 hanno due numeri
    (impronta e lunghezza), le nuove tre: si confronta ciò che hanno tutte e due, mai meno di due numeri."""
    if not isinstance(a, (list, tuple)) or not isinstance(b, (list, tuple)):
        return False
    n = min(len(a), len(b))
    return n >= 2 and list(a[:n]) == list(b[:n])


def impronte(letture, testi_prima=None):
    """Come window.__impronte: [voci, impronta in ordine, impronta ordinata, impronta della prima casella]."""
    out = {}
    for n, s in letture.items():
        hv = [hh(v) for v in pulisci(s.get("voci") or [])]
        prima = (testi_prima or {}).get(n, s.get("prima") or "")
        out[n] = [len(hv), hh(",".join(map(str, hv))), hh(",".join(map(str, sorted(hv)))), hh(prima or "")]
    return out


# --- la lettura leggera: dalla pagina arriva solo ciò che il workspace non ha già ---

FRASE = " with the instructions "
ORDINE_CAMPI = ("nome", "salute", "luogo", "zona", "prima", "seconda", "inCalcolo", "turno", "intestazione", "voci", "scene")


def impronta_testo(testo):
    """[impronta, lunghezza, seconda impronta] di un testo, come window.__imp nella pagina (lunghezza in unità
    UTF-16). None resta None. Due impronte si confrontano con stessa()."""
    return None if testo is None else [hh(testo), len(testo.encode("utf-16-le")) // 2, hf(testo)]


def taglia_intestazione(h):
    """L'intestazione di una cronaca in tre pezzi, come window.__testa: ciò che precede l'ordine, l'impronta
    dell'ordine girato, ciò che lo segue (l'età del turno, che cambia a ogni minuto)."""
    if not h:
        return None
    k = h.find(FRASE)
    if k < 0:
        return [h, None, ""]
    a, z = k + len(FRASE), h.rfind("\n\n")
    if z <= a:
        z = len(h)
    return [h[:a], impronta_testo(h[a:z]), h[z:]]


def base_per_la_pagina(turno_base=None):
    """Ciò che si passa a window.__compatta: per ognuno l'impronta del Gear già salvato, e di quale turno è."""
    turno_base = turno_base or ultima()
    letture = carica(turno_base) if turno_base else None
    if not letture:
        raise ValueError("Nessuna lettura salvata da cui partire: la prima volta si copia la lettura intera")
    return {"_base": turno_base, **{n: v[:3] for n, v in impronte({n: letture[n] for n in ORDINE if n in letture}).items()}}


# Il Gear cambiato esce a righe (Davide, 28 dicembre 2026, 21:54): la pagina tiene in memoria la lista che il
# workspace ha già, e di un Gear cambiato manda solo i posti tolti e le righe nuove. Se la memoria non c'è o non è
# quella, manda il Gear intero come prima; in ogni caso il Gear ricomposto deve tornare con l'impronta della pagina.

CHIAVE_GEAR = "claude_gear"


def _righe(voci):
    """Le impronte delle righe di un Gear, una per riga, come nella pagina (senza togliere niente)."""
    return [hh(" ".join(v.split())) for v in voci]


def _imp_righe(voci):
    hv = _righe(voci)
    return [len(hv), hh(",".join(map(str, hv))), hh(",".join(map(str, sorted(hv))))]


def righe_cambiate(prima, dopo):
    """Dal Gear di prima a quello di adesso: {"via": posti di prima tolti, "piu": [[posto di adesso, testo]]}.
    Lo stesso conto, passo per passo, di RIGHE in sito.js."""
    a, b = _righe(prima), _righe(dopo)
    n, m = len(a), len(b)
    T = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n - 1, -1, -1):
        for j in range(m - 1, -1, -1):
            T[i][j] = T[i + 1][j + 1] + 1 if a[i] == b[j] else max(T[i + 1][j], T[i][j + 1])
    via, piu, i, j = [], [], 0, 0
    while i < n and j < m:
        if a[i] == b[j]:
            i, j = i + 1, j + 1
        elif T[i + 1][j] >= T[i][j + 1]:
            via.append(i)
            i += 1
        else:
            piu.append(j)
            j += 1
    via += range(i, n)
    piu += range(j, m)
    return {"via": via, "piu": [[k, dopo[k]] for k in piu]}


def applica_righe(prima, righe):
    """Il Gear di adesso, da quello di prima e dalle righe cambiate. ValueError se le righe non stanno in piedi."""
    try:
        via, piu = righe["via"], righe["piu"]
        tolte, nuove = set(via), {k: t for k, t in piu}
        buone = (isinstance(via, list) and isinstance(piu, list) and len(tolte) == len(via) and len(nuove) == len(piu)
                 and all(type(k) is int and 0 <= k < len(prima) for k in via)
                 and all(type(k) is int and isinstance(t, str) for k, t in piu))
    except (TypeError, KeyError, ValueError):
        buone = False
    if not buone:
        raise ValueError("righe del Gear scritte male")
    tenute = [v for k, v in enumerate(prima) if k not in tolte]
    quante = len(tenute) + len(nuove)
    if any(not 0 <= k < quante for k in nuove):
        raise ValueError("righe del Gear fuori posto")
    resto = iter(tenute)
    return [nuove[k] if k in nuove else next(resto) for k in range(quante)]


def compatta(letture, base, memoria=None):
    """Lo stesso conto di window.__compatta, per le prove e per rifarlo a mano da una lettura intera. `memoria` fa
    la parte di ciò che la pagina tiene in localStorage (CHIAVE_GEAR): {nome: {"a": la lista che il workspace ha
    già, "b": l'ultima vista}}, e viene aggiornata. Senza memoria un Gear cambiato esce intero."""
    fuori, vista = {"_base": base.get("_base")}, {}
    ricordi = memoria if isinstance(memoria, dict) else {}
    for n in ORDINE:
        s = letture.get(n)
        if not isinstance(s, dict) or s.get("errore"):
            fuori[n] = {"nome": n, "errore": (s or {}).get("errore", "non letta")}
            if ricordi.get(n):
                vista[n] = ricordi[n]
            continue
        g, b = impronte({n: s})[n][:3], list((base.get(n) or [])[:3])
        fuori[n] = dict(nome=s["nome"], salute=s["salute"], luogo=s["luogo"], zona=s["zona"], inCalcolo=s.get("inCalcolo"),
                        turno=s.get("turno"), p=impronta_testo(s.get("prima")), s=impronta_testo(s.get("seconda")),
                        i=taglia_intestazione(s.get("intestazione")), g=g, scene=s["scene"])
        m = ricordi.get(n) if isinstance(ricordi.get(n), dict) else {}
        nota = next((x for x in (m.get("a"), m.get("b"))
                     if isinstance(x, list) and all(isinstance(r, str) for r in x) and len(b) == 3 and _imp_righe(x) == b), None)
        cambiato = g[:2] != b[:2]
        if cambiato and nota is not None:
            fuori[n]["righe"] = righe_cambiate(nota, s["voci"])
        elif cambiato:
            fuori[n]["voci"] = s["voci"]
        vista[n] = {"a": nota if nota is not None else (None if cambiato else s["voci"]), "b": s["voci"]}
    if isinstance(memoria, dict):
        memoria.clear()
        memoria.update(json.loads(json.dumps(vista)))
    return fuori


def testi_dei_piani(turno, giorni=3):
    """I testi degli ordini scritti nei piani degli ultimi giorni, ognuno con chi lo porta e per quale turno:
    [{testo, chi, turno, vecchio}], dove `vecchio` è il testo di prima di una correzione. Servono a riconoscere
    dall'impronta l'ordine appena girato e quelli nelle caselle, e a dire se sono al loro posto."""
    limite = (datetime.strptime(turno, "%Y-%m-%d_%H") - timedelta(days=giorni)).strftime("%Y-%m-%d_%H")
    trovati = []
    for f in sorted((RADICE / "piani").glob("*.json"), reverse=True):
        if not TURNO.fullmatch(f.stem) or f.stem < limite:
            continue
        p = json.loads(f.read_text(encoding="utf-8"))
        if not isinstance(p.get("testi"), dict):
            continue
        dest = p.get("destinazioni") or []
        for n, lista in p["testi"].items():
            if isinstance(lista, list):
                trovati += [dict(testo=t, chi=n, turno=dest[i] if i < len(dest) else None, vecchio=False) for i, t in enumerate(lista) if t]
        trovati += [dict(testo=t, chi=n, turno=None, vecchio=True) for c in p.get("correzioni") or [] for n, t in (c.get("prima") or {}).items() if t]
    return trovati


def ricomponi(c, base, testi, turno=None):
    """Dalla lettura leggera alla lettura intera. Rende (letture, guai, avvisi): con un guaio la lettura non si usa.
    Un avviso dice che un ordine non è al suo posto: di un altro personaggio, di un altro turno (anche le due
    caselle scambiate fra loro), di prima di una correzione, o fuori da ogni piano. Una voce può portare il testo
    intero in «prima», «seconda», «intestazione» o «voci»: vale quello, se torna con l'impronta presa nella pagina."""
    letture, guai, avvisi = {}, [], []
    testi = [dict(t) if isinstance(t, dict) else dict(testo=t[0], vecchio=t[1], chi=None, turno=None) for t in testi]
    for e in testi:
        e["imp"] = impronta_testo(e["testo"])
    piu = lambda ore: turno and (datetime.strptime(turno, "%Y-%m-%d_%H") + timedelta(hours=ore)).strftime("%Y-%m-%d_%H")

    def dal_piano(imp, n, che, campo, atteso):
        """Il testo che ha quell'impronta. `atteso`: il turno per cui quell'ordine deve essere stato scritto, cioè
        il turno appena risolto per l'ordine girato, quello dopo per la prima casella, il seguente per la seconda."""
        if imp is None:
            return None
        if imp[1] == 0:
            return ""
        uguali = [e for e in testi if stessa(e["imp"], imp)]
        if not uguali:
            guai.append(f"{n}: {che} non è in nessun piano ({imp[1]} caratteri). Aggiungere alla sua voce «{campo}» col testo di window.__R.{n}.{campo}")
            return None
        suoi = [e for e in uguali if not e["vecchio"] and e["chi"] in (None, n)]
        if [e for e in suoi if atteso is None or e["turno"] is None or e["turno"] == atteso]:
            pass
        elif suoi:
            avvisi.append(f"{n}: {che} è un suo ordine, ma scritto per {suoi[0]['turno']}, non per {atteso}")
        elif all(e["vecchio"] for e in uguali):
            avvisi.append(f"{n}: {che} è il testo di prima di una correzione, non quello del piano")
        else:
            avvisi.append(f"{n}: {che} è l'ordine scritto per {next(e['chi'] for e in uguali if not e['vecchio'])}")
        return uguali[0]["testo"]

    def a_mano(s, campo, imp, n, che):
        """Un testo intero messo nella voce: deve essere quello che la pagina ha misurato."""
        if imp is not None and not stessa(impronta_testo(s[campo]), imp):
            guai.append(f"{n}: {che} messa a mano non torna con l'impronta della pagina")
        elif s[campo]:
            avvisi.append(f"{n}: {che} non era in nessun piano, è stata copiata dalla pagina")
        return s[campo]

    for n in ORDINE:
        s = c.get(n)
        if not isinstance(s, dict) or s.get("errore"):
            guai.append(f"{n}: {(s or {}).get('errore', 'non letta')}. Rileggerla: window.__R.{n} = await window.__L('{n}')")
            continue
        di_prima = [v for v in ((base or {}).get(n) or {}).get("voci") or [] if v.split()]
        righe_rotte = False
        if "voci" in s:
            voci = s["voci"]
        elif "righe" in s:  # solo le righe cambiate: si applicano al Gear del turno prima
            try:
                voci = applica_righe(di_prima, s["righe"])
            except ValueError:
                voci, righe_rotte = di_prima, True
        else:
            voci = ((base or {}).get(n) or {}).get("voci") or []
        if righe_rotte or impronte({n: {"voci": voci}})[n][:3] != list(s.get("g") or []):
            guai.append(f"{n}: il Gear non torna con l'impronta della pagina. Aggiungere alla sua voce «voci» con window.__R.{n}.voci")
        if "intestazione" in s:
            intestazione = s["intestazione"]
            messa, presa = taglia_intestazione(intestazione), s.get("i")
            if presa and not (messa and messa[0] == presa[0] and messa[2] == presa[2] and (stessa(messa[1], presa[1]) if presa[1] else messa[1] is None)):
                guai.append(f"{n}: l'intestazione messa a mano non torna con quella misurata nella pagina")
            elif intestazione:
                avvisi.append(f"{n}: l'ordine girato sul sito non era in nessun piano, è stato copiato dalla pagina")
        elif not s.get("i"):
            intestazione = None
            if s.get("turno"):  # la scheda mostra un turno: la sua cronaca c'era, si è persa nel passaggio
                guai.append(f"{n}: manca l'intestazione della cronaca, con l'ordine girato. Rifare window.__compatta, oppure aggiungere alla sua voce «intestazione» col testo di window.__R.{n}.intestazione")
        else:
            testa, imp, coda = s["i"]
            if imp is None:
                avvisi.append(f"{n}: la cronaca non porta un ordine girato")
            ordine = dal_piano(imp, n, "l'ordine girato sul sito", "intestazione", turno) if imp is not None else ""
            intestazione = None if ordine is None else testa + ordine + coda
        letture[n] = dict(
            nome=s["nome"], salute=s["salute"], luogo=s["luogo"], zona=s["zona"],
            prima=a_mano(s, "prima", s.get("p"), n, "la prima casella") if "prima" in s else dal_piano(s.get("p"), n, "la prima casella", "prima", piu(4)),
            seconda=a_mano(s, "seconda", s.get("s"), n, "la seconda casella") if "seconda" in s else dal_piano(s.get("s"), n, "la seconda casella", "seconda", piu(8)),
            inCalcolo=s.get("inCalcolo"), turno=s.get("turno"), intestazione=intestazione, voci=voci, scene=s.get("scene") or [])
    return letture, guai, avvisi


# --- sito.js nella pagina: sta nella memoria del browser e si riattiva con una riga (Davide, 28 dicembre 2026) ---
# Il gioco non lascia scaricare file da fuori né eseguire un testo con eval, ma lascia tenere il programma in
# localStorage e rimetterlo nella pagina come <script>. Prima di riattivarlo si controlla che sia quello del repo.

CHIAVE_SITO = "claude_sito_js"
_SHA_JS = ("[...new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(t)))]"
           ".map(b => b.toString(16).padStart(2, '0')).join('')")
_FUNZIONI_JS = "['__L', '__scrivi', '__scrivi2', '__correggi', '__correggi2', '__server', '__leggiTutti', '__compatta', '__serverImpronte']"


def programma_del_sito():
    """sito.js senza le righe vuote e di solo commento: è il testo che va nella pagina. Togliere righe è sicuro
    solo se nessuna stringa e nessun commento va su più righe: una riga di una stringa che cominciasse con //
    sparirebbe. Perciò un accento grave spaiato in una riga, o un commento aperto con /*, fermano tutto."""
    testo = (RADICE / "strumenti" / "sito.js").read_text(encoding="utf-8")
    for k, r in enumerate(testo.splitlines(), 1):
        if r.count("`") % 2 or "/*" in r or "*/" in r:
            raise ValueError(f"sito.js, riga {k}: una stringa o un commento su più righe non si può mettere nella pagina così. Tenere ogni stringa su una riga sola e i commenti con //")
    return "\n".join(r.rstrip() for r in testo.splitlines() if r.strip() and not r.lstrip().startswith("//"))


def _in_memoria(programma):
    """Il testo tenuto in localStorage: ciò che rende toString() della funzione incollata, pronto a girare."""
    return "(function () {\n" + programma + "\n})();"


def impronta_del_sito():
    return hashlib.sha256(_in_memoria(programma_del_sito()).encode("utf-8")).hexdigest()


def riga_del_sito():
    """La riga corta da eseguire nella pagina: riattiva il programma dalla memoria del browser se è quello del repo.
    Prima toglie le funzioni rimaste da prima, così «pronto» vuol dire che sono quelle appena riattivate.
    «manca» o «diverso» vogliono sito_intero()."""
    return ("(async () => { const t = localStorage.getItem('" + CHIAVE_SITO + "'); if (!t) return 'manca'; "
            "const h = " + _SHA_JS + "; if (h !== '" + impronta_del_sito() + "') return 'diverso'; "
            "const f = " + _FUNZIONI_JS + "; for (const k of f) delete window[k]; "
            "const s = document.createElement('script'); s.textContent = t; document.head.appendChild(s); s.remove(); "
            "return f.every(k => typeof window[k] === 'function') ? 'pronto' : 'non caricato'; })()")


def sito_intero():
    """Il programma da incollare per intero: gira, e se la copia è uguale a quella del repo resta nella memoria
    del browser per i giri dopo. Un errore di copia si vede subito: risponde «copia diversa dal repo». I fine riga
    si contano tutti come \\n, comunque arrivino nella pagina."""
    return ("window.__sito = function () {\n" + programma_del_sito() + "\n};\n"
            "(async () => { const t = ('(' + window.__sito.toString() + ')();').replace(/\\r\\n?/g, '\\n'); const h = " + _SHA_JS + "; "
            "if (h !== '" + impronta_del_sito() + "') return 'copia diversa dal repo'; "
            "window.__sito(); localStorage.setItem('" + CHIAVE_SITO + "', t); "
            "return " + _FUNZIONI_JS + ".every(k => typeof window[k] === 'function') ? 'installato' : 'non caricato'; })()")


def _json(argomento):
    """Un file, oppure il JSON stesso; anche scritto due volte, come lo rende lo strumento del browser."""
    v = Path(argomento).read_text(encoding="utf-8") if not argomento.lstrip().startswith(("{", '"')) else argomento
    while isinstance(v, str):
        v = json.loads(v)
    return v


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["sito"]:
        print(sito_intero() if "--intero" in a else riga_del_sito())
    elif a[:1] == ["impronte"]:
        print(json.dumps(base_per_la_pagina(a[1] if len(a) > 1 else None), separators=(",", ":")))
    elif a[:1] == ["ricomponi"] and len(a) == 3:
        turno, c = a[1], _json(a[2])
        if not TURNO.fullmatch(turno):
            sys.exit(f"Turno non valido: {turno}")
        base = carica(c.get("_base")) if c.get("_base") else None
        letture, guai, avvisi = ricomponi(c, base, testi_dei_piani(turno), turno)
        errori, da_guardare = ([], []) if guai else controlla(letture, base, turno)
        if guai or errori:
            sys.exit("Lettura non salvata:\n- " + "\n- ".join(guai + errori))
        print(salva(turno, letture))
        for x in avvisi + da_guardare:
            print("avviso ·", x)
        cambi = differenze(base or {}, letture)
        for n, d in cambi.items():
            print(f"{n} · entrate: {'; '.join(d['entrate']) or '—'} · uscite: {'; '.join(d['uscite']) or '—'}")
        if not cambi:
            print("Gear: nessuna voce cambiata")
    else:
        print(__doc__)
