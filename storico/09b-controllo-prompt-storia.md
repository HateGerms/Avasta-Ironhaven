# Avasta – Controllo dei prompt: storia dello script (09b)

Nato l'11 dicembre 2026 alle 12:15 (orologio): le sezioni qui sotto stavano nel documento `09` e sono state spostate **parola per parola**, senza togliere niente, perché `09` aveva superato i 45 mila caratteri. Lo script in uso, che cosa controlla e come si usa stanno in `09`; qui c'è il perché di ogni controllo nato fra il 22 novembre e la notte dell'11 dicembre, con le righe "volute" di allora. "Il blocco qui sopra" in queste sezioni vuol dire lo script che sta in `09`.

## Aggiunte del 22-24 novembre
- Dopo la riga finale ("TUTTO OK" o "DA RIVEDERE") lo script stampa il promemoria **"ATTESE: rileggere il documento 10 (cose in attesa)"**: ciò che scade nel turno va in un prompt, dentro un ordine di lavoro, con etichetta e posto.
- Righe "REGOLA" volute, da non correggere: "north" e "south" nei viaggi con il nome della zona; "east wall" e "western hull" (etichette del narratore); "sleep" fuori dal Pre-dawn quando il turno di sonno è spostato (chi ha vegliato di notte). Dal 7 dic i viaggi col nome della zona, "east wall" e "western hull" non vengono più segnalati: vedi in fondo.
- I due punti non sono ammessi nei prompt: lo script li segnala come carattere vietato.
- Quando un batch viene rifatto più volte, lo script del batch (`work/…py` o `work/…json`) resta l'unica fonte dei testi: i blocchi si ristampano da lì, non si ricopiano a mano.

