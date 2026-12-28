# Pagina «Ironhaven oggi»

[Giro](giro.md) · [Stato](../stato.md) · [Decisioni](../allineamenti/decisioni.md#pagina-per-il-telefono)

**Davide, 28 dicembre 2026.** Una pagina da aprire dal telefono, che si aggiorna a ogni turno senza essere rifatta, e che sta su git perché la possano leggere e modificare sia Claude sia ChatGPT.

- **Com'è fatta.** In [`pagina/`](../pagina) ci sono due cose separate.
  - **La pagina fissa**: `index.html`, `pagina.css` (l'aspetto), `pagina.js` (dispone i dati e risponde ai tocchi) e i dipinti in `arte/`. Cambia solo quando si cambia il disegno.
  - **I dati del turno**: `dati.json`. Cambia a ogni turno e non si scrive a mano: lo scrive `python3 strumenti/pagina.py` dai file del giro (ultimo registro, piano e letture, `stato.md`, `attese.md`, progetti, scorte, segnalazioni, diario della manutenzione).
- **A ogni giro** (passo 8) e dopo ogni correzione degli ordini fra un giro e l'altro: `python3 strumenti/pagina.py`, e `pagina/dati.json` va su `main` nel commit del giro o in uno suo subito dopo. Se i dati hanno un guasto il programma lo dice e non tocca il file: la pagina resta al turno prima e lo scrive in testa.
- **Dove la apre Davide.** Dall'artefatto «Ironhaven oggi» ([indirizzo](../allineamenti/pagina.json)), che è una copia dei file di `pagina/`. A ogni giro vi si carica solo `dati.json`; gli altri file solo quando su git sono cambiati. È privato di Davide finché lui non lo condivide.
- **Che cosa mostra.** In testa la mappa con le persone dove sono dopo l'ultimo turno: toccando un nome si apre la sua scheda, con l'ordine, gli ultimi esiti e lo zaino. Sotto, fra quanto arriva il turno e se il giro ha aggiornato la pagina; i sei turni da toccare, con gli ordini numerati (Davide può dire «togli la 4») e gli esiti; «Per Ratiba», coi messaggi da copiare e i casi mandati, aperti e risolti; gli obiettivi con i pezzi fatti, in lavorazione e da fare; il magazzino con una ricerca che guarda anche negli zaini; in fondo fermi, finiti, controlli e macchine.
- **Che cosa c'è in `dati.json`.** `turno` (l'ultimo risolto) e `prossimo` (con l'ora del turno e del giro); `luoghi` (nome e posto di ogni luogo sulla mappa, in percentuale del dipinto); `persone` (luogo, salute, ordini in italiano e in inglese, zaino); `turni` (i sei della giornata, con gli esiti di quelli passati); `tocca` (le decisioni che aspettano Davide); `ratiba`; `obiettivi`; `magazzino`; `resto`. I testi sono semplici: vale solo il `**grassetto**`.
- **Chi cambia il disegno** tocca solo `index.html`, `pagina.css`, `pagina.js` e `arte/`, e prende `dati.json` così com'è. `python3 strumenti/pagina.py --unica` scrive anche `pagina/unica.html`, un file solo da aprire per guardare il risultato. Se al disegno serve un dato in più, si aggiunge in `foglio()` di `strumenti/pagina.py`, non a mano nel file.
- **Lo stile** è quello dell'Atlante di Davide (28 dicembre, 16:19): i suoi dipinti, notte blu, cornici di rame, lettere d'oro; brace per ciò che si lavora adesso, rosso per ciò che tocca a lui. Niente giallo pieno, niente disegni piatti.
- **Che cosa mantiene chi fa il giro.**
  - Nel piano, la chiave `in_breve`: per ogni personaggio una riga in italiano per casella, la stessa del messaggio a Davide.
  - In [progetti](../allineamenti/progetti.md), ogni «Stato» comincia con un segno: ✅ fatto, 🔄 si lavora adesso, ⬜ da fare, ⏸️ o ⏹️ fermo. Un progetto chiuso porta «Progetto finito»; uno fermo la riga che comincia con `>`.
  - In [scorte](../allineamenti/scorte.md), la colonna «Gruppo»: Per costruire, Chimica, Viveri e casa, Armi e munizioni, Grezzo.
  - In [stato](../stato.md), «In attesa di Davide» con una voce per riga, e nelle scorte la frase «Stanno finendo …».
  - In [segnalazioni](../allineamenti/segnalazioni.md), il registro dei casi per Ratiba: «Testo» è il messaggio intero e comincia con «Hi»; quando Davide lo manda, in «Stato e data dell'invio» si scrive «inviato il …»; quando il caso è chiuso, «Chiusura e fonte» comincia con «Chiusa».
  - Un posto nuovo sulla mappa si aggiunge in `POSTI` e `LUOGHI` di `strumenti/pagina.py`; chi è in un posto che la mappa non conosce compare scritto sotto, «Fuori dalla mappa».
  - `test_pagina.py` avvisa se manca un segno o un gruppo, e se `dati.json` non è quello dei file del giro.
