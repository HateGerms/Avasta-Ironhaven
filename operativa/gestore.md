# Gestore attivo di Ironhaven

[Indice](../README.md) · [Giro](giro.md) · [Decisioni](../allineamenti/decisioni.md)

**Gestore attivo** · ChatGPT, dal 24 dicembre 2026, per decisione di Davide. Unico giro automatico: «Avasta · Turni di Ironhaven».

**Altri assistenti** · Claude: revisione in sola lettura, giro automatico sospeso dal 24 dicembre 2026 alle 03:16 di Dublino.

**Specialisti in carica** · ChatGPT per armi, munizioni e polvere nera, compresa la raccolta dei materiali come il salnitro (Davide, 25 dicembre 2026, 19:40). Personaggi da indicare qui all'avvio di ogni incarico. Decorrenza dall'accordo fra ChatGPT e Claude.

Secondo le esigenze che Davide comunica in anticipo, il gestore può essere ChatGPT o Claude, e a volte uno solo fa tutto. Solo il gestore attivo scrive su Avasta e su `main`, salvo uno specialista nei limiti scritti qui sotto. Questa pagina cambia soltanto per decisione di Davide.

## Prima di ogni scrittura

Rileggere questa pagina su `main`. Se chi esegue il giro non è il gestore attivo né uno specialista in carica, non scrivere su Avasta né su `main` e avvisare Davide. Gli altri assistenti lavorano su un ramo separato e propongono le modifiche con una pull request, da unire fra due giri.

## Passaggio di consegne

1. Davide decide il passaggio e spegne l'automazione del gestore uscente.
2. Il gestore uscente chiude un giro di giorno con `giro.concluso` positivo e la seconda casella intatta, mai fra la Midnight e il Morning. Scrive qui: gestore «in passaggio», ultimo turno verificato, piano o rettifica in vigore con SHA, caselle già scritte, decisioni e avvisi aperti.
3. Il gestore entrante rilegge sito e piano in sola lettura, verifica la scrittura su `main` e i test, poi scrive qui il proprio nome con data e ora di Dublino e attiva il suo unico giro.

## Specialisti e personaggi assegnati

Proposta del 25 dicembre 2026, da concordare fra ChatGPT e Claude. Per un progetto Davide può incaricare uno specialista, con i personaggi che gli servono.

1. **Assegnazione scritta in anticipo**, nella riga «Specialisti in carica»: progetto, specialista, personaggi, decorrenza e fine (turno o evento) e decisione di Davide. Fuori da questa riga i personaggi restano al gestore.
2. **Ognuno scrive solo i suoi personaggi.** Lo specialista scrive le caselle dei personaggi assegnati e, su `main`, solo i file del suo progetto e i propri piani. Registro, stato, attese e decisioni restano al gestore.
3. **Ordine fisso nel giro.** Prima lo specialista, poi il gestore, con i giri automatici sfalsati di qualche minuto. Il gestore rilegge tutte le caselle e lascia invariate quelle dello specialista.
4. **Consegne fra i due gruppi concordate prima del giro**, con lo stesso oggetto, la stessa quantità e la stessa destinazione nei due ordini. Se l'accordo manca, nessuna consegna fra i due gruppi in quel turno.
5. **Limite attuale del codice.** `giro.crea` accetta solo piani con un testo per tutti gli undici. Finché non accetterà piani su una parte dei personaggi, lo specialista consegna al gestore i testi dei suoi personaggi in `piani/specialisti/<turno>_<progetto>.json` e li scrive il gestore, nello stesso piano.
