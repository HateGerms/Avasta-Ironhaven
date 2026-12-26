# Avasta – Script di controllo, aggiunte del 19 dicembre (09f)

Scritte il 19 dicembre 2026 alle 07:05 (orologio). Valgono sopra `09c`, `09c2`, `09d` e `09e`: chi ricostruisce `check.py` da quei documenti applica anche questa modifica. Autotest dopo la modifica: **41 casi, OK**.

## Che cosa cambia e perché
- **"King Durin" non è più segnalato.** È il titolo di Durin (🗣 e 📜, festa del Pre-dawn del 19); l'orco King è morto il 15 dicembre e resta segnalato quando compare da solo. Prima ogni blocco con "King Durin" dava una riga REGOLA falsa.
- **Gundren passa da REGOLA a NOTA.** Davide ha deciso di lavorare con lui alla stazione di ricarica (🗣 17 dic, 16:11-16:12) e alla sua tuta (🗣 19 dic, 00:27-00:30). La nota ricorda che si nomina solo lì, che non ha blocchi suoi e che a lui non vanno pezzi alieni né disegni (`03`, `05`). Gli altri nomi della lista `PARTITI` restano REGOLA.

## Il codice (nella funzione `check`, al posto delle due righe del ciclo su `PARTITI`)
```
        for p in PARTITI:
            pat = r"\bKing\b(?! Durin)" if p == "King" else r"\b" + p + r"\b"  # "King Durin" e' il titolo di Durin, non l'orco King (19 dic)
            if not re.search(pat, t): continue
            if p == "Gundren": probs.append("NOTA: Gundren si nomina solo dove Davide ha deciso di lavorare con lui (stazione 17 dic, tuta 19 dic): niente blocchi suoi, niente pezzi alieni ne' disegni a lui (03, 05)")
            else: probs.append(f"REGOLA: {p} e' partito o da ignorare: niente deleghe ne' blocchi per lui (02d 24)")
```

## Caso nuovo dell'autotest (in `casi`, dopo quello di King)
```
        ({"Gromm": "With your great troll strength lift and hold for Gundren at his armor on the upper forge terrace."}, dict(turno="Noon"), "Gundren si nomina solo"),
```
