# Strumenti

[Giro](../operativa/giro.md) · [Archivio degli strumenti precedenti](../storico/strumenti-2026-12-27/)

Dal 27 dicembre 2026 restano cinque programmi e le funzioni per il sito (Davide, [sistema degli ordini semplificato](../allineamenti/decisioni.md#sistema-degli-ordini-semplificato)). Gli altri, con le loro regole, sono in archivio e non si usano nel giro.

| Programma | A che cosa serve |
|---|---|
| `check.py` | Controllo del formato degli ordini e delle regole del mondo: lunghezza, segni, tre ordini, Gear, viaggi, artefatti, munizioni, sonno, abitanti. `python3 strumenti/check.py` esegue l'autotest. |
| `gear.py` | Lettura delle schede: dalla lettura leggera della pagina alla lettura intera in `letture/` (`impronte`, `ricomponi`), controllo che sia il turno giusto e completa, differenze col turno prima. |
| `piano.py` | Testi degli ordini in `piani/`, righe delle attese che scadono col da farsi per intero, spunta delle caselle con ciò che il server restituisce (`segna-tutti`), che cosa manca per chiudere (`manca`). |
| `manutenzione.py` | Macchine da tenere vive nel racconto: diario, macchine nominate nelle cronache (`--nomi`), scadenze a cinque giorni e proposta per Aron. Metodo in [manutenzione.md](manutenzione.md). |
| `sito.js` | Funzioni da incollare nella pagina del sito: leggere una scheda col Gear completo o tutte in background, darne la lettura leggera, scrivere o correggere le due caselle, rileggere le caselle dal server come testi o come impronte. |
| `componenti.py` | Rotazione dei componenti alieni prima del sonno; il Volt segue chi lo ha nel Gear. Metodo in [componenti.md](componenti.md). |

Prove: `python3 -m unittest discover -s strumenti -p 'test_*.py'`.

## Portare le letture dalla pagina ai file

Il browser non passa file al workspace: quello che si legge nella pagina arriva solo come risultato di uno strumento, e per salvarlo bisogna riscriverlo. Perciò dalla pagina esce solo ciò che il workspace non ha già (28 dicembre 2026): le cronache, e il Gear di chi l'ha cambiato. Il resto si riprende dal turno prima e dai piani, e deve tornare con l'impronta presa nella pagina (`window.__hh` in `sito.js`, `gear.hh` in Python: stesso conto). La lettura salvata in `letture/` resta intera, com'era.

1. Aprire la scheda di un personaggio e solo dopo incollare `sito.js`: dalla dashboard il primo clic ricarica la pagina e le funzioni si perdono. Nella pagina `window.__leggiTutti()`, poi aspettare `window.__Rfine`: legge una scheda alla volta, in background, così lo strumento non va in timeout.
2. Nel workspace `python3 strumenti/gear.py impronte`: stampa le impronte del Gear dell'ultima lettura salvata. Nella pagina `window.__compatta(<quel JSON>)`.
3. Il risultato in un file, poi `python3 strumenti/gear.py ricomponi <turno> <file>`: ricompone la lettura intera, la controlla, la salva e dice che cosa è entrato e uscito dal Gear.
4. Il programma non salva, e dice perché, se una scheda mostra un altro turno o è ancora in calcolo (aspettare e rifare dal punto 1), se manca la salute, se non c'è nessuna cronaca, se un ordine girato o una casella non sono in nessun piano, se un Gear non torna. Negli ultimi tre casi dice quale testo prendere dalla pagina (`window.__R.<Nome>.<campo>`) e in quale voce del file metterlo: col testo intero quella voce vale così com'è.
5. L'avviso «è il testo di prima di una correzione» vuol dire che sul sito è girato, o c'è ancora, l'ordine vecchio: si guarda subito.

**Se la lettura leggera non va**, si copia la lettura intera come fino al 28 dicembre: `JSON.stringify(window.__R)` a pezzi in un file, poi `gear.controlla(letture, precedente, turno)` e `gear.salva(turno, letture)`.

Provata sul sito il 28 dicembre alle 19:40 di Dublino: 22 mila caratteri al posto di 60 mila, e la lettura ricomposta uguale a quella salvata dal giro dell'Evening.

## Rileggere gli ordini scritti

Dopo aver scritto le caselle: `window.__serverImpronte()` nella pagina, e il risultato a `python3 strumenti/piano.py segna-tutti piani/<turno risolto>.json '<risultato>'`. Le caselle si rileggono dal server, non dalla pagina aperta; si spunta solo ciò che torna uguale al piano, e il programma risponde «completo» oppure l'elenco di ciò che manca. Al giro del Pre-dawn, per rileggere il Morning scritto alla Midnight, si aggiunge `--dopo <turno del Pre-dawn>`. Un ordine cambiato dopo la spunta torna da rileggere: `piano.correggi` tiene il testo di prima in `correzioni`.

Il sito non lascia leggere file da fuori (`fetch` verso GitHub bloccato, provato il 28 dicembre): `sito.js` si incolla, e gli ordini si scrivono con `__scrivi` come sempre.
