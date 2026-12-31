# Come aggiornare il registro di Aron

[Inventario operativo](../allineamenti/inventario.md) · [Registro di manutenzione](../allineamenti/manutenzione.md) · [Attese](../attese.md) · [Giro del turno](README.md)

## A ogni turno risolto

1. Il giro legge le undici schede e salva le letture ([giro](../operativa/giro.md)). Il diario vuole una riga per ogni turno, in ordine: se ne manca una, si recupera prima.
2. `python3 strumenti/manutenzione.py --nomi <turno>` elenca le macchine che il narratore ha nominato, con le frasi. Vanno tutte in `citati`; quelle da non contare in `scartati` col motivo. Il solo testo di un nostro ordine non è una menzione. Una menzione generica del locale non vale per le sue macchine.
3. Preparare un oggetto JSON temporaneo per il turno con le chiavi della tabella sotto e, nel registro del turno, le righe `Aron [id] esito`, `Rapporto Aron [esito] nota`, `Assenza Aron [id] frase` che servono. Anche un giro senza novità ha la sua riga. Non riusare i dati di un altro turno.
4. `python3 strumenti/manutenzione.py --evento /tmp/aron.json`. Il programma rifiuta l'evento se manca una macchina nominata, ricalcola scadenze e proposta e aggiorna il richiamo in `attese.md`, fra `<!--aron-->` e `<!--/aron-->`, che non si tocca a mano.
5. Dalla pagina generata prendere le scadute per l'ordine di Aron, secondo la regola qui sotto. Verificare che Aron sia sveglio e in casa.
6. Scritto il registro del turno, la chiusura del giro (`python3 strumenti/pagina.py`) rifà da sé il controllo di `manutenzione.py --controlla`: l'ultimo evento del diario dev'essere del turno dell'ultimo registro, e pagina e attese allineate al diario. Poi scrive lo stato. Diario, pagina, attese e registro vanno nello stesso commit di chiusura del giro.
7. Se il turno è già nel diario, a dati identici non si duplica. Una riga già scritta si corregge solo con le cronache alla mano e lasciando nota in [decisioni](../allineamenti/decisioni.md), come il 28 dicembre. Per rifare solo pagina e richiamo: `python3 strumenti/manutenzione.py` senza parametri.

## Campi del diario

Una riga JSON per turno in [aron.jsonl](../allineamenti/aron.jsonl). Gli identificativi sono quelli nel [catalogo iniziale](../allineamenti/beni.csv) e nella pagina di manutenzione, per esempio `tornio`. I riferimenti numerici del catalogo sono righe del [documento 05 originale](../fonti/05.md). Le chiavi di turno rinviano ai registri. La base storica riporta le date documentate reperibili, anche se parziali. I cinque turni iniziali hanno aggiornato le voci pertinenti senza attribuire ispezioni ad Aron.

| Campo | Valore e criterio |
|---|---|
| `turno` | Obbligatorio, data e ora in formato `AAAA-MM-GG_HH` come nel registro. |
| `citati` | Elenco degli ID confermati nella parte fattuale del turno. Omettere gli oggetti presenti solo in una lista di lavori previsti. **Tutte le macchine trovate da `manutenzione.py --nomi <turno>` nelle cronache salvate vanno qui**, da chiunque siano nominate: è la menzione che fa ripartire i cinque giorni della scadenza. |
| `scartati` | Dizionario ID → motivo, per una macchina trovata da `--nomi` che non va contata: il narratore dice che non c'è, o parla di un altro oggetto col nome simile. Un ID non può stare in `citati` e in `scartati`. |
| `incarichi` | Elenco degli ID affidati ad Aron nell'ordine effettivamente risolto. Inserire solo gli ID delle macchine effettivamente assegnate. Una delega senza esito resta aperta. |
| `ispezioni` | Dizionario ID → breve esito concreto del controllo di Aron. Occorrono la menzione e il riscontro nel registro del turno. L'uso da parte di un altro personaggio non vale come ispezione di Aron. |
| `assenze` | Dizionario ID → breve frase in cui Aron riferisce esplicitamente che manca la macchina intera. Copiare la stessa frase nel registro del turno sulla riga `Assenza Aron [id] frase`. Conservare il riferimento alla cronaca. Separare da `citati`, `ispezioni` e `guasti`. Se le cronache si contraddicono, chiarire prima di classificare o inviare. Ripetizioni dello stesso episodio mantengono la prima chiave. |
| `chiarite` | Dizionario ID → motivo documentato della chiusura. Registrare `Chiusura assenza [id] motivo` e aggiornare la riga dell'episodio. Per una macchina ritrovata aggiungere `citati` e la condizione osservata in `stati`. Lo stesso quando Ratiba dice di averla rimessa: vale come trovata e funzionante (Davide, 28 dicembre). Il programma rifiuta un'assenza chiusa senza l'una o l'altra cosa: nominata, oppure sospesa perché persa. Per una perdita spiegata e definitiva usare `accessi` con Sospeso e `nota`. Il solo invio del messaggio non chiude il caso. |
| `stati` | Dizionario ID → condizione aggiornata del bene citato. Se c'è anche un'ispezione questa descrizione completa lo stato corrente. |
| `guasti` e `risolti` | Dizionario ID → problema effettivo ed elenco degli ID con riparazione verificata. Per chiudere un problema occorre l'esito in `stati` o in `ispezioni`. |
| `spostati` e `accessi` | Dizionari ID → nuovo settore o categoria. Documentare in `nota` ogni modifica di accesso e rispettare le autorizzazioni. Per oggetti perduti o smantellati usare Sospeso e la motivazione, mantenendo la cronologia. |
| `postazioni` | Dizionario ID macchina → postazione. Motivare il cambio in `nota`. Uno spostamento senza nuova postazione confermata sospende la proposta per quella macchina. |
| `nuovi` | Dizionario ID stabile → oggetto con `bene`, `settore`, `postazione` (solo per macchine complete), `accesso`, `critico` (stringa 1 o 0) e `condizione`. Includere il nuovo ID in `citati` e aggiornare la riga dell'inventario dopo conferma. Nessuna duplicazione del catalogo di partenza. |
| `rapporto` e `nota` | Ogni Midnight dal 24 dicembre indicare ricevuto, parziale, assente o rinviato e una nota concreta. Negli altri turni è ammessa solo la nota. |

