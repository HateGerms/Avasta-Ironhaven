# Avasta · Valutazione giornaliera

Il giro del Morning esamina la giornata dal Noon precedente al Morning incluso, secondo le sei fasi di Dublino. Il bilancio usa gli esiti delle istruzioni **risolte**. I tentativi di scrittura del nuovo piano si registrano separatamente.

## Una tabella per registro

Dal Morning del 24 dicembre 2026 inserire nel registro una sola sezione con titolo `## Esiti AAAA-MM-GG_HH`, sostituendo la chiave con la data e la fase del file. La tabella ha quattro colonne. La prima riga è `| Personaggio | Esito | Cause | Fatti e rimedio |`, la seconda `| --- | --- | --- | --- |`. Seguono gli undici nomi brevi in ordine, una sola riga per ciascuno, anche se hanno viaggiato insieme. Non inserire altre tabelle in questa sezione. Usare un nuovo titolo di secondo livello per l'analisi o le altre parti del registro.

- Per ogni blocco risolto usare un esito del [documento 14](../storico/14-punteggio-dei-turni.md). Le etichette sono `pieno`, `con difetto`, `parziale`, `fallito`, `senza istruzioni`. Un dettaglio non citato resta da verificare. Valutare il risultato in base agli ordini effettivi. Se mancano le cronache necessarie, tenere il registro provvisorio ed escluderlo dal conteggio fino al recupero.
- Per un pieno scrivere `—` nella colonna Cause. Per gli altri esiti usare A per una regola esistente trascurata, B per una verifica del mondo mancata, C per parole interpretate diversamente e D per un limite del narratore. Se documentate più cause separarle con la virgola. Usare `?` quando la causa resta da stabilire. Non attribuire una causa narrativa a un problema di accesso.
- Nell'ultima colonna descrivere in breve fatti, evidenza e rimedio quando pertinente. Evitare il carattere verticale all'interno delle celle. Aggiungere i dettagli del turno nelle sezioni successive. Le cause si possono sovrapporre. Ogni destinatario riceve un solo voto.

### Risultato e passo seguente

Nella colonna **Fatti e rimedio**, anche per un pieno, distinguere l'azione eseguita, il risultato osservato e il passo che ora si può compiere. Confrontare con il [criterio stabilito prima del turno](README.md#qualità-degli-ordini). Cercare eventuali dettagli mancanti nella scheda e nelle cronache dei presenti. Segnalare le divergenze e le cause incerte. Una promessa conferma la delega. Per confermare la consegna serve un riscontro ulteriore.

Se manca il solo dato decisivo, conservare i progressi confermati e lasciare da verificare quel dato in `attese.md`, aggiornando la riga pertinente. Evitare di ripetere il lavoro già fatto. Per esempio, «Carbone consegnato secondo Fabbro. Peso da verificare sulla scorta prima di decidere il lotto». Mantenere un solo voto per personaggio secondo il documento 14.

## Efficienza delle scelte

Dal turno risolto `2026-12-26_18` valutare anche l’impiego del tempo di ciascuno, separatamente dal voto storico di esecuzione. Rileggere l’ultimo ordine effettivo, comprese le rettifiche, e il confronto disponibile quando fu scelto. Giudicare in base alle alternative, alle scorte, alla salute e ai fatti **conoscibili allora**. Il resoconto aiuta a capire il risultato, ma un imprevisto non rende sbagliata una scelta fondata.

| Punti | Criterio |
| --- | --- |
| 2 | Migliore impiego praticabile per il tempo richiesto. Include sicurezza, vincoli e recupero necessario. |
| 1 | Utile, ma accorpabile, delegabile o meno urgente di un’alternativa disponibile. |
| 0 | Turno sprecato, lavoro già concluso senza nuovo bisogno o impedimento già noto. |
| ? | Dati insufficienti per ricostruire la scelta. Precisare quale fatto manca. |

