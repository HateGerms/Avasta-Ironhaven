# Come aggiornare il registro di Aron

[Inventario operativo](../allineamenti/inventario.md) · [Registro di manutenzione](../allineamenti/manutenzione.md) · [Attese](../attese.md) · [Giro del turno](README.md)

## A ogni turno risolto

1. Il giro ordinario legge le undici cronache e controlla le schede. Nella stessa copia verificata del ramo principale tenere `stato.md`, `attese.md`, `allineamenti/beni.csv`, `allineamenti/aron.jsonl`, `allineamenti/manutenzione.md`, `allineamenti/inventario.md` e i moduli in `strumenti/`. Leggere l'ultima chiave del diario. Recuperare eventuali turni mancanti in ordine prima del nuovo. Il Pre-dawn del 24 è già compreso.
2. Preparare localmente la parte fattuale di `registri/AAAA-MM-GG_HH.md` con la chiave del turno risolto. Ricavare dalle cronache i beni menzionati, i nuovi lavori e gli eventuali esiti di Aron. Confrontare con nomi, luoghi e alias nell'inventario. Distinguere le consegne dagli incarichi. Una previsione o il solo testo di un ordine non aggiornano la menzione. Per una menzione generica del locale non estendere il riscontro a tutti i suoi macchinari.
3. Preparare un oggetto JSON temporaneo per il turno, con le sole chiavi applicabili della tabella sotto. La classificazione spetta all'assistente del giro. Il programma valida i dati, ricalcola lo stato di ogni bene e la rotazione e aggiorna la proposta nella riga dedicata di `attese.md`. Anche un giro senza novità deve avere la propria chiave. Non riutilizzare i dati di un turno diverso.
4. Dalla radice eseguire `python3 strumenti/manutenzione.py --evento /tmp/aron.json` prima di `mandato.raccogli`. Rileggere quindi le attese e il registro di manutenzione. La prima data proposta è una candidata per la prossima fase utile. Verificare disponibilità di Aron, riposo, luogo, attrezzi e affiancamento. Riunire le macchine di una sola postazione in un incarico concreto. Se lo spazio è insufficiente ridurre il gruppo. Se una postazione è inaccessibile sceglierne un'altra adatta oppure registrare il rinvio. Il resto del turno rimane disponibile per le deleghe già previste. Preservare il piano immutabile e le caselle già verificate.
5. Concludere il registro del turno. Tenere in `stato.md` la riga **Ultimo turno verificato** con la chiave esatta. Conservare senza modifiche manuali il segmento tra `<!--aron-->` e `<!--/aron-->` nell'unica riga della manutenzione in prova. Eseguire `python3 strumenti/manutenzione.py --controlla` dopo aver aggiornato lo stato. Pubblicare diario, pagina generata, attese e variazioni di inventario insieme agli altri documenti di chiusura del turno. Controllare il genitore e rileggere i file dal ramo principale. Nessuna seconda automazione.
6. Se il turno è già nel diario, rileggere la riga originale. A dati identici l'operazione non la duplica. Per ricreare solo la vista e il richiamo eseguire `python3 strumenti/manutenzione.py` senza parametri. Se c'è conflitto ricontrollare le fonti e segnalarlo. Salvare i fatti verificati del turno anche se il registro di manutenzione resta da riallineare. Non riscrivere gli ordini per correggere un registro.

## Campi del diario

Una riga JSON per turno in [aron.jsonl](../allineamenti/aron.jsonl). Gli identificativi sono quelli nel [catalogo iniziale](../allineamenti/beni.csv) e nella pagina di manutenzione, per esempio `tornio`. I riferimenti numerici del catalogo sono righe del [documento 05 originale](../fonti/05.md). Le chiavi di turno rinviano ai registri. La base storica riporta le date documentate reperibili, anche se parziali. I cinque turni iniziali hanno aggiornato le voci pertinenti senza attribuire ispezioni ad Aron.

| Campo | Valore e criterio |
|---|---|
| `turno` | Obbligatorio, data e ora in formato `AAAA-MM-GG_HH` come nel registro. |
| `citati` | Elenco degli ID confermati nella parte fattuale del turno. Omettere gli oggetti presenti solo in una lista di lavori previsti. |
| `incarichi` | Elenco degli ID affidati ad Aron nell'ordine effettivamente risolto. Inserire solo gli ID delle macchine effettivamente assegnate. Una delega senza esito resta aperta. |
| `ispezioni` | Dizionario ID → breve esito concreto del controllo di Aron. Occorrono la menzione e il riscontro nel registro del turno. L'uso da parte di un altro personaggio non vale come ispezione di Aron. |
| `stati` | Dizionario ID → condizione aggiornata del bene citato. Se c'è anche un'ispezione questa descrizione completa lo stato corrente. |
| `guasti` e `risolti` | Dizionario ID → problema effettivo ed elenco degli ID con riparazione verificata. Per chiudere un problema occorre l'esito in `stati` o in `ispezioni`. |
| `spostati` e `accessi` | Dizionari ID → nuovo settore o categoria. Documentare in `nota` ogni modifica di accesso e rispettare le autorizzazioni. Per oggetti perduti o smantellati usare Sospeso e la motivazione, mantenendo la cronologia. |
| `postazioni` | Dizionario ID macchina → postazione. Motivare il cambio in `nota`. Uno spostamento senza nuova postazione confermata sospende la proposta per quella macchina. |
| `nuovi` | Dizionario ID stabile → oggetto con `bene`, `settore`, `postazione` (solo per macchine complete), `accesso`, `critico` (stringa 1 o 0) e `condizione`. Includere il nuovo ID in `citati` e aggiornare la riga dell'inventario dopo conferma. Nessuna duplicazione del catalogo di partenza. |
| `rapporto` e `nota` | Ogni Midnight dal 24 dicembre indicare ricevuto, parziale, assente o rinviato e una nota concreta. Negli altri turni è ammessa solo la nota. |

