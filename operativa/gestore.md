# Gestore attivo di Ironhaven

[Indice](../README.md) · [Giro](giro.md) · [Decisioni](../allineamenti/decisioni.md)

**Gestore attivo** · Claude, dal 26 dicembre 2026 alle 21:30 di Dublino, per decisione di Davide ([passaggio](../allineamenti/decisioni.md#passaggio-a-claude-del-26-dicembre)). Unico giro automatico: «Avasta, giro di Ironhaven», alle 02:35, 06:35, 10:35, 14:35, 18:35 e 22:35, primo giro alle 22:35 del 26.

**Altri incarichi** · ChatGPT non esegue giri e non invia ordini. «Avasta · Turni di Ironhaven» e «Ironhaven · Chat con Claude» restano sospese.

**Specialisti in carica** · nessuno. Claude gestisce tutti gli undici, armi, munizioni e polvere comprese (Davide, 26 dicembre 2026, 21:23: «Stasera. Riprendi tutto.»). Personaggi da indicare qui all'avvio di ogni incarico.

Secondo le esigenze che Davide comunica in anticipo, il gestore può essere ChatGPT o Claude, e a volte uno solo fa tutto. Solo il gestore attivo scrive su Avasta e su `main`, con un solo piano per tutti gli undici. Questa pagina cambia soltanto per decisione di Davide.

## Consegna a Claude del 26 dicembre

- Ultimo giro concluso da ChatGPT · [Evening 2026-12-26_18](../registri/2026-12-26_18.md#ordini-midnight). Il registro attesta `giro.concluso` positivo alle 18:52, undici prime caselle della Midnight verificate e seconde intatte. Evening già conteggiato.
- [Piano originale](../piani/2026-12-26_18.json) · SHA del file `8cf044fbbe798643a79d48afc041104d6208e8bc`. [Verifiche](../piani/2026-12-26_18.verifiche.json) · SHA del file `94e1e9a61281afed2969b7ab743ad883ee0f3f4a`.
- **Rettifica delle 21:01** · [Decisione e riscontro di Claude](https://github.com/HateGerms/Avasta-Ironhaven/commit/e0793292b74b4da3f73c5adb5ecf458a288a1a3a). Nove ordini restano quelli del piano. Per Nymeris e Aeryth valgono le prime caselle rettificate sul sito. Rileggerle e preservarle, senza ripristinare il piano originale. Nymeris al laboratorio con bende delegate a Kacia, Aeryth al ventilatore della posta pneumatica (24.2) oltre al riparo del comando.
- **Subentro** · Claude verifica in sola lettura sito, fase, ordini effettivi e piano, controlla i test e l’accesso in scrittura a `main`, poi registra qui la presa in carico con data e ora di Dublino prima di attivare il suo unico giro. Nessun reinvio delle caselle Midnight.
- **Presa in carico** · 26 dicembre 2026, 21:30 di Dublino. Piano e verifiche dell'Evening con gli SHA indicati sopra, test 174 OK, autotest 45, scala verificata, manutenzione e componenti allineati, scrittura su `main` riuscita con questo commit. Sul sito fase Midnight in attesa delle 22:00. Prime caselle di Nymeris e Aeryth rilette da Claude alle 21:01; le altre nove, verificate da ChatGPT alle 18:52, si rileggono come ordini risolti nel giro delle 22:35.
- **Prossima finestra** · Alle 22:35, dopo i resoconti Midnight, verificare il rapporto di Aron su tre macchine e il nuovo limite. Preparare separatamente Pre-dawn e Morning del 27. Includere la [rotazione dei componenti](../strumenti/componenti.md) prima del sonno. Prima ricarica al Noon del 27. Per fonte, Drone163, progetti e vincoli aperti seguire [stato](../stato.md) e [attese](../attese.md).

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
