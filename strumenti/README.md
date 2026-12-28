# Strumenti

[Giro](../operativa/giro.md) · [Archivio degli strumenti precedenti](../storico/strumenti-2026-12-27/)

Dal 27 dicembre 2026 restano cinque programmi e le funzioni per il sito (Davide, [sistema degli ordini semplificato](../allineamenti/decisioni.md#sistema-degli-ordini-semplificato)). Gli altri, con le loro regole, sono in archivio e non si usano nel giro.

| Programma | A che cosa serve |
|---|---|
| `check.py` | Controllo del formato degli ordini e delle regole del mondo: lunghezza, segni, tre ordini, Gear, viaggi, artefatti, munizioni, sonno, abitanti. `python3 strumenti/check.py` esegue l'autotest. |
| `gear.py` | Lettura delle schede: dalla lettura leggera della pagina alla lettura intera in `letture/` (`impronte`, `ricomponi`), controllo che sia il turno giusto e completa, differenze col turno prima. |
| `piano.py` | Testi degli ordini e righe in italiano in `piani/` (`nuovo`, `breve`, `correggi`), righe delle attese dovute divise fra da verificare, da ordinare e scadute (`scadenze`), spunta delle caselle con ciò che il server restituisce (`segna-tutti`), che cosa manca per chiudere (`manca`). |
| `manutenzione.py` | Macchine da tenere vive nel racconto: diario, macchine nominate nelle cronache (`--nomi`), scadenze a cinque giorni e proposta per Aron. Metodo in [manutenzione.md](manutenzione.md). |
| `sito.js` | Funzioni per la pagina del sito, riattivate dalla memoria del browser: leggere una scheda col Gear completo o tutte in background, darne la lettura leggera, scrivere o correggere le due caselle, rileggere le caselle dal server come testi o come impronte. |
| `componenti.py` | Rotazione dei componenti alieni prima del sonno; il Volt segue chi lo ha nel Gear. Metodo in [componenti.md](componenti.md). |

Prove: `python3 -m unittest discover -s strumenti -p 'test_*.py'`. **Prova generale**, dopo ogni modifica agli strumenti: `python3 strumenti/prova_giornata.py` copia il repo in una cartella temporanea e ci fa girare coi programmi veri sei turni di fila e poi avanti fino a passare il cambio del mese, con un sito finto e i casi storti (giro interrotto e ripreso, casella persa, caselle scambiate, scheda senza turno, ordine corretto, casella in più scritta a mano, server che non rilegge); dopo ogni turno rifà tutte le prove e i controlli. Non tocca il gioco né il repo. Da Python, dalla radice del repo: `import sys; sys.path.insert(0, 'strumenti')` prima di `import check, gear, piano`.

## Portare le letture dalla pagina ai file

Il browser non passa file al workspace: quello che si legge nella pagina arriva solo come risultato di uno strumento, e per salvarlo bisogna riscriverlo. Perciò dalla pagina esce solo ciò che il workspace non ha già (28 dicembre 2026): le cronache, e il Gear di chi l'ha cambiato. Il resto si riprende dal turno prima e dai piani, e deve tornare con l'impronta presa nella pagina. Un'impronta sono tre numeri: impronta, lunghezza e una seconda impronta fatta in un altro modo (`window.__imp` in `sito.js`, `gear.impronta_testo` in Python: stesso conto; fino al 28 dicembre erano due numeri, e `gear.stessa` le confronta tutte e due). La lettura salvata in `letture/` resta intera, com'era.

1. Aprire la scheda di un personaggio e solo dopo [riattivare `sito.js`](#mettere-sitojs-nella-pagina): dalla dashboard il primo clic ricarica la pagina e le funzioni si perdono. Nella pagina `window.__leggiTutti()`, poi aspettare `window.__Rfine` e guardare che `window.__Rerr` sia vuoto: legge una scheda alla volta, in background, così lo strumento non va in timeout.
2. Nel workspace `python3 strumenti/gear.py impronte`: stampa le impronte del Gear dell'ultima lettura salvata. Nella pagina `window.__compatta(<quel JSON>)`.
3. Il risultato in un file, poi `python3 strumenti/gear.py ricomponi <turno> <file>`: ricompone la lettura intera, la controlla, la salva e dice che cosa è entrato e uscito dal Gear.
4. Il programma non salva, e dice perché, se una scheda mostra un altro turno, non ne mostra nessuno o è ancora in calcolo (aspettare e rifare dal punto 1), se manca la salute, se non c'è nessuna cronaca, se a una scheda manca l'intestazione della cronaca (persa nel passaggio: rifare `window.__compatta`), se un ordine girato o una casella non sono in nessun piano, se un Gear non torna. Negli ultimi tre casi dice quale testo prendere dalla pagina (`window.__R.<Nome>.<campo>`) e in quale voce del file metterlo: col testo intero quella voce vale così com'è.
5. Un avviso dice che un ordine non è al suo posto: «è il testo di prima di una correzione», «è l'ordine scritto per» un altro, «scritto per» un altro turno (così si vedono anche due caselle scambiate fra loro: la prima vuole l'ordine del turno che arriva, la seconda quello dopo), copiato dalla pagina perché non era in nessun piano, oppure «la cronaca non porta un ordine girato». La lettura si salva lo stesso, perché dice ciò che il sito mostra; l'avviso si guarda subito e va nel registro.

**Se la lettura leggera non va**, si copia la lettura intera come fino al 28 dicembre: `JSON.stringify(window.__R)` a pezzi in un file, poi `gear.controlla(letture, precedente, turno)` e `gear.salva(turno, letture)`.

Provata sul sito il 28 dicembre verso le 19:10 di Dublino: 22 mila caratteri al posto di 60 mila, e la lettura ricomposta uguale a quella salvata dal giro dell'Evening.

## Rileggere gli ordini scritti

Dopo aver scritto le caselle: `window.__serverImpronte()` nella pagina, e il risultato a `python3 strumenti/piano.py segna-tutti piani/<turno risolto>.json '<risultato>'`. Le caselle si rileggono dal server, non dalla pagina aperta; si spunta solo ciò che torna uguale al piano, e il programma risponde «completo» oppure l'elenco di ciò che manca. «Completo» vuol dire due cose: ogni ordine è sul sito, riletto, e ogni ordine ha la sua riga in italiano scritta per quel testo. Al giro del Pre-dawn, per rileggere il Morning scritto alla Midnight, si aggiunge `--dopo <turno del Pre-dawn>`.

- **Ciò che il server smentisce non resta spuntato.** Una casella che il server dà vuota o diversa perde la spunta, anche se la si rilegge da sola con `piano.py segna`. Da un piano del 28 dicembre sera in poi una spunta vale solo con l'impronta del testo riletto: senza, la casella torna da rileggere. I piani di prima restano com'erano.
- **Ciò che resta aperto resta scritto nel piano**, in `aperti`, finché una rilettura non lo trova a posto: un personaggio che il server non ha riletto (`window.__serverImpronte()` dà `null` per lui dopo due tentativi, e non vuol dire «casella vuota»), un testo sul sito dove il piano non ne ha, una casella in più. Se la casella in più è voluta, perché Davide ha scritto a mano l'ordine di un turno seguente, si rilegge con `--in-piu <Nome>`: vale per quel testo.
- **Un ordine si cambia con `piano.py correggi <piano> <Nome> <casella> <file col testo> "perché" "riga in italiano"`**: il testo di prima resta in `correzioni`, la casella torna da rileggere, la riga in italiano è quella nuova. Le righe si mettono o si cambiano anche con `piano.py breve <piano> <file>`; `piano.py nuovo` le prende insieme ai testi. Se un testo cambia senza passare di qui, la sua riga risulta «del testo di prima» e la pagina non si aggiorna.
- `python3 strumenti/piano.py manca <piano> [--dopo <turno>]` dice in ogni momento che cosa manca. Un `--dopo` che non è un turno del piano, o dopo il quale il piano non ha più niente, è un errore: non risponde mai «completo» a vuoto.
- **Ciò che arriva storto si rifiuta prima di toccare il piano**, in un punto solo: un'opzione sconosciuta o senza valore (valgono `--dopo TURNO` e `--dopo=TURNO`), un argomento di troppo, un giorno che non esiste, una casella che il piano non ha (si contano da 1), un file che non c'è (il testo di `correggi` va sempre in un file), un piano con le destinazioni sbagliate, una risposta del server senza tutte e due le caselle di qualcuno (`[impronta, null]` dice che la seconda è vuota; `[impronta]` non dice niente, e vale «non riletto»).
- `piano.py nuovo` non sovrascrive un piano già salvato, con le sue spunte: un giro interrotto riparte da lì (`--sostituisci` solo per rifarlo da capo).

## Mettere sito.js nella pagina

La pagina del gioco dimentica le funzioni a ogni ricarica, e il sito non lascia scaricare file da fuori né eseguire un testo con `eval`. Lascia però tenere il programma nella memoria del browser e rimetterlo nella pagina. Perciò (Davide, 28 dicembre 2026, 19:17):

1. Nella pagina, la riga che stampa `python3 strumenti/gear.py sito`: prende il programma dalla memoria del browser, controlla con l'impronta che sia quello del repo e lo riattiva. Risponde «pronto». Dopo ogni ricarica della pagina basta rifarla.
2. Se risponde «manca» o «diverso» (memoria svuotata, altro browser, `sito.js` cambiato nel repo), si incolla per intero ciò che stampa `python3 strumenti/gear.py sito --intero`: risponde «installato» e lo rimette in memoria. Se risponde «copia diversa dal repo», nella copia c'è un errore: si rifà, niente è stato attivato.
3. Se nemmeno questo va, si incolla `sito.js` così com'è, come fino al 28 dicembre.

In memoria va `sito.js` senza le righe di commento, sotto la chiave `claude_sito_js` del sito del gioco, nel browser dell'app sul computer di Davide. Le funzioni sono le stesse: cambia solo come arrivano nella pagina. Perché togliere le righe sia sicuro, in `sito.js` ogni stringa sta su una riga sola e i commenti cominciano con `//`: altrimenti `gear.py sito` si ferma e lo dice. I fine riga contano tutti come `\n`, comunque il testo arrivi nella pagina. Provato sul sito il 28 dicembre verso le 19:20 di Dublino, verso le 20:10 con la seconda impronta e la rilettura che distingue «non riletto» da «vuota», e verso le 21:15 con le caselle cercate solo dentro il pannello del personaggio (uno solo, con la parte «Instructions») e con `__correggi` che non scrive se nella textarea aperta non c'è il testo atteso.