Nel registro di turno copiare una riga di testo per ciascuna ispezione confermata nel formato `Aron [id] esito` e per il rapporto di Midnight nel formato `Rapporto Aron [esito] nota`. Il programma controlla che corrispondano al diario. La nota del rapporto riferisce soltanto quello che Aron ha effettivamente detto o le lacune riscontrate. Un'ispezione documentata nella cronaca può esistere anche se il rapporto serale non arriva. Nessuna iscrizione di prova nei dati reali.

## Regola permanente per Aron

Decisione di Davide del 24 dicembre 2026. **Solo macchinari interi, una postazione al giorno, un esito per macchina.** La [pagina di manutenzione](../allineamenti/manutenzione.md) e le attese si rigenerano dal catalogo e dal diario anche cambiando sessione.

- La colonna `postazione` associa macchinari utilizzati nella stessa area di lavoro. Il trattino esclude dall'agenda tutto il resto, comprese parti, strumenti manuali, scorte e locali. Gli abbinamenti sono organizzativi. Verificare sempre la posizione reale. Un macchinario con sede incerta resta «Da localizzare».
- Primo controllo al Noon del 24. In officina assegnare ad Aron tornio e fresatrice con uno specialista già sul posto, dopo i mantelli del Morning. Un guasto confermato può anticipare altri controlli.
- Indicare il luogo, i nomi delle macchine e il risultato visibile della manutenzione. Non elencare motori, cinghie, mandrini o altre parti. Un problema specifico può restare nella nota della macchina. Il trapano conta una volta. Se viene citato solo un suo componente, non dedurne una verifica completa.
- Tenere in `citati` i beni realmente menzionati, anche fuori rotazione. Riservare `incarichi` e `ispezioni` ai macchinari interi. Le macchine controllate di iniziativa di Aron si registrano separatamente. Le semplici menzioni, gli ordini e le prove di altri non contano come ispezioni di Aron.

## Come il diario adatta il carico

Il limite iniziale è due. Alla Midnight il programma confronta gli ID unici delle macchine affidate ad Aron nella giornata con le ispezioni confermate dall'incarico in poi, anche se segnalano un guasto. Le verifiche aggiuntive non aumentano la copertura degli incarichi. Riferire il rapporto a Davide, con gli esiti mancanti e il nuovo limite.

- Se il rapporto è completo e tutte le macchine richieste hanno un esito, provare una macchina in più alla prossima occasione, purché il gruppo abbia raggiunto il limite. Le postazioni più piccole possono restare sotto il limite. Non aggiungere macchine di un'altra postazione.
- Se il rapporto è arrivato ma copre soltanto parte delle macchine, scendere al numero di macchine confermate, con minimo una e senza superare il limite precedente. Con un rapporto parziale e tutte le verifiche già documentate, mantenere il limite.
- Se il rapporto manca, viene rinviato o non c'è un incarico valutabile, mantenere il limite. Non dedurre sparizioni o guasti dal silenzio.
- Le date future sono stime. Hanno precedenza guasti, incarichi senza risposta e poi i macchinari mai verificati o con l'ispezione più lontana. A parità contano importanza, alternanza delle postazioni e anzianità dell'ultima citazione. Dopo due giornate senza esito chiedere una conferma diretta e far proseguire la rotazione.
- **Aron** può eseguire un controllo ordinario compatibile con le dotazioni. **Affiancato** richiede la presenza dello specialista giusto. Per impianti complessi mantenere una verifica generale compatibile con le competenze di Aron. **Scorta**, **Specialista**, **Riservato**, **Missione**, **Sospeso** e **Verifica** restano fuori dalla rotazione diretta finché il motivo non cambia. Per i guasti di queste voci avvertire il responsabile, senza mandare Aron da solo. Nessun oggetto alieno ad Aron.
- Dopo l'Evening preparare un'unica richiesta di resoconto nel blocco di Julia o di chi gli è vicino per la Midnight. Dopo la Midnight riportare a Davide macchine, luogo, condizioni, lavori svolti e necessità residue, comprese le macchine in buono stato. Tenere aperti gli esiti mancanti. Il rapporto assente non costituisce prova di guasto.
- Aggiornare le righe dell'[inventario](../allineamenti/inventario.md) per opere, spostamenti, esiti o perdite confermate. Dopo il Morning ricontrollare l'insieme con il registro di manutenzione e lo stato vivo. Mantenere distinte le scorte di Kacia, le schede individuali e i dati tecnici. Le vecchie 36 righe della sezione strutture comprendono anche gruppi e sottocomponenti. Le voci del registro non sono un conteggio di macchine autonome.