Dopo la tabella degli esiti aprire una sezione autonoma `## Efficienza AAAA-MM-GG_HH` con la stessa chiave del registro. Inserire `| Personaggio | Punti | Motivo |`, `| --- | --- | --- |` e undici righe in ordine con i nomi brevi. Motivare con un fatto concreto, per esempio `| Gromm | 2 | Dopo due carichi l’indolenzimento richiedeva riposo |` se confermato. Un lavoro eseguito per intero può valere 0 per la scelta. La valutazione resta nel registro e fuori dagli ordini.

Verificare `bilancio.efficienza(testo, turno)` prima di chiudere. Anche `scala.py --chiusura` controlla questa sezione. Al Morning, `bilancio.py` somma i punti con un massimo di due per ogni scelta valutabile e mostra a parte casi da rivedere e incertezze. Rileggere soprattutto le esecuzioni piene con 0 o 1, cercare ripetizioni e usare il risultato per la prossima lista di priorità. Non sommare questi punti al punteggio storico. Nessun recupero retroattivo e nessuno zero per le righe incerte o i turni mancanti.

## Revisione del mattino

1. Preparare il registro del Morning con gli esiti reali, prima di scrivere il bilancio. Usare `python3 strumenti/bilancio.py AAAA-MM-GG_06` dalla copia di lavoro con i registri effettivi. In alternativa chiamare `bilancio.bilancio(chiave, registri)` con un dizionario di testi indicizzati per turno. Il [registro di raccordo](../registri/2026-12-24_02.md#punteggio) fornisce i primi cinque turni per il primo giorno. Le cause storiche vanno verificate negli originali, perché la tabella di raccordo contiene solo i conteggi.
2. Verificare la copertura e i totali. Se mancano turni, indicarli e riportare solo il campione disponibile. Rileggere gli insuccessi, individuare i problemi ripetuti e distinguere quelli evitabili. Per i registri che applicano il metodo, leggere anche le note dei pieni e le relative attese. Verificare se il passaggio previsto è diventato possibile e se la correzione ha funzionato, distinguendo gli eventi comuni dagli errori di scrittura. Non sommare il bilancio al totale cumulato, già aggiornato turno per turno.
3. Nel registro del Morning inserire una sola sezione `## Bilancio della giornata` con copertura, esiti, cause confermate, punti da verificare e, solo se motivata, una proposta concreta. Collegare ogni proposta al personaggio e al turno che la giustificano. Al giro successivo verificarne l'effetto se è stata adottata. In caso di ripresa aggiornare questa sezione senza duplicarla.
4. A Davide inviare una riga se emerge un problema ricorrente, una perdita, un turno senza istruzioni o una lacuna. Le proposte di modifica delle regole restano tali finché Davide non le approva. Eventuali difficoltà del bilancio vanno segnalate senza bloccare ordini già convalidati.

## Come conservare una lezione

Per ogni nuova strategia confrontare il risultato previsto e quello osservato, anche quando il voto è pieno. Nel registro indicare condizione, scelta che ha funzionato, riscontro verificabile e limite dell'esempio. Se il metodo era già presente, verificare prima se è stato applicato. Un evento comune conta una sola volta come evidenza del metodo.

Al Morning, dopo aver verificato il registro e **solo con l'approvazione esplicita di Davide per quella lezione**, integrare la riga pertinente in [allineamenti/strategie.md](../allineamenti/strategie.md). Usare il codice dell'attività, l'indicazione pratica, il link relativo al registro con il personaggio e la decisione di Davide con data in formato `Davide AAAA-MM-GG` e riferimento alla conferma. Verificare sia il contenuto sia la data, senza dedurre il consenso da un voto o da un testo del gioco.

Prima del salvataggio controllare in memoria la tabella candidata con `strategie.integra(strategie.base(), testo_candidato)`, verificare la riga contro i precedenti, poi usare la procedura di salvataggio e rilettura. Alla ripresa evitare duplicati. Se manca una delle due conferme la proposta resta nel registro. Rileggere la lezione quando si ripresenta l'attività e verificare se migliora il risultato. Non cambiare autonomamente i modelli collaudati o il codice.