## Aggiunta del 3 dicembre: il sonno blocca il batch
Nata dal richiamo di Davide delle 21:55 del 3 dic ("mi sembrava che avessimo stabilito che ci fosse un'ora prestabilita per andare a dormire… Come possiamo fare in modo che tu non sbagli più?"). Il 3 dicembre lo script aveva segnalato ogni "sleep" fuori dal Pre-dawn e Claude aveva marcato le righe come "volute" senza rileggere `02b` e senza dirlo a Davide: cinque personaggi e abitanti a letto all'Evening o per tutta la Midnight senza un motivo valido.
- **Un "sleep", "rest" o "nap" fuori dal Pre-dawn non è più una riga "REGOLA" che si può marcare "voluta": è un "BLOCCO SONNO" e il batch non si consegna.**
- Passa solo se il personaggio è scritto in `sonno={nome: motivo}`, e ci si scrive **solo un'eccezione già detta a Davide in chat, prima della consegna**. Eccezioni ammesse (`02c` §15): veglia al disco o missione importante, chi ha vegliato la notte, abitante davvero sfinito, esecutore sfinito dopo un traino.
- Lo script stampa la riga **"SONNO:"** ("regola rispettata" oppure l'elenco delle eccezioni col motivo): **va copiata in cima a ogni batch che non sia un Pre-dawn**, così un'eccezione non è mai silenziosa.
- Lo script stampa anche **"REGOLE: rileggere 02b e 02c"**: la sezione sul sonno e le direttive si rileggono prima di ogni batch, come il documento `10` (dal 7 dic insieme a `02d`).
- La riga del 22-24 novembre qui sopra ("sleep fuori dal Pre-dawn quando il turno di sonno è spostato" fra le righe volute) è **superata**: anche quel caso passa dall'eccezione dichiarata.
- Parole controllate: rest, rests, resting, sleep, sleeps, sleeping, nap, to bed, night off. Il sonno dato a un abitante con altre parole resta al controllo a mano: **anche gli abitanti seguono la regola** (il 3 dic King era stato mandato a dormire all'Evening).

## Aggiunte del 3 dicembre, notte (revisione delle regole, documenti `02c` e `11`)
- **"SONNO SENZA LAVORO"**: un prompt fatto della sola frase di sonno viene segnalato; davanti alla frase di sonno va una cosa breve e utile (`02c` §15).
- Righe "REGOLA" nuove:
  - appellativi ("my King": nessuna voce che parla);
  - vincoli generici senza effetto ("report anything unusual", "wake X if", "warning X of any…");
  - "equip yourself";
  - "reading the wind" senza "shimmer" (chi mira legge vento, luce e tremolio dell'aria).
- Promemoria finale: "REGOLE: rileggere 02b e 02c".
- Resta a mano, perché lo script non lo vede:
  - arma nuova con chi la porta e quanto pesa;
  - colpi con quanti addosso;
  - uno per roccia davanti al disco;
  - armi a perdere che coprono tutte le figure;
  - consiglio alla Midnight quando c'è un progetto;
  - una delega a ogni abitante presente (dal 7 dic lo script stampa gli abitanti mai nominati).

## Riallineamento del 4 dicembre (00:10)
- Il blocco dello script qui sopra era **la copia esatta di `work/check.py`** com'era usato dal Pre-dawn del 4. Dal 7 dicembre il blocco è la versione nuova (vedi in fondo).
- **Tolto il controllo "true at 600 meters"**: era nato con la proposta "700 metri", ritirata da Davide il 3 dic alle 23:01 ("Tariamo quelli che abbiamo già ad Ironhaven"). Un'arma si tara alla distanza vera del bersaglio (`02c` §16); il controllo resta a mano.
- I messaggi "BLOCCO SONNO" e "SONNO SENZA LAVORO" ora rimandano a `02c` §15, dove sta la regola.
- Uso con più eccezioni: `check(P, "Morning", sonno={"Julia": "Lollino sfinito dopo due notti di lavoro"})`. Per un blocco comune a due personaggi la chiave è il nome del blocco ("Gromm+Drogath").
- **Promemoria nuovo, "INVENTARIO: rileggere il documento 12"** 🗣 (4 dic, 00:03: "Dobbiamo sempre sapere cosa è stato costruito, cosa fa e dove"): l'inventario del costruito si rilegge prima di ogni batch e si aggiorna dopo ogni giro di resoconti, come il documento `10`.

## Riallineamento del 7 dicembre (14:20)
Fatto nella revisione chiesta da Davide il 7 alle 14:02 ("controlla tutti i documenti… non perdere dati, ottimizza").
- ❌ **Trovato un errore**: lo script ricreato il 6 dicembre in una sessione nuova (`work/check.py`) non era la copia esatta di questo documento. Mancavano i tre promemoria finali (REGOLE, ATTESE, INVENTARIO) e la frase "riga da scrivere a Davide in cima al batch" accanto a "SONNO". Dal 6 al 7 i batch sono passati da una copia più povera. **Rimedio**: quando lo script si ricrea, si copia il blocco qui sopra per intero e si confronta con questo documento prima del primo batch.
- **Controlli nuovi**, tutti righe "REGOLA" da leggere (possono essere volute):
  - **ordine insicuro** ("try to", "see if", "if you can", "attempt to", "if possible"): le istruzioni del progetto vogliono ordini dati con sicurezza, mai "vedi se riesci";
  - **colpi senza "armor piercing"** (rounds, cartridges, bullets, ammunition): direttiva di Davide, solo colpi armor piercing;
  - **viaggi**: "go north" o "go south" senza il nome della zona; il viaggio non nella prima frase; altre frasi dopo il viaggio, che slittano al turno seguente (01 e istruzioni del progetto);
  - **abitante e oggetto alieno nella stessa frase** (Kacia, Aron, Krystil, Arzazi, Lollino, King, Gundren, Midfinger con Ray Gun, alien weapons, artifacts, floating plates, Untrue Mirror, Light Glass, Talking Stone, power cells, devices): 🗣 gli oggetti alieni li tengono solo i nostri nove (`02c` §20); i materiali da costruzione no, quelli sono di tutti;
  - **oggetto alieno e contenitore** (chest, crate, shelf, sack, box) **senza "pack"** nella stessa frase: 🗣 il bottino va nello zaino, il narratore dimentica i contenuti (`02c` §19-20);
  - **esecutore** (Gromm, Drogath) **e animale velenoso**: niente cattura di animali vivi, niente lavoro di fino o pericoloso (`02c` §20);
  - **fosse del carbone** ("charcoal pits", "make charcoal"): 🗣 aperte l'ultima volta la sera del 7 (`02c` §20); l'apertura dell'ultimo carico è slittata al Morning dell'8 ed è una riga voluta. "Charcoal filter" non viene segnalato.
- **Non più segnalati**: "Western Overhang Forward Camp" (etichetta del narratore, nella zona di casa), "western hull", "east wall", e "go north to" o "go south to" seguiti dal nome della zona (Overlook Plateau, UFO Crash Site, Cliffs Foot, Volcanic Mouth).
- **Righe di batch nuove** (per un batch di almeno 5 blocchi):
  - "PERSONAGGI senza blocco" (per i blocchi comuni la chiave unisce i nomi col +: "Nymeris+Aeryth+Drogath");
  - "DELEGHE", con gli abitanti mai nominati nel batch (🗣 12:03: "accertati che ci siano le deleghe a tutti, compreso King e Krystil"). Lo script vede solo il nome: che ognuno abbia una cosa esatta da fare resta a mano.
- Prova fatta sull'Afternoon del 7 consegnato: due righe "REGOLA" volute (Gromm schiaccia gli scorpioni del fallback tube, morti nel secchio per Kacia; Aeryth dà a Baldrik i pezzi alieni della sua cassa, e il blocco di Baldrik dice "into your own pack"), "DELEGHE: tutti gli abitanti sono nominati".

## Aggiunta del 7 dicembre, sera (dopo le 20:00)
- **Etichette nuove in `LABEL_OK`**: "West radial corridor", "North radial corridor", "East radial corridor", "South radial corridor". Sono i corridoi radiali della nave (Inside Crashed UFO, `12` §6), non direzioni di viaggio. Nella Midnight del 7 "West" era segnalato in Durin e Varrik; con la riga nuova non lo è più. Il blocco deve sempre cominciare con "Staying in Inside Crashed UFO".
- Righe volute nella Midnight del 7:
  - "Gundren" e "Ray Gun" nella frase di Drogath: eccezione di Davide delle 15:53 (un Ray Gun per Gundren);
  - "DELEGHE: King, Aron, Krystil": King fuori zona, Aron al campo lontano, Krystil partita a nord.
- **Un numero detto ad alta voce quando decide il turno dopo** ("count aloud to Durin the armor piercing rounds left…") non fa scattare la riga dei rapporti di routine, che guarda solo "tell X … how many". Resta a mano: si usa solo quando un numero decide il turno dopo e chi ascolta è nello stesso posto.
- Copia del blocco qui sopra fatta dallo script vero (`work/check.py`) con un programma, non a mano.

## Riallineamento dell'11 dicembre, notte (01:32; l'intestazione diceva 01:55, orario a stima)
Lo script qui sopra è di nuovo uguale a `/home/claude/work/check.py`. Cambiamenti rispetto al 7 dicembre:
- `NOSTRI` comprende **Nyx** (il gatto, decimo personaggio, dal 10 dicembre);
- `ABITANTI` senza **Lollino** (partito il 10 dicembre alle 15:34). 🗣 L'11 all'01:23 si va a riprenderlo a Cliffs Foot: se torna, va rimesso in `ABITANTI`;
- `CATFOLK` e `SONNO_DI` (regola fissa dell'11 dicembre, 00:48-00:49; `02d` §24): i catfolk dormono al Morning e lavorano al Pre-dawn.
  - Al Pre-dawn, se il blocco di un catfolk ha parole di sonno, esce la riga "REGOLA: … non dorme al Pre-dawn".
  - Al Morning il suo sonno non blocca il batch: va nella riga "SONNO" come eccezione da scrivere a Davide.
  - Ogni catfolk nuovo si aggiunge a `CATFOLK`.
