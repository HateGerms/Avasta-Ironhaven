# Giro di Ironhaven

[Gestore](gestore.md) · [Progetti](../allineamenti/progetti.md) · [Scorte e rese](../allineamenti/scorte.md) · [Stato](../stato.md) · [Attese](../attese.md) · [Decisioni](../allineamenti/decisioni.md)

Procedura di una pagina (Davide, 27 dicembre 2026). Se entra una riga, ne esce un'altra. Una regola nuova si aggiunge solo se lo stesso errore capita due volte.

**Quando.** Il giro si fa alle :35 dopo ogni turno (02, 06, 10, 14, 18, 22, ora di Dublino) e prende il nome della fase appena risolta. Prima `git pull`; se in [gestore](gestore.md) il gestore attivo non è chi fa il giro, non si scrive niente e si avvisa Davide. I giri partono dal task ripetuto «Avasta, giro di Ironhaven» ([gestore](gestore.md)); non si creano promemoria singoli. Per avviarne uno a mano, il testo è qui sotto, in «Avvio da un'altra chat».

**Sul sito.** Browser integrato sul PC di Davide, il cloud di riserva. Mai crediti, Store, Account, Chat, Discord, «Create image», creazione di personaggi; mai password. Ciò che spetta a Davide non va sul sito senza il suo sì.

## Passi

