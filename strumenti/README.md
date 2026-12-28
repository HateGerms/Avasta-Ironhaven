# Strumenti

[Giro](../operativa/giro.md) · [Archivio degli strumenti precedenti](../storico/strumenti-2026-12-27/)

Dal 27 dicembre 2026 restano cinque programmi e le funzioni per il sito (Davide, [sistema degli ordini semplificato](../allineamenti/decisioni.md#sistema-degli-ordini-semplificato)). Gli altri, con le loro regole, sono in archivio e non si usano nel giro.

| Programma | A che cosa serve |
|---|---|
| `check.py` | Controllo del formato degli ordini e delle regole del mondo: lunghezza, segni, tre ordini, Gear, viaggi, artefatti, munizioni, sonno, abitanti. `python3 strumenti/check.py` esegue l'autotest. |
| `gear.py` | Lettura delle schede: salvataggio in `letture/`, controllo di completezza, differenze col turno prima e impronte per il confronto con la pagina. |
| `piano.py` | Testi degli ordini in `piani/`, righe delle attese che scadono, spunta delle caselle rilette dal sito. |
| `manutenzione.py` | Macchine da tenere vive nel racconto: diario, macchine nominate nelle cronache (`--nomi`), scadenze a cinque giorni e proposta per Aron. Metodo in [manutenzione.md](manutenzione.md). |
| `sito.js` | Funzioni da incollare nella pagina del sito: leggere una scheda col Gear completo o tutte in background, scrivere o correggere le due caselle, rileggere le caselle dal server, impronte. |
| `componenti.py` | Rotazione dei componenti alieni di Baldrik e del Volt di Varrik prima del sonno. Metodo in [componenti.md](componenti.md). |

Prove: `python3 -m unittest discover -s strumenti -p 'test_*.py'`.

## Portare le letture dalla pagina ai file

Il browser non passa file al workspace: quello che si legge nella pagina arriva solo come risultato di uno strumento. Per non ricopiare tutto a mano si confronta con le impronte (`window.__hh` in `sito.js`, `gear.hh` in Python, stesso conto). Metodo usato al Pre-dawn del 28 dicembre:

1. Aprire prima la scheda di un personaggio e solo dopo incollare `sito.js`: dalla dashboard il primo clic ricarica la pagina e le funzioni si perdono. Nella pagina: `window.__leggiTutti()`, poi guardare `window.__Rfine` finché è vero. Una lettura alla volta per scheda, in background, così lo strumento non va in timeout.
2. Un riepilogo: per ognuno turno, `inCalcolo`, numero di voci e di scene, salute, posto, lunghezza delle caselle. Tutti devono avere il turno appena risolto.
3. **Gear**: `window.__impronte()` nella pagina e `gear.impronte(gear.carica(turno_prima))` nel workspace. Se i numeri sono uguali il Gear non è cambiato. Se no, solo per quei personaggi si stampano le impronte voce per voce: un'impronta che manca è una voce uscita, una nuova è una voce entrata, e di quella sola si stampa il testo dalla pagina. Ricostruito il Gear, le impronte devono tornare uguali.
4. **Caselle**: l'impronta della prima casella si confronta con `gear.hh` dei testi in `piani/`. Se coincide, nella lettura va il testo del piano.
5. **Intestazione**: si ricompone con il nome intero, la fase e il testo del piano che è appena girato, e si confronta l'impronta. Nella pagina, sostituendo il testo dell'ordine con un segno, si vede la forma esatta.
6. **Scene**: si stampano dalla pagina in due gruppi, si copiano in un file JSON nel workspace e si controlla l'impronta di ognuna.
7. Poi `gear.controlla(letture, precedente)` e `gear.salva(turno, letture)`.

