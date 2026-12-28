# Pagina «Ironhaven oggi»

[Giro](giro.md) · [Stato](../stato.md) · [Decisioni](../allineamenti/decisioni.md)

**Davide, 28 dicembre 2026, 02:02.** Una pagina da aprire dal telefono: le decisioni che aspettano lui, una ricerca su tutti gli zaini, gli ordini scritti, com'è andato l'ultimo turno, cosa c'è in programma, progetti, scorte e macchine in scadenza.

- **Come si rifà.** `python3 strumenti/pagina.py` scrive `pagina/index.html` e `pagina/arte/` (fuori dal repo) dai file del giro: ultimo piano, registro e letture del turno, `stato.md`, `attese.md`, progetti, scorte, segnalazioni e diario della manutenzione.
- **Quando.** Alla fine di ogni giro, dopo il commit, e dopo ogni correzione degli ordini fra un giro e l'altro: si rigenera e si pubblica come nuova versione dello stesso artefatto. L'indirizzo e l'identificativo stanno in [pagina.json](../allineamenti/pagina.json). Si manda solo `index.html`: i dipinti restano dove sono. Si rimandano (`arte/*.webp`) solo se cambiano o se la mappa non si vede.
- **Che cosa mostra.** In testa la mappa con le persone dove sono dopo l'ultimo turno: toccando un nome si apre la sua scheda, con l'ordine, gli ultimi esiti e lo zaino. Sotto, fra quanto arriva il turno e se il giro ha aggiornato la pagina; i sei turni da toccare, con gli ordini numerati (Davide può dire «togli la 4») e gli esiti; «Per Ratiba», coi messaggi da copiare e i casi mandati, aperti e risolti; gli obiettivi con i pezzi fatti, in lavorazione e da fare; il magazzino con una ricerca che guarda anche negli zaini; in fondo fermi, finiti, controlli e macchine.
- **Lo stile** è quello dell'Atlante di Davide (28 dicembre, 16:19): i suoi dipinti in `strumenti/arte`, notte blu, cornici di rame, lettere d'oro; brace per ciò che si lavora adesso, rosso per ciò che tocca a lui. Niente giallo pieno, niente disegni piatti. Aspetto in `strumenti/pagina.css`, tocchi in `strumenti/pagina.js`.
- **Che cosa mantiene chi fa il giro.**
  - Nel piano, la chiave `in_breve`: per ogni personaggio una riga in italiano per casella, la stessa del messaggio a Davide.
  - In [progetti](../allineamenti/progetti.md), ogni «Stato» comincia con un segno: ✅ fatto, 🔄 si lavora adesso, ⬜ da fare, ⏸️ o ⏹️ fermo. Un progetto chiuso porta «Progetto finito»; uno fermo la riga che comincia con `>`.
  - In [scorte](../allineamenti/scorte.md), la colonna «Gruppo»: Per costruire, Chimica, Viveri e casa, Armi e munizioni, Grezzo.
  - In [stato](../stato.md), «In attesa di Davide» con una voce per riga, e nelle scorte la frase «Stanno finendo …».
  - In [segnalazioni](../allineamenti/segnalazioni.md), il registro dei casi per Ratiba: «Testo» è il messaggio intero e comincia con «Hi»; quando Davide lo manda, in «Stato e data dell'invio» si scrive «inviato il …»; quando il caso è chiuso, «Chiusura e fonte» comincia con «Chiusa».
  - Un posto nuovo sulla mappa si aggiunge in `POSTI` e `LUOGHI` di `pagina.py`; chi è in un posto che la mappa non conosce compare scritto sotto, «Fuori dalla mappa».
  - `test_pagina.py` avvisa se manca un segno o un gruppo. Il resto la pagina lo prende da sola.
- La pagina è privata di Davide. Non la vede nessun altro finché lui non la condivide.
