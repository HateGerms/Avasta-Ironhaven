# Avasta – Controllo dei prompt prima della consegna (nato il 19 novembre 2026; script riallineato il 4 dicembre alle 00:10, il 7 dicembre alle 14:20, la sera del 7 dopo le 20:00, l'11 dicembre all'01:32, alle 11:42 e alle 12:15, il 14 dicembre alle 11:19)

Nato il 19 nov dopo una domanda di Davide ("prima di dare gli ordini non ti rileggi sempre le tue direttive?"): il controllo fatto a memoria aveva lasciato passare un "Then rest" in un turno di lavoro. Da allora **ogni batch passa da questo script prima di essere consegnato**. Lo script non sostituisce la rilettura dei resoconti e di `02b`: prende gli errori di parola già commessi, non gli errori di giudizio.

## Cosa controlla
**Formato**: al massimo 495 caratteri; solo lettere, cifre, spazio e . , ' ! ? ; al massimo 3 frasi; nessun doppio spazio.

**Regole (righe "REGOLA", da leggere una per una: possono essere volute)**
- riposo o sonno fuori dal Pre-dawn: **dal 3 dicembre non è più una riga "REGOLA" ma un blocco** ("BLOCCO SONNO": non si scavalca; passa solo con `sonno={nome: motivo}`, e ci si scrive solo un'eccezione già detta a Davide; storia in `09b`);
- rapporti a voce di routine ("tell Kacia … how many");
- strada chiesta a qualcuno invece che scritta nel prompt;
- richieste di tempi ("how many hours");
- parole di direzione (north, south, east, west…), salvo le etichette dei luoghi e salvo "go north to" o "go south to" seguiti dal nome della zona, che fanno cambiare zona. Etichette ammesse: eastern slope, southern rim, upper forge terrace, Western Overhang Forward Camp e, dalla sera del 7, i corridoi radiali della nave;
- pronomi ambigui in ciò che un personaggio deve dire ("it is yours": il lupo regalato a Oghbda);
- appunti e disegni;
- mete che stanno in un'altra zona (crater, basin floor) senza "staying in [zona]";
- **dal 7 dicembre** (storia in `09b`):
  - ordini insicuri ("try to", "see if");
  - colpi senza "armor piercing";
  - viaggio senza il nome della zona, viaggio non nella prima frase, frasi dopo il viaggio;
  - abitante e oggetto alieno nella stessa frase;
  - oggetto alieno e contenitore senza "pack";
  - esecutore e animale velenoso;
  - fosse del carbone.
- **dall'11 dicembre** (vedi in fondo e `09b`):
  - parole che limitano ("almost"), limiti del narratore (ricarica), Ray Gun trattato come guasto, "how many shots";
  - negazione sui pesi ("carrying nothing"); "alien stones" al posto di "alien artifact"; "bars"; parole da fuori gioco;
  - artefatto senza la sua frase d'effetto; artefatto usato senza la frase che lo rimette nello zaino; "the lens" al posto del nome intero; misure su un artefatto;
  - Ray Gun che spara senza "bare";
  - chi costruisce con pezzi alieni unici nello zaino senza "keeping your alien pieces in your pack" (fino al 14 dicembre "using none of your alien pieces", che li faceva lasciare in camera);
  - posizioni (`dove=`): chi è fuori casa senza "Staying in [zona]" o viaggio; "Staying in" con la zona sbagliata; viaggio verso una zona che non confina o con la direzione sbagliata;
  - viaggi (dal pomeriggio dell'11, `02e` §29): raccolte o lavori dentro la frase del viaggio; "on the way", "along the way", "en route"; lavoro prima del salto (salto come ultima frase); viaggio in mezzo al blocco; frasi dopo il viaggio;
  - abitanti fuori zona o partiti nominati in un blocco;
  - chi non dorme nel suo turno di sonno senza eccezione dichiarata;
  - **note** (non bloccano): tre frasi ma posto libero; spazio per l'effetto del Ray Gun; Light Glass senza verbo e scopo; vista al buio in un lavoro d'officina; viaggio da solo con altro nella frase; chi è fuori casa senza parole sull'attenzione ai pericoli, con la forma che serve nella zona (corta o piena).

- **dal 14 dicembre** (🗣 10:44-10:47: "Hai delle Direttive? Durin può fare molte cose"; "come mai avevi sbagliato?"):
  - **turno non pieno** (REGOLA, prima era una nota): meno di tre frasi e almeno 115 caratteri liberi; esenti sonno, viaggio, guardia e lavori aperti ("as much as you can", "all shift", "until dusk", "every ... they ask for");
  - **blocco senza un lavoro che produce** (REGOLA): a casa, tolte le deleghe ("ask/tell/have/get Nome ... to ..."), nessun verbo di lavoro (`PRODUCE`: build, forge, cast, dig, carry, haul, wind, cut, sew, hunt, teach e altri, con le loro forme); esenti sonno, viaggio, guardia e "Staying in".

**Righe di batch** (stampate sotto i blocchi): la riga "SONNO:" da copiare in cima al batch; per un batch intero (almeno 5 blocchi) i personaggi senza blocco e gli abitanti mai nominati ("DELEGHE"); i promemoria REGOLE, ATTESE e INVENTARIO.

## Cosa NON controlla (resta a Claude, punto per punto, con `02b` §2 e §9, con `02c`, `02d` e `02e`)
- dove si trova ogni personaggio e con che attrezzi (scheda e ultimo resoconto);
- scorte nominate con numero e posto;
- nessuno in due compiti; nessun lavoro che dipende da una consegna dello stesso turno;
- un maestro per ogni lavoro nuovo di un troll o di un abitante;
- che ogni abitante nominato abbia davvero una cosa esatta da fare (lo script vede solo il nome);
- direttive di Davide (calore del vulcano, posizione degli impianti, Julia fuori dai pericoli; "Varrik costruttore dell'avamposto per 20 persone" è chiusa: archivio in `11`, e il 3 dic Davide ha detto che l'avamposto non serve);
- se Davide ha detto di aspettare le sue direttive;
- dal 7 dic (`02d`): chi porta i pesi scritto col nome, mai una negazione sui pesi; "using none of your alien pieces" per chi costruisce; un oggetto alieno usato fuori dallo zaino che ci torna nello stesso blocco; dentro la nave la struttura (corridoio per corridoio, stanza per stanza).
- dall'11 dic lo script vede una parte delle righe qui sopra (negazione sui pesi, "using none of your alien pieces" per chi è in `PEZZI_ALIENI`, ritorno nello zaino). **Tutto ciò che resta a mano è nella lista di controllo `02a`, parte B**: si spunta blocco per blocco dopo lo script.

## Lo script
Dal 14 dicembre 2026 il codice sta in **`09c`** (copia esatta di `/home/claude/work/check.py`), perché questo documento con il codice dentro superava la lettura intera. In una sessione nuova si ricopia il blocco di `09c` per intero in `check.py`, poi `python3 check.py` (deve dire "AUTOTEST OK") e `python3 check.py confronta 09c-script-check-py.md`. Ogni volta che lo script cambia, `09c` si ricarica nello stesso giro.

Uso (dall'11 dicembre):
- in una sessione nuova si ricopia il blocco di `09c` per intero in `check.py`, poi `python3 check.py` (deve dire "AUTOTEST OK") e `python3 check.py confronta 09c-script-check-py.md`;
- a ogni batch: `check(P, turno='Evening', dove={"Durin": "Inside Crashed UFO", "Iris": "Volcanic Mouth", ...}, sonno={"Nymeris": "veglia al disco"})`, con `P = {"Durin": "testo", ...}`; `dove` viene dal controllo del mondo; in `sonno` va solo un'eccezione già detta a Davide; `assenti=[...]` se cambiano gli abitanti fuori zona;
- i blocchi da consegnare si stampano con `print(stampa(P, 'Evening'))`; un blocco sostitutivo con `stampa(P, 'Evening', solo=["Julia"])`;
- gli orari dei documenti: `python3 check.py ora`, e prima di caricare un documento `python3 check.py orari file.md`.

**Aggiornamento dell'11 dicembre, pomeriggio** (l'11 dicembre 2026 alle 15:54): regola della Light Glass 🗣 (14:57-15:00). Il segno d'effetto è il calore ("heat bloom", "orange glow", "warm or cold", "heat"); REGOLA se a un'elfa si scrive il buio reso chiaro; NOTA se manca "Use your Light Glass plate to see"; lista ELFI. Autotest: 27 casi.

## Storia fino alla notte dell'11 dicembre
Le sezioni dal 22 novembre alla notte dell'11 dicembre (aggiunte e riallineamenti, col perché di ogni controllo e le righe volute di allora) sono state spostate parola per parola in **`09b`** l'11 dicembre alle 12:15: questo documento aveva superato i 45 mila caratteri. Regole d'uso che restano valide:
- un BLOCCO SONNO non si consegna; un'eccezione passa solo da `sonno={}` e solo se è già stata detta a Davide; la riga "SONNO:" si copia in cima a ogni batch che non è un Pre-dawn;
- una riga REGOLA non si marca mai "voluta" senza rileggere la regola a cui si riferisce, e una riga voluta si dice a Davide alla consegna;
- quando un batch viene rifatto più volte, il file del batch è l'unica fonte dei testi;
- in una sessione nuova lo script si ricopia per intero da qui e si confronta prima del primo batch.

## Riallineamento dell'11 dicembre, giorno (11:42, orologio)
Chiesto da Davide 🗣 (11:19-11:24: "il livello di controllo… deve essere sempre maggiore, non regredire"; "prompt efficaci e che siano controllati prima di essere dati"). Lo script qui sopra è uguale a `/home/claude/work/check.py` (copiato con un programma e ricontrollato con `confronta`). La copia di prima è in `work/check-backup-1127-del-11.py`.
- **Perché**: l'11 dicembre le regole c'erano ma non sono state applicate (Light Glass senza effetto per tre turni, un'elfa due volte nella nebbia, tre blocchi con un ordine solo, un viaggio da solo con altro nella frase). Ciò che una macchina può vedere lo deve vedere la macchina; il resto sta nella lista `02a`.
- **Controlli nuovi**: l'elenco è in "Cosa controlla". In breve: parole che limitano e limiti del narratore; artefatti (effetto, ritorno nello zaino, nome intero, niente misure, Ray Gun a mano nuda); pezzi alieni di chi costruisce; posizioni e confini delle zone; viaggio da solo; abitanti fuori zona o partiti; sonno mancato nel proprio turno di sonno.
- **Parametri nuovi**: `dove` (zona di ogni personaggio), `assenti` (abitanti fuori zona; se manca vale `ASSENTI`).
- **Costanti da tenere aggiornate** (in cima allo script): `ORDINE` e `NOMI` (ordine dell'app e nomi interi), `ABITANTI`, `ASSENTI` (oggi King e Krystil), `PARTITI` (oggi Lollino, Gundren, Bobo, Labrador), `ESECUTORI`, `CATFOLK`, `PEZZI_ALIENI` (oggi Baldrik e Julia: va allargato a chi torna a casa con artefatti nello zaino e si mette a costruire), `EFFETTI` e `RITORNO` (artefatti), `_CONFINI` (confini delle zone, da `01`).
- **Funzioni nuove**:
  - `stampa(P, turno)`: i blocchi pronti da consegnare, nell'ordine dell'app, con nome intero, turno, casella e conteggio; i testi non si ricopiano più a mano;
  - `adesso()` e `controlla_orari(file)`: l'ora dall'orologio per le intestazioni, e il controllo che nelle prime righe di un documento non ci siano orari nel futuro (l'errore degli orari a stima è tornato il 7, l'11 notte e l'11 mattina);
  - `autotest()`: 22 esempi sbagliati che devono far scattare ognuno il suo controllo, più un gruppo di blocchi buoni che deve passare. Si lancia in ogni sessione nuova: se fallisce, lo script non è affidabile;
  - `confronta(documento)`: dice se la copia in questo documento è uguale allo script.
- **Righe finali**: REGOLE ora rimanda a `02a`; alla Midnight escono i promemoria CONSIGLIO e NOTTE; al Morning e al Noon il promemoria MATTINA (lista delle attese a Davide); al Pre-dawn la riga DELEGHE ricorda che gli abitanti dormono.
- **Prova sui batch dell'11 dicembre**: sul Noon avrebbe segnalato la Light Glass e la Mist Stone senza effetto (Aeryth, Nymeris); sul Morning Julia senza "using none of your alien pieces"; sull'Afternoon il viaggio di Nyx con altro nella frase (detto a Davide prima del calcolo delle 14).
- **Da non marcare "volute" senza rileggere la regola**: vale come sempre (3 dicembre). Una riga voluta si dice a Davide alla consegna.

## Riallineamento dell'11 dicembre, pomeriggio (12:15, orologio)
Dopo il brainstorming di Davide sulle missioni 🗣 (11:48-12:05: "anche se è una missione di raccolta… stia attento a pericoli"; "il turno si può un pochino riempire"; "se ha fatto fallire il salto lo sai tu… tu sai meglio di me… voglio che sia un lavoro ben fatto"). Le regole sono in `02e` §28-30 e, in breve, in `02a` (B7 e parte H). La copia di prima dello script è in `work/check-backup-1142-del-11.py`.
- **Viaggi** (`02e` §29: un salto costa il cammino fino al confine):
  - riga REGOLA nuova: raccolta o lavoro dentro la frase del viaggio (parole come gather, collect, pick up, hunt, dig, fill, search, look for, forage, harvest, snares, skin, scrape, fish);
  - la riga delle raccolte lungo la strada prende anche "along the way", "on your way", "en route", "as you pass", "while traveling";
  - "il viaggio non è nella prima frase" ora distingue: salto come ultima frase (lavoro prima del salto: riesce dove il confine è vicino, si usa dicendolo a Davide) e viaggio in mezzo al blocco (ciò che sta dopo slitta);
  - "viaggio da solo con altro nella frase" non è più una riga REGOLA ma una **nota**: va bene ciò che non costa tempo (che cosa si porta, "taking first" di cose già pronte, come ci si muove, che cosa si osserva). ❓ Prova in corso: Nyx, Afternoon dell'11. Se il confine non viene passato, torna una riga REGOLA;
  - chi è fuori casa e viaggia nel blocco non deve cominciare con "Staying in".
- **Attenzione ai pericoli** (`02e` §28 e §30): nota per ogni blocco di chi è fuori casa, o in viaggio, che non ha parole di attenzione (`ATTENTI`: danger, unseen, ambush, alert, senses, smell, nose, hearing, night vision, heat bloom, shield, cover, watch, hidden, clear of, wide of, caution, carefully). Nelle zone di `ZONE_CORTE` (Volcanic Mouth, Cliffs Foot, Overlook Plateau, Wild Shore, Bright Jungle) chiede la forma corta; in tutte le altre, pericolose o mai viste, la forma piena. Un blocco di sonno non la fa scattare.
- **Costanti nuove da tenere aggiornate**: `ZONE_CORTE` (quando una zona diventa conosciuta e tranquilla, o smette di esserlo), `ATTENTI`, `LAVORO_IN_VIAGGIO`.
- **Autotest**: 27 casi. 23 esempi sbagliati che devono bloccare, 3 note che devono comparire senza bloccare (viaggio da solo con "taking first"; salto verso una zona pericolosa senza parole di attenzione; raccolta in una zona conosciuta senza parole di attenzione) e un gruppo di blocchi buoni che deve passare.
- Il promemoria REGOLE cita anche `02e`.
- **Prova sull'Afternoon dell'11** (testi incollati): nessuna riga REGOLA; note per il viaggio di Nyx ("taking first") e per quattro blocchi con posto libero.

## Riallineamento del 14 dicembre (11:19, orologio)
- **Perché**: all'Afternoon del 14 i blocchi della squadra dell'UFO, tolto il sonno, erano rimasti mezzi vuoti e Durin faceva solo segni col gesso e richieste. Lo script lo vedeva, ma come NOTA, e la nota è passata (🗣 10:46: "Hai delle Direttive?"). In più la riga INVENTARIO veniva filtrata via con grep, e un blocco nuovo di Durin rifaceva una cella per l'elettrolisi che c'era già. Cause e lezioni in `07zzp` e in `02a` (A6, A8, B6).
- **Copia di nuovo uguale allo script** (ora in `09c`): dal pomeriggio dell'11 le modifiche del 12 e del 13 (Vera in `ORDINE`, `stampa` con le caselle, Light Glass, Repel Stones e altre) non erano state ricopiate qui. Adesso il blocco è copiato con un programma da `/home/claude/work/check.py`; la copia di prima dello script è `work/check-backup-1052-del-14.py`.
- **Controlli nuovi**: turno non pieno e blocco senza un lavoro che produce, come REGOLE (vedi "Cosa controlla"); la frase dei pezzi alieni è "keeping your alien pieces in your pack" (o "keeping them packed there").
- **Corretto**: la prima versione del controllo sulle deleghe aveva un'espressione che si bloccava (minuti senza risposta); riscritta senza `re.I` e con gli spazi obbligatori.
- **Autotest**: 29 casi (due nuovi: Varrik con un ordine solo, il Durin delle 10:44 col solo gesso).
- **Prova sui batch del 14**: avrebbe fermato i cinque blocchi rattoppati delle 10:42 e il Durin delle 10:44; il batch consegnato alle 11:10 passa tutto. Non vede invece che una cosa esiste già: quello resta alla rilettura di `12` e `15` (`02a` B2).
- **Uso**: le righe REGOLE, ATTESE e INVENTARIO in fondo all'uscita non si filtrano mai.
