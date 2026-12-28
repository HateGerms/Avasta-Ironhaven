# Pagina «Atlas oggi»

[Giro](giro.md) · [Stato](../stato.md) · [Decisioni](../allineamenti/decisioni.md#pagina-per-il-telefono)

**Davide, 28 dicembre 2026.** Un resoconto da aprire dal telefono: prima com'è andato l'ultimo turno, poi ciò che serve a rinfrescarsi la memoria (attese, scala tecnologica, macchine, segnalazioni per Ratiba). Sobria: niente immagini, poche funzioni. Si aggiorna a ogni turno senza essere rifatta, e sta su git perché la possano leggere e modificare sia Claude sia ChatGPT.

- **Com'è fatta.** In [`pagina/`](../pagina) ci sono due cose separate.
  - **La pagina fissa**: `index.html`, `pagina.css` (l'aspetto), `pagina.js` (dispone i dati e risponde ai tocchi). Cambia solo quando si cambia il disegno.
  - **I dati del turno**: `dati.json`. Cambia a ogni turno e non si scrive a mano: lo scrive `python3 strumenti/pagina.py` dai file del giro (registri, ultimo piano e letture, `stato.md`, `attese.md`, progetti, segnalazioni, diario della manutenzione).
- **A ogni giro** (passo 8) e dopo ogni correzione degli ordini fra un giro e l'altro: `python3 strumenti/pagina.py`, e `pagina/dati.json` va su `main` nel commit del giro o in uno suo subito dopo. Se i dati hanno un guasto il programma lo dice e non tocca il file: la pagina resta al turno prima e lo scrive in testa.
- **Dove la apre Davide.** Dall'artefatto ([indirizzo](../allineamenti/pagina.json)), che è una copia dei file di `pagina/`. A ogni giro vi si carica solo `dati.json`; gli altri file solo quando su git sono cambiati.
- **Che cosa mostra.** In testa fra quanto arriva il turno e se il giro ha aggiornato la pagina. Poi cinque parti.
  - **Turni**: i sei della giornata, ognuno col conto dei riusciti. Si apre sull'ultimo risolto: che cosa è andato storto («Da sapere») e, uno per uno, che cosa si era chiesto, il numero e il racconto. Il turno in arrivo mostra ciò che ci aspettiamo e gli ordini numerati (Davide può dire «togli la 4»).
  - **Attese**: per scadenza, che cosa ci si aspetta dal turno che arriva e che cosa è successo finora.
  - **Scala**: per ogni obiettivo i passi fatti, quelli in corso e quelli che mancano, col turno previsto; in fondo fermi, in coda e finiti.
  - **Macchine**: quelle non trovate, con la segnalazione per Ratiba; quelle da far nominare; quelle a posto.
  - **Ratiba**: i messaggi da copiare e i casi mandati, aperti e risolti.
- **Che cosa c'è in `dati.json`.** `turno` (l'ultimo risolto) e `prossimo` (con l'ora del turno e del giro); `persone` (salute e ordini, in italiano e in inglese); `turni` (i sei, con gli esiti: chiesto, numeri, racconto e la frase da sapere); `tocca` (le decisioni che aspettano Davide); `attese`; `scala` e `coda`; `macchine`; `ratiba`. I testi sono semplici: vale solo il `**grassetto**`.
- **Chi cambia il disegno** tocca solo `index.html`, `pagina.css` e `pagina.js`, e prende `dati.json` così com'è. `python3 strumenti/pagina.py --unica` scrive anche `pagina/unica.html`, un file solo da aprire per guardare il risultato. Se al disegno serve un dato in più, si aggiunge in `foglio()` di `strumenti/pagina.py`, non a mano nel file.
- **Che cosa mantiene chi fa il giro.** Sono le cose che scrive già; la pagina le legge da sola.
  - Nel piano, la chiave `in_breve`: per ogni personaggio una riga in italiano per casella, la stessa del messaggio a Davide.
  - Nel registro, per un esito in parte o non riuscito, la frase da sapere in `**grassetto**`: finisce in «Da sapere».
  - In [progetti](../allineamenti/progetti.md), ogni «Stato» comincia con un segno: ✅ fatto, 🔄 si lavora adesso, ⬜ da fare, ⏸️ o ⏹️ fermo. Il turno scritto nello stato («Evening del 28: …») è il «quando» del passo. Un progetto chiuso porta «Progetto finito»; uno fermo la riga che comincia con `>`.
  - In [attese](../attese.md), le righe con `[scade turno]`; ciò che ci si aspetta dal turno che arriva comincia col suo nome («Evening del 28: …»), ciò che viene prima è il «finora».
  - In [stato](../stato.md), «In attesa di Davide» con una voce per riga.
  - In [segnalazioni](../allineamenti/segnalazioni.md), il registro dei casi per Ratiba: «Testo» è il messaggio intero e comincia con «Hi»; quando Davide lo manda, in «Stato e data dell'invio» si scrive «inviato il …»; quando il caso è chiuso, «Chiusura e fonte» comincia con «Chiusa». La parola dopo il punto in «Primo turno.ID» è l'id della macchina in `beni.csv`: così la macchina non trovata mostra a che punto è la sua segnalazione.
  - `test_pagina.py` avvisa se manca un segno, e se `dati.json` non è quello dei file del giro.
- **La prova del 28 dicembre.** In cima alla pagina la riga «Prova: scegli» fa provare due forme (a schede, in colonna) e due aspetti (notte, pergamena). Quando Davide sceglie, la riga si toglie e resta una forma sola.
