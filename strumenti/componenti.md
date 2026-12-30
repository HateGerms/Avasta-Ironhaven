# Componenti alieni prima del sonno

[Pagina dei componenti](../allineamenti/componenti.md) · [Catalogo](../allineamenti/componenti.csv) · [Diario](../allineamenti/componenti.jsonl) · [Attese](../attese.md)

**Davide, 26 dicembre 2026.** 18:51: prima di dormire Baldrik lucida e analizza i componenti alieni del suo Gear, Varrik fa lo stesso col Volt. 19:37: una piccola lista, come quella della manutenzione di Aron, per tenere traccia. Lo scopo è che il narratore non dimentichi i pezzi alieni. Dal Pre-dawn del 28 dicembre il Volt è di Baldrik ed entra fra i suoi componenti: il programma lo prende dal catalogo. All'Evening del 29 è stato smontato: restano due pezzi alieni nello zaino, lo stabilizer control unit è sul Brak II. **Davide, 30 dicembre 15:23: il Volt non esiste più e i suoi pezzi non si lucidano più**, né quelli montati né quelli nello zaino (`FERMI` in componenti.py).

## Al giro della Midnight

1. Dalla radice eseguire `python3 strumenti/componenti.py`. Stampa i tre componenti di Baldrik da più tempo non esaminati, prima quelli mai esaminati, già nella forma che i blocchi accettano: senza trattini né parentesi. Se i nomi sono lunghi bastano due componenti. I pezzi montati sulla centrale del Brak II non li propone (`MONTATI` in componenti.py): lucidarli vorrebbe dire smontarli. Se un pezzo si monta o torna nello zaino si aggiorna quell'elenco.
2. Nel blocco del sonno del Pre-dawn di Baldrik mettere una riga prima di dormire: lucidare ed esaminare quei componenti, col nome della scheda, e scrivere nell'Alien Machine Handbook ciò che capisce. I pezzi del Volt non si nominano mai. Niente elenchi lunghi: la riga non deve togliere spazio al resto del blocco.

## Dopo i resoconti del Pre-dawn

3. Preparare un file JSON temporaneo coi soli componenti che la cronaca nomina, e per ciascuno un esito concreto di almeno tre parole. Esempio fittizio: `{"turno": "2026-12-27_02", "esaminati": {"pompa": "lucidata, nessuna crepa nel corpo"}, "nota": ""}`.
4. Eseguire `python3 strumenti/componenti.py --evento /tmp/componenti.json`. Il programma controlla ID e turno, aggiunge la riga al diario e rigenera la pagina. Una ripetizione identica è innocua; un turno già registrato con dati diversi si corregge nel turno seguente.
5. Se Baldrik non ha esaminato niente, non scrivere l'evento: i componenti restano in testa per la sera dopo.

## Catalogo

- Una riga per voce del Gear: `id` stabile, `chi` (Baldrik o Varrik), `gruppo`, `nome` copiato esatto dalla scheda.
- Un componente nuovo nel Gear si aggiunge in fondo. Uno che cambia nome sulla scheda si aggiorna nel `nome` mantenendo l'ID. Uno passato ad altri prende nel campo `chi` il nome di chi lo ha avuto (oggi solo Gundren) e resta in pagina fuori dalla rotazione. Uno consumato si toglie solo se non compare nel diario.
- `python3 strumenti/componenti.py --controlla` verifica catalogo, diario e pagina senza scrivere.
