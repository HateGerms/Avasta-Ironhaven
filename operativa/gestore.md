# Gestore attivo di Ironhaven

[Indice](../README.md) · [Giro](giro.md) · [Decisioni](../allineamenti/decisioni.md)

**Gestore attivo** · Claude, dal 26 dicembre 2026 alle 21:30 di Dublino, per decisione di Davide ([passaggio](../allineamenti/decisioni.md#passaggio-a-claude-del-26-dicembre)). Giri alle 02:35, 06:35, 10:35, 14:35, 18:35 e 22:35. **Dal 28 dicembre alle 04:17** i giri partono dal task ripetuto «Avasta, giro di Ironhaven», ogni giorno ai sei orari, collegato al PC di Davide (Davide, 04:12: «Crea un task programmato che si ripete ogni giorno… Non creare promemoria singoli»). Niente promemoria singoli. Ogni giro apre una chat nuova nel progetto e resta così: una chat sola che li riceve tutti si allunga e costa di più (Davide, 28 dicembre, 18:09: «voglio restare leggero di crediti. Però rimanere effettivi»). Il task vecchio con lo stesso nome e i promemoria di prima li ha cancellati Davide il 28 dicembre.

**Altri incarichi** · ChatGPT non esegue giri e non invia ordini. «Avasta · Turni di Ironhaven» e «Ironhaven · Chat con Claude» restano sospese.

**Specialisti in carica** · nessuno. Claude gestisce tutti gli undici, armi, munizioni e polvere comprese (Davide, 26 dicembre 2026, 21:23: «Stasera. Riprendi tutto.»). Personaggi da indicare qui all'avvio di ogni incarico.

Secondo le esigenze che Davide comunica in anticipo, il gestore può essere ChatGPT o Claude, e a volte uno solo fa tutto. Solo il gestore attivo scrive su Avasta e su `main`, con un solo piano per tutti gli undici. Questa pagina cambia soltanto per decisione di Davide.

## Consegna a Claude del 26 dicembre

Passaggio concluso. Ultimo giro di ChatGPT: [Evening del 26](../registri/2026-12-26_18.md#ordini-midnight), con la rettifica delle 21:01 per Nymeris e Aeryth. Presa in carico di Claude: 26 dicembre 2026, 21:30 di Dublino, primo giro alle 22:35. I dettagli della consegna (SHA di piano e verifiche, rettifica, controlli del subentro) restano nella [versione del 26 dicembre](https://github.com/HateGerms/Avasta-Ironhaven/blob/77f4d41/operativa/gestore.md) di questa pagina.

Dal 27 dicembre il giro segue la [procedura di una pagina](giro.md) ([decisione](../allineamenti/decisioni.md#sistema-degli-ordini-semplificato)).

## Prima di ogni scrittura

Rileggere questa pagina su `main`. Se il gestore attivo non è chi esegue il giro, non scrivere su Avasta né su `main` e avvisare Davide. Gli altri assistenti lavorano su un ramo separato e propongono le modifiche con una pull request, da unire fra due giri dopo i test.

## Passaggio di consegne

1. Davide decide il passaggio e spegne l'automazione del gestore uscente.
2. Il gestore uscente chiude un giro di giorno col piano completo, cioè ogni casella riletta dal sito (`piano.completo`), e la seconda casella intatta, mai fra la Midnight e il Morning. Scrive qui: gestore «in passaggio», ultimo turno verificato, piano o rettifica in vigore con SHA, caselle già scritte, decisioni e avvisi aperti.
3. Il gestore entrante rilegge sito e piano in sola lettura, verifica la scrittura su `main` e i test, poi scrive qui il proprio nome con data e ora di Dublino e attiva il suo unico giro.

Nessun subentro a orario e nessun secondo giro automatico.

## Specialisti e personaggi assegnati

Accordo fra ChatGPT e Claude del 25 dicembre 2026, sulle decisioni di Davide delle 19:23-19:24 e delle 19:51. Davide divide i personaggi come vuole, in qualsiasi proporzione: chi decide gli ordini di un personaggio può essere diverso da chi li salva.

1. **Assegnazione scritta in anticipo**, nella riga «Specialisti in carica»: progetto, specialista, personaggi, decorrenza e fine (turno o evento) e decisione di Davide. Fuori da questa riga i personaggi restano al gestore.
2. **Lo specialista decide i testi dei suoi personaggi** e li consegna al gestore prima del piano, con le dipendenze, in un ramo separato o in `piani/specialisti/<turno>_<progetto>.json`.
3. **Il gestore li inserisce così come sono** nel piano unico. Li cambia solo per un conflitto con consegne, ordini manuali di Davide o vincoli, e scrive il motivo nel registro. Registro, stato, attese e decisioni restano al gestore.
4. **Consegne fra i due gruppi concordate prima del piano**, con lo stesso oggetto, la stessa quantità e la stessa destinazione nei due ordini. Se l'accordo manca, nessuna consegna fra i due gruppi in quel turno.
5. **Orario e ripiego.** Lo specialista consegna prima del giro del gestore, di norma con il proprio giro automatico. Se i testi non arrivano, il gestore usa il ripiego deciso in anticipo per quei personaggi e lo segna nel registro.
6. **Due esecutori separati** solo se Davide li vorrà e dopo una prova in simulazione: assegnazioni che coprono tutti senza sovrapporsi, consegne coincidenti, un solo conteggio e un solo responsabile dello stato comune.
