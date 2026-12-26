# Avasta – Script di controllo: le aggiunte del 15 dicembre sera (09d)

Scritto il 15 dicembre 2026 alle 21:03 (orologio), rifatto alle 21:37. Spiega i tre controlli aggiunti allo script la sera del 15 dicembre e le parole innocenti che lo script segnala. **Il codice intero e aggiornato sta in `09c` (parte 1) e `09c2` (parte 2)**: la differenza che stava qui sotto non serve più ed è stata tolta, perché è tutta dentro quelle due pagine.

## Che cosa aggiunge (15 dicembre, 20:59; `21b` righe `A3`, `B3.4`, `B5.4`; `02a` principi 1, 3 e 10)
1. **GEAR**: `check(..., gear={personaggio: "voci della scheda"})`. Un oggetto di `OGGETTI_GEAR` (gli artefatti, Ray Gun, Light Glass, Ironcrown's Aegis, Kingsbane, Shadowveil cloak, i due quaderni) ordinato come suo ("your…", "…in your hand") che sulla scheda non c'è è una REGOLA; nominato senza "your" è una NOTA, perché può essere di un altro; chi lo riceve in quel turno è esente. Le voci si leggono dal sito (`20`).
2. **PASSAGGIO**: "give Iris…" in un blocco chiede "Aeryth gives you…" (o "taking first from Aeryth") nel blocco dell'altra, e viceversa, con lo stesso oggetto. Senza "own pack" esce una NOTA: mostrare non è dare.
3. **Abitante che dorme**: `dormono=[…]`; se non è dato, tutti al Pre-dawn e nessuno negli altri turni. Un abitante che dorme nominato in una frase senza "at dawn" è una REGOLA.
4. In fondo all'uscita la riga **GEAR** quando le schede non sono state passate, e la riga REGOLE che rimanda ai sedici principi di `02a`, ai modelli di `02a2` e a `02a3`.

## Parole innocenti che lo script segnala (riga `A6b` di `21b`, dalla lista vecchia)
- "rest" dentro "follow rest" fa scattare il BLOCCO SONNO: si scrive "a steady".
- "draw plate" (regola dei disegni): si scrive "through its dies".
- "runs out" (regola dei limiti): si scrive "when all the wire is pulled".
- "weights" o "weighted" in una frase con "alien" (regola delle misure): si scrive "balls", "loaded".
- "eastern" (parola di direzione): la centrale è "the big power plant beside the Great Magma Furnace".
- Il trattino non passa: "Bent Space Lens".
