> **Copia del giro di ChatGPT, sospeso dal 26 dicembre 2026.** Il gestore attivo è in [gestore](../operativa/gestore.md). Il testo salvato in `backup.json` descrive la procedura precedente: prima di un ripristino va riscritto sulla [procedura di una pagina](../operativa/giro.md). I collegamenti agli strumenti vecchi puntano all'[archivio](../storico/strumenti-2026-12-27/). Che cosa va cambiato nelle istruzioni di ChatGPT: [elenco](../operativa/istruzioni-chatgpt.md).

# Configurazione del giro di Ironhaven

[Configurazione salvata](backup.json) · [Procedura sul sito](../storico/strumenti-2026-12-27/accesso.md) · [Salvataggio e recupero](../strumenti/README.md) · [Bilancio](../storico/strumenti-2026-12-27/bilancio.md)

Il file JSON conserva le istruzioni e le impostazioni del giro ChatGPT al momento del salvataggio. L'esecuzione rimane nel pianificatore di ChatGPT. Un cambiamento al file da solo non modifica la programmazione. Il calendario è espresso nel fuso Europe/Dublin.

Il giro segue la [procedura corrente](../operativa/giro.md) e consulta le [schede specialistiche](../specialistica/README.md) per attività. Prima di un ripristino verificare anche questi percorsi e l'[indice](../README.md). Il [testo precedente al riordino](../storico/riordino-2026-12-24/automazione/backup.json) resta per confronto.

A ogni turno risolto si aggiornano la [tabella dei progetti](../allineamenti/progetti.md) e le [scorte](../allineamenti/scorte.md). Conservare queste istruzioni anche dopo un ripristino.

## Verifica delle istruzioni brevi

Il testo del giro e il file 00 del progetto rimandano alle procedure condivise su `main`. Per verificare l'avvio seguire le letture dell'[indice](../README.md) e tutti i passaggi del [giro](../operativa/giro.md), anche alla ripresa. Se manca una fonte obbligatoria fermare la scrittura interessata e avvisare Davide.

La [configurazione integrale precedente](https://github.com/HateGerms/Avasta-Ironhaven/blob/ad91c24475c6d05ecd4a5d9bcfeb95006573cd77/automazione/backup.json) e la versione 6 del file 00 del progetto restano disponibili per confronti. Nessun ripristino automatico.

## Ripristino

1. Cercare il compito di Davide **Avasta · Turni di Ironhaven** nella chat del progetto. Verificare che sia quello giusto, che sia unico e che Davide non ne abbia ordinato la sospensione. Se manca o il destinatario è incerto, non creare un doppione.
2. Confrontare con il file e con le direttive successive di Davide. Per ripristinare il testo sostituire solo il campo `prompt` dell'automazione esistente. Conservare chat, stato e orari correnti salvo richiesta diversa. Le proprietà di esecuzione e di contesto sono di riferimento. Non trasmettere il file intero come comando.
3. Se Davide ha autorizzato anche il ripristino degli orari, verificare data iniziale, fuso e ricorrenza. Non riprodurre le esecuzioni passate. Rileggere il testo e le impostazioni effettivi, verificare il prossimo giro e aggiornare questa copia con i soli campi presenti nel JSON.
4. Non salvare accessi, credenziali, dati del browser o identificativi della chat. Le copie precedenti restano nella cronologia Git. Il [primo backup ChatGPT](../storico/passaggio/automazione-chatgpt-precedente.json) e la [vecchia procedura Claude](../storico/passaggio/14-programmazione-claude.md) sono riferimenti storici.
