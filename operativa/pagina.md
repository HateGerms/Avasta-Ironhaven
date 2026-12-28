# Pagina «Atlas oggi»

[Giro](giro.md) · [Stato](../stato.md) · [Decisioni](../allineamenti/decisioni.md#pagina-per-il-telefono)

**Davide, 28 dicembre 2026.** Un resoconto da aprire dal telefono: prima com'è andato l'ultimo turno, poi ciò che serve a rinfrescarsi la memoria (attese, scala tecnologica, macchine, segnalazioni per Ratiba). Sobria: niente immagini, poche funzioni. Lo stile è quello della prova di ChatGPT che Davide ha scelto il 28 dicembre alle 17:14: chiaro, testata blu notte, verde per ciò che è riuscito, ambra per ciò che è in corso; col telefono in modalità scura diventa scura da sola. Si aggiorna a ogni turno senza essere rifatta, e sta su git perché la possano leggere e modificare sia Claude sia ChatGPT.

- **Com'è fatta.** In [`docs/`](../docs) ci sono due cose separate.
  - **La pagina fissa**: `index.html`, `pagina.css` (l'aspetto), `pagina.js` (dispone i dati e risponde ai tocchi). Cambia solo quando si cambia il disegno.
  - **I dati del turno**: `dati.json`. Cambia a ogni turno e non si scrive a mano: lo scrive `python3 strumenti/pagina.py` dai file del giro (registri, ultimo piano e letture, `stato.md`, `attese.md`, progetti, segnalazioni, diario della manutenzione).
- **A ogni giro** (passo 8) e dopo ogni correzione degli ordini fra un giro e l'altro: `python3 strumenti/pagina.py`, e `docs/dati.json` va su `main` nel commit del giro o in uno suo subito dopo. Se i dati hanno un guasto il programma lo dice e non tocca il file: la pagina resta al turno prima e lo scrive in testa.
- **Dove la apre Davide.** Da <https://hategerms.github.io/Avasta-Ironhaven/>: è il sito che GitHub serve dal ramo `main` (Davide, 28 dicembre 17:33-17:49: la pagina sta su GitHub, non dentro Claude, e il repo è pubblico). L'`index.html` nella radice rimanda a `docs/`, dove sta la pagina; il file `.nojekyll` dice a GitHub di servire i file così come sono. Quando `docs/dati.json` arriva su `main`, il sito si aggiorna da solo entro un paio di minuti: chi fa il giro non carica niente altrove ([indirizzo](../allineamenti/pagina.json)).
- **Che cosa mostra.** In testa il turno che arriva e fra quanto; se il giro è in ritardo lo dice. Poi cinque parti in una colonna, con i dettagli che si aprono toccando.
  - **Esiti**: gli ultimi turni, dal più recente, ognuno col conto dei riusciti e la frase su ciò che è andato storto. Toccando un turno: per ciascuno la richiesta, l'esito e il numero.
  - **Attese**: che cosa ci aspettiamo dal turno che arriva, con gli ordini numerati (Davide può dire «togli la 4»); i turni successivi già in calendario; che cosa ci aspettavamo dai turni passati.
  - **Tecnologia**: la scala. Per ogni obiettivo i passi in corso, da fare e fatti, col turno; poi in pausa, in coda e raggiunti.
  - **Macchine**: quelle non trovate, con la segnalazione per Ratiba; quelle da far nominare; quelle a posto.
  - **Ratiba**: il messaggio da copiare e i casi mandati, aperti e risolti.
- **Che cosa c'è in `dati.json`.** `turno` (l'ultimo risolto) e `prossimo` (con l'ora del turno e del giro); `persone` (salute e ordini, in italiano e in inglese); `turni` (i sei, con gli esiti: richiesta, numeri, racconto e la frase da sapere); `tocca` (le decisioni che aspettano Davide); `attese`; `scala` e `coda`; `macchine`; `ratiba`. I testi sono semplici: vale solo il `**grassetto**`.
- **Chi cambia il disegno** tocca solo `index.html`, `pagina.css` e `pagina.js`, e prende `dati.json` così com'è. `python3 strumenti/pagina.py --unica` scrive anche `docs/unica.html`, un file solo da aprire per guardare il risultato. Se al disegno serve un dato in più, si aggiunge in `foglio()` di `strumenti/pagina.py`, non a mano nel file.
- **Che cosa mantiene chi fa il giro.** Sono le cose che scrive già; la pagina le legge da sola.
  - Nel piano, la chiave `in_breve`: per ogni personaggio una riga in italiano per casella, la stessa del messaggio a Davide. Al turno dopo diventa la «richiesta» accanto all'esito.
  - Nel registro, per un esito in parte o non riuscito, la frase da sapere in `**grassetto**`: è quella che la pagina mostra sotto il turno. Senza grassetto prende la prima frase che dice che cosa manca.
  - In [progetti](../allineamenti/progetti.md), ogni «Stato» comincia con un segno: ✅ fatto, 🔄 si lavora adesso, ⬜ da fare, ⏸️ o ⏹️ fermo. Il turno scritto nello stato («Evening del 28: …») è il «quando» del passo. Un progetto chiuso porta «Progetto finito»; uno fermo la riga che comincia con `>`.
  - In [attese](../attese.md), le righe con `[scade turno]`; ciò che ci si aspetta dal turno che arriva comincia col suo nome («Evening del 28: …»), ciò che viene prima è il «finora».
  - In [stato](../stato.md), «In attesa di Davide» con una voce per riga.
  - In [segnalazioni](../allineamenti/segnalazioni.md), il registro dei casi per Ratiba: «Testo» è il messaggio intero e comincia con «Hi»; quando Davide lo manda, in «Stato e data dell'invio» si scrive «inviato il …»; quando il caso è chiuso, «Chiusura e fonte» comincia con «Chiusa». La parola dopo il punto in «Primo turno.ID» è l'id della macchina in `beni.csv`: così la macchina non trovata mostra a che punto è la sua segnalazione.
  - `test_pagina.py` avvisa se manca un segno, e se `dati.json` non è quello dei file del giro.
