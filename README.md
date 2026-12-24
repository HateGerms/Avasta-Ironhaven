# Avasta · Ironhaven

Archivio privato della partita di Ironhaven nel mondo Atlas. Orari di Dublino.

## Partita

[Stato vivo](stato.md) · [Attese](attese.md) · [Registri dei turni](registri/) · [Schede di gioco](https://avasta-new-god.com/dashboard)

Le schede di gioco prevalgono sui resoconti. In caso di discordanza conservare entrambe le versioni e segnalare la verifica. Il registro più recente prevale sui riepiloghi. Il [primo registro in questo archivio](registri/2026-12-24_02.md) è quello del Pre-dawn del 24 dicembre 2026.

Ogni registro ha un nome univoco nella forma `registri/AAAA-MM-GG_HH.md`. Data e ora si riferiscono al turno raccontato. Pre-dawn corrisponde a 02, Morning a 06, Noon a 10, Afternoon a 14, Evening a 18 e Midnight a 22. L’ora del salvataggio non cambia il nome.

## Documenti di partenza

Le copie in [fonti](fonti/) conservano le direttive, la storia e i riferimenti precedenti al passaggio. I testi di vecchi ordini e gli orari delle vecchie automazioni sono documentazione storica. Le istruzioni successive di Davide hanno la precedenza.

| Materia | Documenti |
| --- | --- |
| Direttive | [00 · Istruzioni](fonti/00.md) · [01 · Preferenze](fonti/01.md) |
| Situazione al passaggio | [02 · Stato precedente](fonti/02.md) · [03 · Midnight del 23 e decisioni sul rientro](fonti/03.md) |
| Ordini | [04 · Controlli, modelli e doti](fonti/04.md) · [11 · Produzione e deleghe](fonti/11.md) |
| Ironhaven | [05 · Inventario e mappa](fonti/05.md) · [06 · Artefatti](fonti/06.md) · [07 · Scala tecnologica](fonti/07.md) |
| Squadra e missioni | [08 · Personaggi e alleati](fonti/08.md) · [09 · Attese e obiettivi](fonti/09.md) · [10 · Missione nella nave](fonti/10.md) |
| Controllo dei prompt | [12 · Versioni 09g e 09h](fonti/12.md) · [Script aggiornato](strumenti/check.py) |

## Storico delle prove con dati fittizi

La cartella `prove/` è esclusa dalla partita. Le prove del 24 dicembre 2026 riguardano il salvataggio e il recupero dei turni su GitHub.

| Scenario | Registro A | Registro B | Stato finale |
| --- | --- | --- | --- |
| Salvataggio completo | [A](prove/memoria-01/normale/registri/A.json) | [B](prove/memoria-01/normale/registri/B.json) | [Stato B](prove/memoria-01/normale/stato.json) |
| Interruzione dopo il registro A | [A](prove/memoria-01/interrotta/registri/A.json) | [B](prove/memoria-01/interrotta/registri/B.json) | [Stato B](prove/memoria-01/interrotta/stato.json) |

Due esecuzioni programmate in chat separate hanno salvato A e poi elaborato B. In entrambi i casi B ha conservato la parola di controllo di A e chiuso la relativa attesa. Nel secondo caso ha prima [ricostruito lo stato mancante dal registro A](https://github.com/HateGerms/Avasta-Ironhaven/commit/d220a12a10702123f2bc5c37e671c83e1d04a8f3).

La verifica separata dei turni già elaborati ha lasciato invariati tutti e sei i file. I due registri A sono rimasti intatti.
