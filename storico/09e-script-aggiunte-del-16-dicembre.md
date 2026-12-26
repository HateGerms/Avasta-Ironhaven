# Avasta – Script di controllo: aggiunte del 16 dicembre (09e)

Scritto il 16 dicembre 2026 alle 19:41 e aggiornato alle 20:52 (orologio); settima aggiunta il 17 dicembre alle 03:31. Il codice intero dello script sta in `09c` e `09c2` (al 15 dicembre) con le aggiunte di `09d`; qui ci sono, parola per parola da `check.py`, i cinque pezzi aggiunti il 16 dicembre. I primi quattro stanno dentro `check()`, nel ciclo sui blocchi, dopo la regola del Brak; il quinto è in quattro punti. Autotest dopo le aggiunte: OK, 39 casi.

## 1. Il Volt col suo nome intero (REGOLA; 🗣 14:25)
```python
        # 16 dic, 14:25 (Davide: la centrale aliena portatile ha un nome unico e corto, il Volt)
        if re.search(r"\bVolt\b", t) and not re.search(r"\bthe Volt, your portable alien power plant\b", t):
            probs.append("REGOLA: the Volt senza il suo nome intero: 'the Volt, your portable alien power plant' (02a, 16 dic 14:25)")
```

## 2. Roger nel blocco senza un traguardo con "until" (NOTA; lezione dell'Evening del 16)
```python
        # 16 dic, 19:03 (lezione dell'Evening): chi lavora con Roger ha un traguardo scritto con until
        if re.search(r"\bRoger\b", t) and not tn.startswith("pre") and not re.search(r"\buntil\b", low):
            nota += " | NOTA: Roger nel blocco senza un traguardo con 'until': il salto si ottiene con un traguardo che si vede (02a, 16 dic 19:03)"
```

## 3. Forma dell'ordine (NOTA "FORMA"; 🗣 19:12, tabella in `02a`, principio 6)
```python
        # 16 dic, 19:12 (Davide: sapere quale forma dell'ordine usare e quando, come per le doti di razza): 02a, 'forme dell'ordine'
        if not tn.startswith("pre"):
            _ORA = r"\buntil (dawn|noon|dusk|nightfall|four|the shift ends|the end of the shift)\b"
            for _f in fr:
                _fl = re.sub(_ORA, " ", _f.lower())
                if re.search(r"\buntil\b", _fl) and re.search(r"\b(kiln|dry|dries|dried|drying|cool|cools|cooled|cooling|cold|cure|cures|cured|curing|ferment\w*|tanned|tanning|soak\w*|hardens?|sets? hard)\b", _fl):
                    nota += " | NOTA: FORMA: 'until' su una cosa coi suoi tempi (cottura, asciugatura, getto, coltura, concia): meglio il controllo per primo, 'if it is ready ..., otherwise ...' (02a, forme dell'ordine)"
                    break
            if re.search(r"\bat least\b", low):
                nota += " | NOTA: FORMA: 'at least N' solo per un minimo vero; per il massimo 'as many as you can' (02a, forme dell'ordine)"
            if (re.search(r"\b((?<!proof )test|tests|prove|proves|teach|teaches|learn from|show \w+ how|switch (it )?on|start (it )?up|drives?(?! (belt|shaft|wheel|pulley|gear|chain|train)))\b", low)
                    and not re.search(r"\buntil\b", re.sub(_ORA, " ", low)) and not re.search(r"\bRoger\b", t)):
                nota += " | NOTA: FORMA: prova, lezione o prima accensione senza un traguardo: 'until [cio' che si vede]' (02a, forme dell'ordine)"
```

## 4. Disegni e libri nei blocchi con Roger
Nel ciclo `for pat, msg, tag in LINT:` la riga che salta la segnalazione su appunti e disegni quando nel blocco c'è Roger:
```python
            if tag == "notes" and re.search(r"\bRoger\b", t):
```

## 5. Impianti fissi (NOTA "IMPIANTO"; 🗣 20:33, `02a` principio 13)
Un artefatto lasciato montato in un impianto di casa non deve tornare nello zaino: la frase dell'artefatto dice "fixed in place", oppure nomina un impianto della lista. Se nel blocco c'è anche un artefatto usato e non fisso, la regola del ritorno scatta ancora.

