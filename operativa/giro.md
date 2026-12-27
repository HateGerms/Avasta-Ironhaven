# Giro di Ironhaven

[Gestore](gestore.md) · [Progetti](../allineamenti/progetti.md) · [Scorte e rese](../allineamenti/scorte.md) · [Stato](../stato.md) · [Attese](../attese.md) · [Decisioni](../allineamenti/decisioni.md)

Procedura di una pagina (Davide, 27 dicembre 2026). Se entra una riga, ne esce un'altra. Una regola nuova si aggiunge solo se lo stesso errore capita due volte.

**Quando.** Il giro si fa alle :35 dopo ogni turno (02, 06, 10, 14, 18, 22, ora di Dublino) e prende il nome della fase appena risolta. Prima `git pull`; se in [gestore](gestore.md) il gestore attivo non è chi fa il giro, non si scrive niente e si avvisa Davide.

**Sul sito.** Browser integrato sul PC di Davide, il cloud di riserva. Mai crediti, Store, Account, Chat, Discord, «Create image», creazione di personaggi; mai password. Ciò che spetta a Davide non va sul sito senza il suo sì.

## Passi

1. **Leggere le undici schede** dalla pagina aperta, una volta, con le funzioni di [sito.js](../strumenti/sito.js): cronache del turno risolto, Gear completo, salute, posizione, zona, caselle. Salvarle con `gear.salva(turno, letture)` e passarle a `gear.controlla(letture, gear.carica(turno_prima))`: un errore vuol dire rileggere quella scheda. `gear.differenze` dice cosa è entrato e uscito dal Gear.
2. **Aggiornare le tabelle.** In [progetti](../allineamenti/progetti.md) lo stato dei pezzi, in [scorte](../allineamenti/scorte.md) i numeri nuovi delle cronache e del rapporto di Kacia, e le rese quando una cronaca dà quanto ha prodotto un turno.
3. **Cosa scade.** `python3 strumenti/piano.py scadenze <destinazioni>` elenca le righe delle attese dovute. Ognuna va in un ordine, dentro un lavoro che produce.
4. **Rileggere le regole e scrivere gli ordini.** Prima il [nucleo delle regole](../fonti/04.md) per intero e, in [11](../fonti/11.md), le regole in breve e le sezioni D, E e G. Le [regole per situazione](../fonti/04-situazioni.md) solo per ciò che il turno contiene: viaggi, ospiti o estranei, veglie, una frase modello, una dote o un artefatto in un uso non abituale. Poi gli ordini dalla tabella dei progetti: a ognuno il pezzo più grosso che può fare adesso, gli abitanti coi loro mestieri e un lavoro che fa risparmiare un turno a uno dei nostri. Prima di scrivere, quattro domande sull'insieme: c'è un lavoro piccolo su un turno intero? Un ordine fallito ripetuto? Si lavora in parallelo, a pezzi grossi? Le scorte per i progetti in arrivo ci sono e sono contate? Razze e strumenti, come il Light Glass, quando servono. Chi consegna un lotto dice a voce quanti pezzi porta.
5. **Controllare il formato** con `check.check(testi, turno=..., dove=..., gear=...)` e il Gear vero. Al Pre-dawn gli abitanti dormono: `dormono=["Arzazi", "Aron", "Lollino", "Fabbro"]`, Kacia sveglia per il rapporto a Nymeris.
6. **Salvare, scrivere, rileggere.** Testi in `piani/<turno risolto>.json` con `piano.nuovo`, commit, poi sul sito. Ogni casella si rilegge dal server e si spunta con `piano.segna`; il giro è fatto quando `piano.completo` è vero.
7. **Registrare** in un commit su `main`: registro corto, stato, attese, tabelle, letture.

## Fasi particolari

- **Midnight.** Si scrive il Pre-dawn: una cosa breve e utile, poi il sonno; il felinide lavora e dorme al Morning. Nymeris sente il rapporto di Kacia e la manda a dormire. Baldrik e Varrik, prima di dormire, i [componenti](../strumenti/componenti.md) proposti da `componenti.py`. Il Morning si può scrivere già ora nella seconda casella, o al giro delle 02:35 coi numeri di Kacia.
- **Pre-dawn.** Registrare il rapporto di Kacia nelle scorte e i componenti con `componenti.py --evento`; scrivere o correggere il Morning.
- **Evening e Midnight.** Ad Aron le macchine proposte in [manutenzione](../allineamenti/manutenzione.md); il rapporto si chiede per la Midnight e si registra con `manutenzione.py --evento`.
- **Stazione di ricarica.** Una carica ogni due giorni, alternando una cella di Baldrik e il Volt, coi nomi dei pezzi alieni; mai Ray Gun in carica nei testi.

## Registro corto

Un file `registri/<turno>.md`: per ciascuno l'ordine dato, cosa è successo in due righe, cosa cambia nel Gear, i numeri, e il segno (riuscito, in parte, no); una riga per abitante con cosa ha prodotto. Lo [stato](../stato.md) resta una pagina: posizioni, progetti, scorte, decisioni in attesa di Davide.

## A Davide

Un messaggio breve in italiano: chi fa cosa nel turno che viene, una riga a testa, e i numeri nuovi. Una domanda per volta, col consiglio, solo se serve una sua decisione.
