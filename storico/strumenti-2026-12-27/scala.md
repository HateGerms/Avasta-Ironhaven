# Progetti e scala tecnologica

[Scala corrente](../allineamenti/scala.md) · [Schede strutturate](../allineamenti/progetti.json) · [Procedura del turno](../operativa/giro.md) · [Controllo](scala.py)

**Decisione di Davide del 24 dicembre 2026.** Scheda obbligatoria per ogni nuovo progetto, anche deciso in autonomia. Aggiornamento dopo ogni turno risolto, inclusi Pre-dawn, recuperi e turni senza novità. La velocità effettiva è quella del gioco. Il [passo 19](../fonti/07.md#L91-L129) è il modello per il metodo. Restano valide le liste esistenti dei passi da 1 a 20 per le prosecuzioni. Le indicazioni qui sotto sostituiscono il vecchio rinvio a 15 come luogo di scrittura.

## Prima di assegnare lavori

- Per un obiettivo confermato o un'iniziativa entro il mandato preparare e salvare la scheda prima del primo ordine, senza chiedere un assenso a Davide: lo sviluppo tecnologico lo decide chi gestisce e a Davide si riferisce nel messaggio del giro. Per decisioni riservate attendere Davide. Nessuna scheda per ipotesi o test. Una nuova macchina o un nuovo risultato autonomo richiede una scheda anche dentro un ramo esistente. Componenti, lotti ripetuti e ordinaria manutenzione possono usare il progetto di appartenenza. Non attribuire un progetto nuovo a un vecchio numero.
- Controllare scorte e ubicazione, impianti, ingombri, specialisti e tecniche riuscite. Scegliere prima il risultato osservabile. Esplicitare tutti i pezzi necessari, a cosa servono, stato e fonte, prerequisiti, responsabile e momento utile. Includere banco, alimentazione e attrezzi solo quando incidono. Registrare materiali o capacità incerte e l'alternativa se il narratore smentisce il piano.
- **Un passo è un risultato verificabile, non una durata.** Una riga può raggruppare più pezzi e lavorazioni compatibili, anche con collaudo nello stesso turno. Per un progetto semplice basta una riga. Evitare passaggi teorici superflui, stime rigide e attese prese dalla realtà. Valutare i precedenti del gioco. Se è già tutto disponibile puntare direttamente al prodotto funzionante. Rispettare i limiti degli ordini e non fare affidamento su una consegna ancora da produrre da un altro personaggio nello stesso turno.
- Lavorare in parallelo su posti distinti quando conviene. Usare `dopo` solo per un vincolo reale che esige una conferma precedente. L'ordine delle righe è logico, più righe possono avere lo stesso momento utile. Se un resoconto dimostra più risultati, convalidarli tutti insieme. Se emerge una scorciatoia, segnare come `superato` il passaggio reso inutile, motivandolo. Se manca un mezzo indispensabile, aggiungere o anticipare la relativa riga. Nessuna conferma da una semplice assegnazione.

## Formato della scheda

Usare la struttura sotto in un file temporaneo. Esempio esclusivamente fittizio, non caricare nella partita. Numerare dal primo numero libero successivo al 20. Un responsabile fra gli undici, aiutanti disponibili e incarichi distinti. In `base` includere condizioni di partenza e fonte, in `quando` usare un turno o una condizione del gioco. Il collaudo conclusivo deve figurare anche fra le prove dei passi.

```json
{
  "numero": "21",
  "scheda": {
    "nome": "Portafrutta da viaggio",
    "origine": "Esempio didattico del 24 dicembre 2026",
    "obiettivo": "Trasportare frutta senza schiacciarla",
    "responsabile": "Julia",
    "materiali": "Listelli e lacci già disponibili nel caso simulato",
    "attrezzi": "Banco di falegnameria e sega",
    "sequenza": "Montaggio e prova insieme. Se mancano lacci verificare lo spago",
    "sblocca": "Trasporto protetto della frutta",
    "collaudo": "Frutta integra alla riapertura",
    "passi": [
      {
        "id": "21.1",
        "pezzo": "Cassetta e separatori",
        "funzione": "Tenere i frutti separati",
        "base": "Materiali e banco visti nella cronaca simulata",
        "dopo": [],
        "chi": "Julia",
        "quando": "Alla prima disponibilità del banco",
        "prova": "Frutta integra dopo il trasporto"
      }
    ]
  }
}
```

- Dalla radice eseguire `python3 strumenti/scala.py --scheda /tmp/scheda.json`. Si aggiornano solo `allineamenti/progetti.json` e la parte generata di `allineamenti/scala.md`. Non modificare la sezione generata a mano. Il comando non cambia la data di gioco.
- Per revisioni partire dalla scheda corrente, omettere i campi `esito` che il programma conserva. Mantenere nome e ID, anteporre le dipendenze nell'elenco senza rinumerare. Per esempio `"dopo": ["21.1"]` richiede il passo 21.1 già pronto o superato. Aggiungere una nuova riga per un nuovo risultato. Conservare storia e motivazione nel registro.
- Una scheda decisa fra i giri si salva subito con la scala e si rilegge su `main`. Non toccare il piano immutabile avviato. Se la nuova scheda è estranea al piano già verificato, per la ripresa confrontare le due versioni e usare la coppia originale verificata alla revisione del piano solo dopo avere escluso conflitti con decisioni e prove successive. Per il prossimo piano usare sempre la versione corrente.

## Ad ogni turno risolto

1. Recuperare tutti i turni in ordine. Dopo le cronache complete preparare il registro fattuale con la chiave e una sola sezione `## Tecnologia`. Per ogni risultato inserire una riga `- [21.1] pronto · Julia ha riaperto la cassetta e i frutti erano integri`. Esempio simulato. Copiare l'esito accertato o un breve riscontro preciso con persona, dato e fonte. Per i passi iniziali usare il numero intero e riportare anche quanto resta aperto. Per le nuove schede usare gli ID dei sottopassi. Stati ammessi: `pronto`, `in corso`, `bloccato`, `da verificare`, `superato`, `da fare`. Senza novità scrivere solo `- Nessuna variazione confermata.`. Tenere le considerazioni e le previsioni in un'altra sezione.
2. Eseguire `python3 strumenti/scala.py --evento /tmp/tecnologia.json`. Formato di esempio `{"turno":"2026-12-24_06","esiti":{"21.1":["pronto","Julia ha riaperto la cassetta e i frutti erano integri"]}}`. Usare `"esiti":{}` se non c'è alcuna variazione. I risultati devono coincidere col registro. Un evento può chiudere più passi o più progetti. Il programma respinge salti, regressioni e versioni discordanti dello stesso evento. Una ripetizione identica è innocua. Per eventuali correzioni successive usare il nuovo turno, citando il precedente.
3. Prima del piano, anche se non si devono cambiare ordini, verificare `python3 strumenti/scala.py --controlla AAAA-MM-GG_HH` sulla chiave effettiva. Pubblicare insieme il registro fattuale, la scala e le schede su GitHub senza forzare. Se il giro è in corso indicarlo nel registro, non dichiararlo concluso. Rileggere dal medesimo commit verificato su `main`. Un registro parziale richiede il completamento dello stesso giro. Riprendere i dati già salvati senza ricalcolare il punteggio. Il programma non ha accesso autonomo alla rete.
4. Rivalutare subito il prossimo risultato utile, le scorte, le attese e le persone libere. Dopo ogni conferma registrare il bene nell'inventario nel turno di realizzazione. Al Morning riconciliare il bilancio e comunicare i prossimi sviluppi. Questa revisione non rinvia gli aggiornamenti intermedi.

## Controllo del piano e ripresa

Per ogni personaggio e per entrambe le destinazioni dovute aggiungere in `strategie` la voce `progetti`. Usare un oggetto vuoto per lavori indipendenti dalla scala, altrimenti una corrispondenza fra ID e breve estratto esatto dell'ordine inglese, per esempio `{"21.1":"fruit crate"}`. Inserire anche le deleghe. Specificare `avvio` tra le attività per il primo lavoro di ogni nuovo progetto e `tecnologia` per lo sviluppo. Rileggere i testi per individuare progetti mascherati da normale produzione, compresi quelli decisi autonomamente.

Allegare a `giro.crea` il parametro `riletti`, dizionario con chiavi `allineamenti/scala.md` e `allineamenti/progetti.json`. I valori sono i risultati effettivi di `fetch_file` con `content` e `sha` di ciascun file. Il piano versione 4 conserva i due identificativi. Se mancano, se la scala non è aggiornata, se progetto o prova non corrispondono o se una dipendenza è aperta, correggere prima di procedere. Quando possibile lasciare in attesa il solo lavoro interessato e scegliere un incarico valido alternativo. Vietato aggirare il controllo cambiando etichetta.

Alla ripresa rileggere piano, verifiche, registro e coppia di file su GitHub. Ricontrollare le corrispondenze con `scala.rilettura(turno, riletti)` e il campo `scala` del piano prima di usare `ricarica`. Il confronto con la coppia locale è ripetuto a ogni `prossima`. I piani precedenti alla versione 4 sono solo storici. Al termine completare lo stesso registro senza cambiare la sezione Tecnologia e rieseguire il controllo di scala, anche in caso di riserva già valida. Dopo la rilettura finale usare `python3 strumenti/scala.py --chiusura AAAA-MM-GG_HH`. Devono coincidere le chiavi di scala, registro, stato, attese e manutenzione.

Il programma controlla struttura, chiavi, riferimenti, versioni, ordine dei turni ed esiti riportati. Il riconoscimento del progetto, l'interpretazione delle cronache e la valutazione della completezza restano compiti di chi conduce il giro.
