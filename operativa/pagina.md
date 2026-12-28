# Pagina «Ironhaven oggi»

[Giro](giro.md) · [Stato](../stato.md) · [Decisioni](../allineamenti/decisioni.md)

**Davide, 28 dicembre 2026, 02:02.** Una pagina da aprire dal telefono: le decisioni che aspettano lui, una ricerca su tutti gli zaini, gli ordini scritti, com'è andato l'ultimo turno, cosa c'è in programma, progetti, scorte e macchine in scadenza.

- **Come si rifà.** `python3 strumenti/pagina.py` scrive `pagina/index.html` (fuori dal repo) dai file del giro: ultimo piano, registro e letture del turno, `stato.md`, `attese.md`, progetti, scorte e diario della manutenzione.
- **Quando.** Alla fine di ogni giro, dopo il commit, e dopo ogni correzione degli ordini fra un giro e l'altro: si rigenera e si pubblica come nuova versione dello stesso artefatto. L'indirizzo e l'identificativo stanno in [pagina.json](../allineamenti/pagina.json).
- **Che cosa mantiene chi fa il giro.** Nel piano, la chiave `in_breve`: per ogni personaggio una riga in italiano per casella, la stessa del messaggio a Davide. In `stato.md`, la sezione «In attesa di Davide», una voce per riga. Il resto la pagina lo prende da sola.
- La pagina è privata di Davide. Non la vede nessun altro finché lui non la condivide.
