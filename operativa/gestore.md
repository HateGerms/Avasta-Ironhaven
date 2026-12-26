# Gestore attivo di Ironhaven

[Indice](../README.md) · [Giro](giro.md) · [Decisioni](../allineamenti/decisioni.md)

**Gestore attivo** · ChatGPT, dal 24 dicembre 2026, per decisione di Davide. Unico giro automatico: «Avasta · Turni di Ironhaven».

**Altri assistenti** · Claude: revisione e unione delle pull request (Davide, 25 dicembre 2026, 20:10), giro automatico sospeso dal 24 dicembre 2026 alle 03:16 di Dublino.

**Specialisti in carica** · ChatGPT e Claude per armi, munizioni e polvere nera, compresa la raccolta dei materiali come il salnitro (ChatGPT: Davide, 25 dicembre 2026, 19:40; Claude: Davide, 26 dicembre 2026, 21:03-21:05). Il gestore attivo resta ChatGPT. Personaggi da indicare qui all'avvio di ogni incarico.

Secondo le esigenze che Davide comunica in anticipo, il gestore può essere ChatGPT o Claude, e a volte uno solo fa tutto. Solo il gestore attivo scrive su Avasta e su `main`, con un solo piano per tutti gli undici. Questa pagina cambia soltanto per decisione di Davide.

## Prima di ogni scrittura

Rileggere questa pagina su `main`. Se il gestore attivo non è chi esegue il giro, non scrivere su Avasta né su `main` e avvisare Davide. Gli altri assistenti lavorano su un ramo separato e propongono le modifiche con una pull request, da unire fra due giri dopo i test.

## Passaggio di consegne

1. Davide decide il passaggio e spegne l'automazione del gestore uscente.
2. Il gestore uscente chiude un giro di giorno con `giro.concluso` positivo e la seconda casella intatta, mai fra la Midnight e il Morning. Scrive qui: gestore «in passaggio», ultimo turno verificato, piano o rettifica in vigore con SHA, caselle già scritte, decisioni e avvisi aperti.
3. Il gestore entrante rilegge sito e piano in sola lettura, verifica la scrittura su `main` e i test, poi scrive qui il proprio nome con data e ora di Dublino e attiva il suo unico giro.

Nessun subentro a orario e nessun secondo giro automatico.

## Specialisti e personaggi assegnati

Accordo fra ChatGPT e Claude del 25 dicembre 2026, sulle decisioni di Davide delle 19:23-19:24 e delle 19:51. Davide divide i personaggi come vuole, in qualsiasi proporzione: chi decide gli ordini di un personaggio può essere diverso da chi li salva.

1. **Assegnazione scritta in anticipo**, nella riga «Specialisti in carica»: progetto, specialista, personaggi, decorrenza e fine (turno o evento) e decisione di Davide. Fuori da questa riga i personaggi restano al gestore.
2. **Lo specialista decide i testi dei suoi personaggi** e li consegna al gestore prima del piano, con le dipendenze, in un ramo separato o in `piani/specialisti/<turno>_<progetto>.json`.
3. **Il gestore li inserisce così come sono** nel piano unico. Li cambia solo per un conflitto con consegne, ordini manuali di Davide o vincoli, e scrive il motivo nel registro. Registro, stato, attese e decisioni restano al gestore.
4. **Consegne fra i due gruppi concordate prima del piano**, con lo stesso oggetto, la stessa quantità e la stessa destinazione nei due ordini. Se l'accordo manca, nessuna consegna fra i due gruppi in quel turno.
5. **Orario e ripiego.** Lo specialista consegna prima del giro del gestore, di norma con il proprio giro automatico. Se i testi non arrivano, il gestore usa il ripiego deciso in anticipo per quei personaggi e lo segna nel registro.
6. **Due esecutori separati** solo se Davide li vorrà e dopo una prova in simulazione: assegnazioni che coprono tutti senza sovrapporsi, consegne coincidenti, ripresa che preserva le modifiche manuali, un solo conteggio e un solo responsabile dello stato comune.