Dopo la lista `RITORNO`:
```python
# 16 dic, 20:33 (Davide: "ti concedo si' di fare un override alle regole"; obiettivo 3 di 25; 02a 13, impianti fissi):
# un artefatto puo' restare montato in un impianto di casa che ha un nome suo, come le Repel Stones nel Brak. Nel blocco la frase
# dell'artefatto dice 'fixed in place', oppure nomina un impianto di questa lista (i nomi si aggiungono quando l'impianto esiste).
IMPIANTI = []
```
Nel controllo del ritorno nello zaino, dopo l'eccezione del Brak:
```python
        _impianto = False
        if m:
            _con = [_f for _f in fr if re.search(RITORNO, _f)]
            _fisso = lambda _f: bool(re.search(r"\bfixed in place\b", _f, re.I)) or any(_i.lower() in _f.lower() for _i in IMPIANTI)
            if _con and any(_fisso(_f) for _f in _con):
                _impianto = True
                if all(_fisso(_f) for _f in _con):
                    m = None      # 02a 13, impianti fissi: tutte le frasi con l'artefatto lo lasciano montato
```
Subito dopo `nota = ""`:
```python
        if _impianto:
            nota += " | NOTA: IMPIANTO: artefatto lasciato fisso (02a 13, 16 dic 20:33): l'impianto ha un nome suo nel blocco, lo monta uno dei nostri, e dopo il turno si guarda il resoconto e si segna in 13b e 12"
```
In `autotest()`, prima della riga finale (che ora conta `len(casi) + len(note) + 3`):
```python
    # 16 dic, 20:33: un artefatto lasciato fisso in un impianto non deve tornare nello zaino, e la nota IMPIANTO compare
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        check({"Julia": "With Varrik build a stone cold cell in the pantry of Zone D, walls of two brick courses packed with dry ash and a tight oak door. Set four of your Frozen Embers fixed in place in its iron wall cage, until frost covers the inner wall. Then hang the dried meat inside, as much as you can."}, turno="Noon")
    if "deve tornarci" in buf.getvalue() or "IMPIANTO" not in buf.getvalue():
        falliti += 1
        print("AUTOTEST FALLITO: l'impianto fisso scritto bene viene segnalato, o manca la nota\n" + buf.getvalue())
```
Sul rapporto fra Roger e i Ray Gun lo script non ha mai avuto controlli: per le due regole cadute alle 20:38 e alle 20:42 non è cambiato niente.

## Sesta aggiunta (16 dicembre, 22:45, al giro della Midnight)
`OGGETTI_GEAR` conosce anche i due libri nuovi: "Alien Phrase Handbook" e "Alien Cube Handbook". Così un blocco che ordina "your Alien Cube Handbook" a chi non ce l'ha sulla scheda viene segnalato. Copia di prima: `check-backup-2245-del-16.py`. Autotest: OK, 39 casi.
```python
OGGETTI_GEAR = [..., "Alien Language Handbook", "Alien Sound Handbook", "Alien Phrase Handbook", "Alien Cube Handbook"]
```
Due falsi allarmi visti nello stesso giro, lasciati come sono perché sono NOTE: la nota FORMA scatta su "until" vicino a "cold" anche quando "cold" è una parola da imparare; la regola GEAR prende "his own sounds" come "own" davanti al nome di un oggetto (basta una virgola fra le due cose).

## 7. Il ciondolo di Nyx (17 dicembre, 03:31; 🗣 03:12-03:25, la Mist Stone nelle veglie e nella marcia)
La Mist Stone di Nyx sta nel suo ciondolo (📜 "Mist Stone housed inside a fur-and-leather-insulated hinged steel chest locket with a thumb lever"): chiuderlo è il suo ritorno. Prima lo script dava due falsi allarmi su ogni veglia di Nyx: "deve tornarci" (cercava "pack") e "contenitore senza 'pack'" ("chest" di "chest locket" preso per una cassa). Copia di prima: `check-backup-0328-del-17.py`. Autotest con un caso nuovo: OK, 40 casi.
```python
        if m and m.group(0).startswith("Mist") and re.search(r"\blocket\b", t, re.I) and re.search(r"\bshut\b", t, re.I):
            m = None          # 17 dic, 03:28: la Mist Stone di Nyx sta nel suo ciondolo ("chest locket"): chiuderlo e' il ritorno (Davide, 03:12-03:25)
```
E nella regola del contenitore: `r"\b(chest(?! locket)|crate|shelf|sack|box)\b"`.