Nel registro di turno copiare una riga di testo per ciascuna ispezione confermata nel formato `Aron [id] esito` e per il rapporto di Midnight nel formato `Rapporto Aron [esito] nota`. Il programma controlla che corrispondano al diario. La nota del rapporto riferisce soltanto quello che Aron ha effettivamente detto o le lacune riscontrate. Un'ispezione documentata nella cronaca può esistere anche se il rapporto serale non arriva. Nessuna iscrizione di prova nei dati reali.

## Regola permanente per Aron

**Davide, 28 dicembre 2026** ([decisione](../allineamenti/decisioni.md#manutenzione-nominata-vale-come-controllata)). Sostituisce la prova del 24 dicembre e la rotazione col limite, che restano nella cronologia del repo.

- **Scopo.** Far ammettere al narratore che le macchine esistono. Una macchina che il narratore nomina, in qualunque cronaca e da chiunque, vale come controllata. Il laminatoio e il banco di rigatura sono spariti dopo settimane di silenzio.
- **Conto.** Una macchina nominata resta confermata 5 giorni. La scadenza è l'ultima menzione più cinque giorni. La pagina dà in cima le scadute, quelle che scadono domani e la zona proposta per Aron.
- **A ogni giro.** Dopo aver salvato le letture, `python3 strumenti/manutenzione.py --nomi <turno>`: tutte le macchine trovate vanno in `citati`. Le frasi si leggono: «qui non c'è» o un oggetto col nome simile va in `scartati` col motivo. I nomi inglesi stanno in [nomi.csv](../allineamenti/nomi.csv), con la categoria della macchina sulla pagina (`gruppo`); una macchina nuova si aggiunge al diario con `nuovi`, col nome in inglese, e a quel file, **nel giro in cui comincia a lavorare**, anche se nei progetti la sua riga resta 🔄 ([decisione](../allineamenti/decisioni.md#macchine-nuove-in-elenco-dal-primo-giorno-di-lavoro)). Pezzi, attrezzi e centrale aliena no.
- **Che cosa si chiede ad Aron.** Di fare «service» alle macchine, e alla fine di dire a chi lo manda quali ha fatto. Il service lo fa davvero. Mai domande sullo stato («how it stands», «what it needs», «what he found»), mai parole di guasto o riparazione («no repairs», «inspect»): invitano il narratore a inventare un difetto.
- **Una zona intera per volta** ([Davide, 31 dicembre 2026](../allineamenti/decisioni.md#aron-fa-il-service-una-zona-intera-per-volta)): upper forge terrace, poi il resto della casa, poi fuori. La pagina propone la zona quando una sua macchina è scaduta o scade domani; il service fa ripartire i cinque giorni di tutte quelle che il narratore nomina.
  1. **Primo turno.** L'ordine manda Aron a fare il service delle macchine della zona e gli dice di tornare a riferire quali ha fatto. Mai «tutte le macchine» di Ironhaven. Quella che scade per prima si può dire per nome.
  2. **Secondo turno.** La stessa persona gli chiede quali ha fatto, una per una, e lo manda a fare le restanti, senza nomi. Mai chiedere quali «mancano»: il narratore può leggerlo come macchine sparite.
  3. **Turni dopo, se ne restano tante**: si ripete il secondo passo, anche più volte, chiedendo ogni volta quali ha fatto (Davide, 31 dicembre, 02:39).
  4. **Quando ne restano poche, o un turno non ne aggiunge di nuove.** `python3 strumenti/manutenzione.py --restanti terrazza <turno del primo ordine>` elenca quelle mai nominate da allora (zone: `terrazza`, `casa`, `fuori`): si danno per nome, poche per frase. Se una, chiesta per nome, non salta fuori, è un'assenza da verificare.
  - Nell'evento, per un ordine di zona `incarichi` resta vuoto, salvo le macchine dette per nome; quelle che Aron dice di aver fatto vanno in `ispezioni`.
- **Assenze.** Una macchina non nominata non è assente. Si segna in `assenze` solo se, chiesta per nome, Aron dice che non c'è; poi le [segnalazioni a Ratiba](../allineamenti/segnalazioni.md), che manda Davide.
- **Fuori casa.** Alle macchine fuori dalle mura Aron va da solo, senza scorta e senza aspettare un sì di Davide ([Davide, 28 dicembre 2026](../allineamenti/decisioni.md#manutenzione-nominata-vale-come-controllata)). Prima quelle di casa: quando in casa non c'è niente di scaduto, la proposta passa a quelle fuori.
- **Rapporto della Midnight.** Il diario chiede ancora, a ogni Midnight, `rapporto` e `nota`: «ricevuto» se Aron ha detto quali macchine ha fatto, «assente» se quel giorno non aveva macchine o non ha riferito.
- La colonna `postazione` del catalogo distingue le macchine intere, che si seguono, da parti, attrezzi, scorte e locali, che hanno il trattino e restano fuori dal conto.
