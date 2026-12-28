# Strumenti

[Giro](../operativa/giro.md) · [Archivio degli strumenti precedenti](../storico/strumenti-2026-12-27/)

Dal 27 dicembre 2026 restano cinque programmi e le funzioni per il sito (Davide, [sistema degli ordini semplificato](../allineamenti/decisioni.md#sistema-degli-ordini-semplificato)). Gli altri, con le loro regole, sono in archivio e non si usano nel giro.

| Programma | A che cosa serve |
|---|---|
| `check.py` | Controllo del formato degli ordini e delle regole del mondo: lunghezza, segni, tre ordini, Gear, viaggi, artefatti, munizioni, sonno, abitanti. `python3 strumenti/check.py` esegue l'autotest. |
| `gear.py` | Lettura delle schede: salvataggio in `letture/`, controllo di completezza e differenze col turno prima. |
| `piano.py` | Testi degli ordini in `piani/`, righe delle attese che scadono, spunta delle caselle rilette dal sito. |
| `manutenzione.py` | Macchine da tenere vive nel racconto: diario, macchine nominate nelle cronache (`--nomi`), scadenze a cinque giorni e proposta per Aron. Metodo in [manutenzione.md](manutenzione.md). |
| `sito.js` | Funzioni da incollare nella pagina del sito: leggere una scheda col Gear completo, scrivere o correggere la prima casella, rileggere le caselle dal server. |
| `componenti.py` | Rotazione dei componenti alieni di Baldrik e del Volt di Varrik prima del sonno. Metodo in [componenti.md](componenti.md). |

Prove: `python3 -m unittest discover -s strumenti -p 'test_*.py'`.