1. **Rileggere la situazione** prima di toccare il sito: [stato](../stato.md), ultimo registro, ultime [decisioni](../allineamenti/decisioni.md) di Davide, e le attese dovute con `python3 strumenti/piano.py scadenze <destinazioni>`. Ogni attesa dovuta va in un ordine, dentro un lavoro che produce.
2. **Leggere le undici schede** dalla pagina aperta, una volta, con le funzioni di [sito.js](../strumenti/sito.js): cronache del turno risolto, Gear completo, salute, posizione, zona, caselle. Salvarle con `gear.salva(turno, letture)` e passarle a `gear.controlla(letture, gear.carica(turno_prima))`: un errore vuol dire rileggere quella scheda. `gear.differenze` dice cosa è entrato e uscito dal Gear.
3. **Macchine nominate.** Dopo aver salvato le letture, `python3 strumenti/manutenzione.py --nomi <turno>` elenca le macchine che il narratore ha nominato nelle cronache, con le frasi. Tutte vanno in `citati` dell'evento del turno; una negazione o un oggetto col nome simile va in `scartati` col motivo. `manutenzione.py --evento` rifiuta l'evento se ne manca una. In cima alla [pagina di manutenzione](../allineamenti/manutenzione.md) ci sono le scadute, quelle che scadono domani e la proposta per Aron. **Aggiornare le tabelle.** In [progetti](../allineamenti/progetti.md) lo stato dei pezzi, in [scorte](../allineamenti/scorte.md) i numeri nuovi delle cronache e del rapporto di Kacia, e le rese quando una cronaca dà quanto ha prodotto un turno.
4. **Rileggere le regole, cercare i precedenti e scrivere gli ordini.** Prima il [nucleo delle regole](../fonti/04.md) per intero e, in [11](../fonti/11.md), le regole in breve e le sezioni D, E e G. Le [regole per situazione](../fonti/04-situazioni.md) solo per ciò che il turno contiene: viaggi, ospiti o estranei, veglie, una frase modello, una dote o un artefatto in un uso non abituale. Se un ordine ha una storia, prima si ripesca il precedente: come l'abbiamo fatto, con quali parole e cosa ha risposto il narratore (registri, letture salvate, archivio; per un artefatto che lavora le [frasi d'effetto](../fonti/06.md)). Poi gli ordini dalla tabella dei progetti: a ognuno il pezzo più grosso che può fare adesso, gli abitanti coi loro mestieri e un lavoro che fa risparmiare un turno a uno dei nostri. Prima di scrivere, quattro domande sull'insieme: c'è un lavoro piccolo su un turno intero? Un ordine fallito ripetuto? Si lavora in parallelo, a pezzi grossi? Le scorte per i progetti in arrivo ci sono e sono contate? Razze e strumenti, come il Light Glass, quando servono. A voce si conta solo ciò che è pronto da usare, una volta, quando è finito; mai ciò che va ancora lavorato ([regola generale](../allineamenti/decisioni.md#che-cosa-si-conta-i-materiali-pronti)).
5. **Controllare il formato** con `check.check(testi, turno=..., dove=..., gear=...)` e il Gear vero. Al Pre-dawn gli abitanti dormono: `dormono=["Arzazi", "Aron", "Lollino", "Fabbro"]`, Kacia sveglia per il rapporto a Nymeris.
6. **Salvare, scrivere, rileggere.** Testi in `piani/<turno risolto>.json` con `piano.nuovo` (più `in_breve`, le righe in italiano per Davide), commit, poi sul sito. Ogni casella si rilegge dal server e si spunta con `piano.segna`; il giro è fatto quando `piano.completo` è vero.
7. **Registrare** in un commit su `main`: registro corto, stato, attese, tabelle, letture. Senza questo passo il giro non è chiuso.
8. **Aggiornare la pagina per il telefono.** Nel piano la chiave `in_breve`, una riga in italiano per personaggio e per casella; poi `python3 strumenti/pagina.py`, che riscrive `docs/dati.json`: il file va su `main` col giro e la pagina «Atlas oggi» su GitHub si aggiorna da sola ([come](pagina.md)).

## Fasi particolari

- **Midnight.** Si scrive il Pre-dawn: una cosa breve e utile, poi il sonno; il felinide lavora e dorme al Morning. Nymeris sente il rapporto di Kacia e la manda a dormire. Baldrik e Varrik, prima di dormire, i [componenti](../strumenti/componenti.md) proposti da `componenti.py`. Il Morning si può scrivere già ora nella seconda casella, o al giro delle 02:35 coi numeri di Kacia.
- **Pre-dawn.** Registrare il rapporto di Kacia nelle scorte e i componenti con `componenti.py --evento`; scrivere o correggere il Morning.
- **Aron.** A ogni turno in cui è sveglio e ci sono macchine scadute, prima in casa e poi fuori casa, dove va da solo e senza scorta (Davide, 28 dicembre): fino a tre nomi per frase, con la parola «service», e alla fine dice a chi lo manda quali ha fatto. Niente domande sullo stato, niente parole di guasto o riparazione ([decisione](../allineamenti/decisioni.md#manutenzione-nominata-vale-come-controllata)). **Se non c'è niente di scaduto, né in casa né fuori, Aron non resta senza ordine**: con una delega riceve un lavoro vero per un progetto in corso, uno che costerebbe un turno a uno dei nostri ([mestieri](../allineamenti/decisioni.md#mestieri-degli-abitanti)), come la cinghia del mulino a sfere all'Evening del 28 dicembre. L'evento del diario si registra a ogni turno con `manutenzione.py --evento`; alla Midnight porta anche l'esito del rapporto.

## Registro corto

Un file `registri/<turno>.md`: per ciascuno l'ordine dato, cosa è successo in due righe, cosa cambia nel Gear, i numeri, e il segno (riuscito, in parte, no); una riga per abitante con cosa ha prodotto. Lo [stato](../stato.md) resta una pagina: posizioni, progetti, scorte, decisioni in attesa di Davide.

## A Davide

Un messaggio breve in italiano: chi fa cosa nel turno che viene, una riga a testa, e i numeri nuovi. Una domanda per volta, col consiglio, solo se serve una sua decisione.

## Avvio da un'altra chat

Testo da incollare in una chat del progetto per avviare un giro a mano (Davide, 28 dicembre):

> Claude — Giro di Avasta. Sei il gestore attivo di Ironhaven. Se il repo HateGerms/Avasta-Ironhaven non è nella sessione, aggiungilo e clonalo, poi git pull. Leggi in operativa/gestore.md le righe «Gestore attivo» e «Specialisti in carica» e segui operativa/giro.md per il turno appena risolto: lo dice l'ora di Dublino (02 Pre-dawn, 06 Morning, 10 Noon, 14 Afternoon, 18 Evening, 22 Midnight). Prima rileggi stato.md, attese.md, le ultime decisioni in allineamenti/decisioni.md e l'ultimo registro in registri/. Leggi le undici schede col browser integrato del mio PC con le funzioni di strumenti/sito.js (riserva: browser nel cloud), salva le letture, scrivi gli ordini del turno dopo (alla Midnight anche il Morning nella seconda casella), passali a check.py col Gear vero, rileggili dal server, poi registro corto, stato, commit su main e pagina «Atlas oggi» (operativa/pagina.md). Se trovi letture già salvate ma caselle vuote, riprendi da lì. Il Light Glass è nerfato. Alla fine un messaggio breve in italiano con chi fa cosa e i numeri nuovi.
