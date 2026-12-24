# Avasta – Punteggio dei turni (14)

Nato l'11 dicembre 2026 alle 11:48 (orologio), nel lavoro chiesto da Davide 🗣 (11:19: "il livello di controllo che dovrebbe esserci e il livello di successo del prompt deve essere sempre maggiore, non regredire").

**Allineato il 23 dicembre 2026 alle 06:56 (orologio)**: le righe dal Noon del 21 al Morning del 23, dai registri `07zzzu`-`07zzzzzd`. Totale: 720 pieni su 808 blocchi.

Allineamenti di prima: 16 dicembre alle 21:16, 17 dicembre alle 06:57, 18 dicembre alle 06:47, 19 dicembre alle 06:58, 21 dicembre alle 06:49 (le copie sono nella cartella di lavoro).

**A che cosa serve**: dire coi numeri se i prompt riescono di più o di meno, e da dove vengono gli errori. Il racconto dei turni resta nei registri (`07…`); qui c'è una riga per turno.

Legenda: ✅ confermato nei resoconti · 🗣 detto da Davide · ❓ da verificare · 💡 proposta di Claude · 📜 parole del narratore.

## Come si compila
- Dopo l'ultimo resoconto di un turno: una riga nella tabella e **una riga a Davide** nel bilancio del turno ("Punteggio: 8 pieni, 2 con difetto…").
- Un voto per blocco:
  - **Pieno**: tutti gli ordini eseguiti e il risultato è quello voluto.
  - **Con difetto**: ordini eseguiti, ma una cosa è andata diversa dal voluto, per come era scritto il blocco o per come l'ha letto il narratore.
  - **Parziale**: almeno un ordine non eseguito.
  - **Fallito**: la cosa principale non è riuscita, o c'è stata una perdita.
  - **Senza istruzioni**: il blocco non è entrato (prima riga del resoconto: "with no instructions").
- Le novità del mondo (un odore, un animale, una notizia) non sono difetti: vanno nel registro.
- Ogni difetto ha una causa, con una lettera:
  - **A** una regola che c'era e non è stata applicata;
  - **B** controllo del mondo mancato: un attrezzo, un posto o una scorta che non c'era;
  - **C** parole che il narratore ha letto in un altro modo;
  - **D** un limite del narratore.
- **A e B dipendono solo da Claude: devono andare a zero.** Rimedi: lo script (`09`) e il controllo del mondo scritto nel registro prima dei blocchi (`02a`, A3).
- **C** si cura coi modelli collaudati (`02a`, parte E): una frase letta male si cambia subito, e quella nuova entra fra i modelli dopo un ✅.
- **D** non entra mai nei prompt: si cambia strada (altre mani, altro posto, altro mezzo).
- Per ogni difetto si scrive il rimedio o la regola che ne è nata, e dove sta.

## Tabella
I turni del 10 dicembre sono contati dai segni messi in testa a ogni resoconto nei registri (`07zx`, `07zy`, `07zz`): il conto può essere un po' generoso. Dall'11 dicembre il conto è fatto sul contenuto.

| Turno | Pieni | Con difetto | Parziali | Falliti | Senza istruzioni |
|---|---|---|---|---|---|
| 10 dic, Afternoon | 6 | 1 | 1 | 2 | 0 |
| 10 dic, Evening | 9 | 1 | 0 | 0 | 0 |
| 10 dic, Midnight | 7 | 3 | 0 | 0 | 0 |
| 11 dic, Pre-dawn | 7 | 3 | 0 | 0 | 0 |
| 11 dic, Morning | 9 | 1 | 0 | 0 | 0 |
| 11 dic, Noon | 6 | 4 | 0 | 0 | 0 |
| 11 dic, Afternoon | 8 | 2 | 0 | 0 | 0 |
| 11 dic, Evening | 8 | 0 | 2 | 0 | 0 |
| 11 dic, Midnight | 7 | 0 | 3 | 0 | 0 |
| 12 dic, Pre-dawn | 10 | 0 | 0 | 0 | 0 |
| 12 dic, Morning | 6 | 0 | 3 | 0 | 1 |
| 12 dic, Noon | 8 | 0 | 2 | 0 | 0 |
| 12 dic, Afternoon | 9 | 1 | 0 | 0 | 0 |
| 12 dic, Evening | 8 | 2 | 0 | 0 | 0 |
| 12 dic, Midnight | 9 | 1 | 0 | 0 | 0 |
| 13 dic, Pre-dawn | 10 | 0 | 0 | 0 | 0 |
| 13 dic, Morning | 10 | 0 | 0 | 0 | 0 |
| 13 dic, Noon | 8 | 2 | 0 | 0 | 1 |
| 13 dic, Afternoon | 6 | 5 | 0 | 0 | 0 |
| 13 dic, Evening | 9 | 2 | 0 | 0 | 0 |
| 13 dic, Midnight | 9 | 2 | 0 | 0 | 0 |
| 14 dic, Pre-dawn | non letto | | | | |
| 14 dic, Morning | 11 | 0 | 0 | 0 | 0 |
| 14 dic, Noon | 9 | 2 | 0 | 0 | 0 |
| 14 dic, Afternoon | 8 | 0 | 3 | 0 | 0 |
| 14 dic, Evening | 10 | 1 | 0 | 0 | 0 |
| 14 dic, Midnight | 11 | 0 | 0 | 0 | 0 |
| 15 dic, Pre-dawn | non letto | | | | |
| 15 dic, Morning | 8 | 2 | 1 | 0 | 0 |
| 15 dic, Noon | 11 | 0 | 0 | 0 | 0 |
| 15 dic, Afternoon | 9 | 0 | 2 | 0 | 0 |
| 15 dic, Evening | 11 | 0 | 0 | 0 | 0 |
| 15 dic, Midnight | 9 | 0 | 2 | 0 | 0 |
| 16 dic, Pre-dawn | 11 | 0 | 0 | 0 | 0 |
| 16 dic, Morning | 11 | 0 | 0 | 0 | 0 |
| 16 dic, Noon | 9 | 0 | 2 | 0 | 0 |
| 16 dic, Afternoon | 11 | 0 | 0 | 0 | 0 |
| 16 dic, Evening | 11 | 0 | 0 | 0 | 0 |
| 16 dic, Midnight | 11 | 0 | 0 | 0 | 0 |
| 17 dic, Pre-dawn | 11 | 0 | 0 | 0 | 0 |
| 17 dic, Morning | 9 | 0 | 2 | 0 | 0 |
| 17 dic, Noon | 11 | 0 | 0 | 0 | 0 |
| 17 dic, Afternoon | 10 | 0 | 1 | 0 | 0 |
| 17 dic, Evening | 9 | 0 | 2 | 0 | 0 |
| 17 dic, Midnight | 10 | 0 | 1 | 0 | 0 |
| 18 dic, Pre-dawn | 11 | 0 | 0 | 0 | 0 |
| 18 dic, Morning | 10 | 0 | 1 | 0 | 0 |
| 18 dic, Noon | 11 | 0 | 0 | 0 | 0 |
| 18 dic, Afternoon | 9 | 0 | 1 | 1 | 0 |
| 18 dic, Evening | 11 | 0 | 0 | 0 | 0 |
| 18 dic, Midnight | 11 | 0 | 0 | 0 | 0 |
| 19 dic, Pre-dawn | 11 | 0 | 0 | 0 | 0 |
| 19 dic, Morning | 10 | 0 | 1 | 0 | 0 |
| 19 dic, Noon | 11 | 0 | 0 | 0 | 0 |
| 19 dic, Afternoon | 11 | 0 | 0 | 0 | 0 |
| 19 dic, Evening | 9 | 0 | 2 | 0 | 0 |
| 19 dic, Midnight | 10 | 0 | 1 | 0 | 0 |
| 20 dic, Pre-dawn | 11 | 0 | 0 | 0 | 0 |
| 20 dic, Morning | 11 | 0 | 0 | 0 | 0 |
| 20 dic, Noon | 9 | 0 | 2 | 0 | 0 |
| 20 dic, Afternoon | 11 | 0 | 0 | 0 | 0 |
| 20 dic, Evening | 11 | 0 | 0 | 0 | 0 |
| 20 dic, Midnight | 10 | 0 | 1 | 0 | 0 |
| 21 dic, Pre-dawn | 11 | 0 | 0 | 0 | 0 |
| 21 dic, Morning | 11 | 0 | 0 | 0 | 0 |
| 21 dic, Noon | 10 | 0 | 1 | 0 | 0 |
| 21 dic, Afternoon | 10 | 0 | 1 | 0 | 0 |
| 21 dic, Evening | 11 | 0 | 0 | 0 | 0 |
| 21 dic, Midnight | 8 | 0 | 2 | 1 | 0 |
| 22 dic, Pre-dawn | 10 | 0 | 1 | 0 | 0 |
| 22 dic, Morning | 11 | 0 | 0 | 0 | 0 |
| 22 dic, Noon | 9 | 0 | 2 | 0 | 0 |
| 22 dic, Afternoon | 11 | 0 | 0 | 0 | 0 |
| 22 dic, Evening | 11 | 0 | 0 | 0 | 0 |
| 22 dic, Midnight | 9 | 0 | 2 | 0 | 0 |
| 23 dic, Pre-dawn | 11 | 0 | 0 | 0 | 0 |
| 23 dic, Morning | 9 | 0 | 2 | 0 | 0 |
| **Totale (808 blocchi)** | **720** | **35** | **47** | **4** | **2** |

## Che cosa è andato storto, turno per turno
**10 dicembre, Afternoon** (`07zx`)
- Drogath e Durin, falliti (D): le lastre del nucleo non si alzano (📜 "The plates are immovable"). Era il terzo tentativo. Rimedio: lasciate; 💡 una cosa rifiutata due volte dal narratore non si riprova una terza, si porta a Davide con un'altra strada (da proporre).
- Iris, parziale (B e C): regolatore montato ma 📜 "jerk and stall" (pezzo fatto sul posto con ciò che c'era); Arzazi non ha fatto il nastro, le ha dato i materiali. Rimedio: braccio bilanciato all'Evening ✅; regola `02d` §23 (in officina, con gli attrezzi giusti).
- Baldrik, con difetto (B): due giunti d'argilla gocciolano, il galleggiante scatta. Stessa regola.

**10 dicembre, Evening** (`07zy`)
- Iris, con difetto (D): il regolatore tiene le variazioni piccole, non lo sbalzo del forno ad arco che si spegne. Rimedio possibile: avviso dalla terrazza prima di accendere o spegnere il forno (in `10`).

**10 dicembre, Midnight** (`07zz`)
- Nyx, con difetto (C e B): lacci non rimessi (non era scritto); pelli rimaste crude (📜 "without any fire, sunlight, wood ash, or salt"). Rimedio: sale e sole ordinati con le parole del narratore ✅ (Morning e Noon dell'11).
- Iris, con difetto (B): la "motorized bench" non era una mola; ha improvvisato un disco di lappatura. Rimedio: una mola vera è fra le cose da costruire (`10`).
- Baldrik, con difetto (B e A): in casa non c'era un tornio vero, il regolatore a palle è rimasto grezzo; ha usato carbone avanzato perché l'ordine non diceva la forgia. Rimedio: tornio in costruzione dall'11 ✅; negli ordini "electric arc forges" (`02a`, F).

**11 dicembre, Pre-dawn** (`07zza`)
- Iris, Julia e Baldrik, con difetto (C): "set before Julia and Iris, one each" è stato letto come una lezione; le celle sono tornate nello zaino di Baldrik. Regola nata: mostrare non è dare, "give her one to keep in her own pack" nei due blocchi (`02d` §26; `02a`, B3).

**11 dicembre, Morning** (`07zzb`)
- Nymeris, con difetto (C): con "firing only at an alien clear of the green mist" ha sparato anche attraverso la nebbia; nessun danno. Rimedio: "outside the green mist where Aeryth and Durin stand… only where it stands outside the green mist" (Noon).
- Regole mancate senza danno, viste dopo con lo script nuovo (A): Julia senza "using none of your alien pieces"; Nyx senza "Staying in Wild Shore"; Light Glass e Mist Stone senza l'effetto.

**11 dicembre, Noon** (`07zzc`)
- Julia e Baldrik, con difetto (C, poi D): la domanda "what ambient energy it drinks and how" ha fatto rispondere il narratore con un limite (📜 "pre-charged power storage"). Lezione: anche una domanda sul come può dare un limite (`02d` §27; `02a`, B4). Studio del Ray Gun in pausa 🗣.
- Nymeris, con difetto (C): con "beside Drogath's shield, outside the green mist where Aeryth and Durin stand" è entrata di nuovo nella nebbia (📜 "right behind Aeryth"); nessun danno. Rimedio all'Afternoon: il posto in una frase sua, "always beside Drogath's shield, outside the green mist where Aeryth and Durin stand." Esito ✅ (Afternoon: 📜 "You stayed just outside the gray-green smoke right beside Drogath and his heavy push-shield").
- Aeryth, con difetto (A): la Light Glass nominata senza l'effetto; il narratore ha scritto 📜 "through your helm's optical lens", senza il calore. La frase "warm heat bloom" c'era dal 7 dicembre per i viaggi (`02d` §21) e non era nei blocchi di battaglia. Regola nata 🗣 (10:16-10:33): frasi d'effetto per ogni artefatto usato (`02d` §27), controllate dallo script.
- Blocchi poco sfruttati, visti dopo: nessun difetto nei resoconti, ma all'Afternoon dell'11 tre blocchi avevano uno o due ordini e 150-250 caratteri liberi (`02a`, B6).

**11 dicembre, Afternoon** (`07zzd`)
- Aeryth e Nymeris, con difetto (C): la Light Glass era ordinata col buio reso chiaro, che alle elfe non serve (🗣 14:57 "le elfe vedono già al buio"); nessun danno. Rimedio dall'Evening: "Use your Light Glass plate to see…" con il calore, e per le elfe solo il calore; lo script lo controlla.
- Pieni gli altri otto. Riuscito per la prima volta il viaggio di Nyx da solo con "taking first from…" nella frase del viaggio.

**11 dicembre, Evening** (`07zze`)
- Iris, parziale (A): il piattello aspettava il disco che Baldrik forgiava nello stesso turno (`02a` B2, "mai un lavoro che dipende da una consegna dello stesso turno"); alle griffe sono rimasti 75 minuti (📜 "too extensive to finish in the little time left"). Rimedio: alla Midnight le griffe da sole, alla fresatrice.
- Julia, parziale (B): ipoclorito ordinato "from the raw materials up" senza sapere la scorta di sale (`02a` B2, Scorte); 📜 "The bulk rock salt was completely gone except for small kitchen reserves", e l'elettrolisi è staccata al generatore est. Rimedio: Midnight cella nel laboratorio, Morning sale, Noon elettrolisi.
- Regola mancata senza danno (A): il batch della Midnight è stato consegnato senza rileggere `12` e `13b` (`02a` A2); l'ha notato Davide 🗣 (19:59); due blocchi sostituiti prima dell'ingresso.
- Pieni gli altri otto. Light Glass con la frase nuova: nessun calore scritto, ma non c'era niente di caldo da vedere (non conta come difetto).

**11 dicembre, Midnight** (`07zzf`)
- Baldrik, parziale (A): filettatura della vite madre ordinata senza ciò su cui poggia (📜 "the carriage had no gears, belts, or mechanical links to connect the spinning spindle to the moving carriage"). "Thread cutting" era nella lista del narratore, e Claude l'ha seguita senza chiedersi su che cosa poggia (`02a` I, "prima la base, poi la cima").
- Iris, parziale (B): griffe da fresare a una fresatrice che non va a motore (📜 "no drive motor, belt drive, or cutter arbor"); in `10` c'era dal 9 📜 "partially built milling machine", in `12` "✅ a mano". E il lotto era di nuovo troppo grande.
- Gromm, parziale (C): il terzo ordine ("When they need you no more…") non è scattato; nessun danno.
- Pieni gli altri sette: porta rotonda aperta, sei alieni, nessun ferito; cella elettrolitica e pemmican; Nyx in Volcanic Mouth.

**12 dicembre, Pre-dawn** (`07zzg`)
- Dieci pieni su dieci: è la prima volta. Riusciti i tre esami di artefatti (Delayed Metal sheet, Jumping Stone, Three-Sided Plate), le veglie a metà delle elfe, l'arrivo di Nyx al cancello con Arzazi che dormiva lì.

**12 dicembre, Morning** (`07zzg`)
- Julia, **senza istruzioni**: 📜 "has entered morning phase with no instructions". Il blocco consegnato alle 01:02 non è entrato nel gioco; senza blocco ha preparato la roba per andare al disco. Rimedio: prima di ogni calcolo si guarda che nessun personaggio abbia ancora il ⚠️ "Give the character new instructions!" (`02a` A8).
- Iris, parziale (A): in un turno alla cieca aveva accoppiamenti, filiera, maschio e viti (`02a` A10: un lavoro lungo a testa). Griffe accoppiate ✅, filiera solo iniziata.
- Baldrik, parziale (A): tre lavori di macchina in un turno alla cieca; albero portafrese e ruote grezze ✅, supporti della vite non fatti.
- Gromm, parziale (C): dopo "stay there breaking rock salt all shift" il ritorno ("At the end of the shift haul the full wagon home…") non è scattato: è rimasto al bacino col carro pieno. Rimedio: il ritorno in testa al blocco del Noon.
- Pieni gli altri sei. Nave: sette componenti intere col salvage, la Light Glass ha scritto il calore, nessun colpo sparato.
- Il batch del Noon è stato consegnato prima di avere tutti i resoconti (cronache arrivate dalle 09:26, calcolo alle 10:00): blocchi che reggono senza resoconti, poi lista intera rifatta alle 09:42.

**12 dicembre, Noon** (`07zzh`)
- Baldrik, parziale (B e A): la vite madre non è stata filettata perché in magazzino non c'era una vite corta filettata (📜 "without a proper pre-threaded master screw and matching nut in the bins"). Claude aveva scritto "the truest short steel feed screw from the stores" senza che un resoconto recente la nominasse, e per fare spazio aveva tolto il ripiego ("or one cut with Iris's screw plate"). Il metodo è accettato dal narratore (📜 "until you can build a proper geared linkage or find a threaded master screw"). Rimedio: all'Afternoon la vite corta e il dado si fanno con la filiera e il maschio di Iris; regola: il ripiego su una scorta incerta non si taglia mai per spazio.
- Julia, parziale (B): nessun motore finito, perché il filo di rame era quasi esaurito e il banco di trafilatura è senza motore. Il ripiego nel blocco ("drawing more copper wire first if the stores run short") è scattato: ha tirato filo a mano. Rimedio: Gromm al banco di trafilatura.
- Iris: pieno secondo la previsione detta a Davide ("fa le viti delle griffe e comincia fresa e piastra"): mandrino finito, kit iniziato. Un seguito aperto dichiarato prima non fa parziale.
- Pieni gli altri sette. Nave: nove pezzi interi e tre artefatti, Light Glass quattro stanze su quattro, nessun colpo. Lunetta e supporti fatti; sale, zolfo e tuberi consegnati.

**12 dicembre, Afternoon** (`07zzi`)
- Nyx, con difetto (C): il posto dove bevono capre e bestie da pelliccia non è uscito. Era una frase al participio ("smelling out where feral goats and fur beasts come to drink") dentro il secondo ordine; il narratore ha dato in cambio 📜 "the damp game trails". Nessun danno. Lezione: un'osservazione che serve va in una frase sua, con che cosa dire e a chi.
- Baldrik: pieno. Vite corta e dado fatti, accoppiamento accettato; il primo tratto della vite madre è 📜 "mostly cut out": la filettatura "section by section" è un lavoro di più turni, e il conto dei turni di `15` la dava finita all'Afternoon (era ottimista).
- Julia: piena, con un'attesa (la vernice del motore deve asciugare): entra in `10`.
- Pieni gli altri sette. Nave: discesa riuscita con un segnale solo (📜 "The foot of the shaft is held"), calata nell'ordine scritto, due droni abbattuti, nessun ferito, nebbia rispettata (📜 "straight at the targets outside the green fog"). Il seguito di Gromm è scattato ("When all the heavy copper wire is pulled").
- Due incollaggi sbagliati di Davide (il resoconto del Noon di Nyx; quello di Aeryth due volte): visti e detti subito.

**12 dicembre, Evening** (`07zzj`)
- Julia, con difetto (C): la domanda a Kacia su chi è sfinito è stata fatta (📜 "Are Aron or Arzazi exhausted, Kacia?"), ma la risposta non è scritta. Lezione: una domanda a un abitante va legata a un'azione che si vede ("send to sleep now whoever of Aron and Arzazi is worn out": Midnight).
- Durin, con difetto (C): la lettura della stanza oltre la porta è rimasta un gesto (📜 "reading the curving metal bulkheads and mapping the dark room beyond"), senza che cosa c'è. Stessa causa di Nyx all'Afternoon; la regola nuova (`02a` B4: un'osservazione in una frase sua, con che cosa dire e a chi) è delle 16:11, dopo la consegna di quel blocco. Alla Midnight: "tell the team aloud how many rooms there are, how they join and where an alien can hide in each".
- Pieni gli altri otto. Baldrik un turno avanti sul conto di `15` (vite madre filettata per intero); fresatrice a motore per la prima volta; il ritorno di Gromm è scattato ("until the wagon is full. Then haul…"); alla porta due alieni abbattuti, nessun ferito; il controllo della vernice per primo, col ripiego, ha reso tutto il turno di Iris.
- La prova della frusta di Gundren (non è un nostro blocco) ❌ anche con la nostra batteria: il piano della cattura è cambiato prima dei blocchi della Midnight.

## Analisi dell'11 dicembre, chiesta da Davide 🗣 (23:25: "Importante capire se hai dato ordini tu, o è stato il narratore a mostrarti la strada da seguire"; per esteso in `07zzf`)
- A casa (Iris, Julia, Gromm, Baldrik) 14 blocchi pieni su 24; negli ultimi due turni 5 parziali su 8. Nave e Nyx: nessun parziale in tutto il giorno.
- **Sul tornio la strada l'ha mostrata il narratore**: il tornio è nato dal suo 📜 "Without a proper lathe built yet", e a ogni turno Claude ha ordinato ciò che lui diceva mancare (📜 "a bit more boring and turning", poi 📜 "final pulley truing, chuck fitting, and thread cutting"). Di Claude solo la contropunta (riuscita) e la chiocciola. Il treno di ingranaggi non era nella lista del narratore e non è stato messo.
- **Gli altri errori sono ordini di Claude senza verifica**: piattello che aspettava un disco dello stesso turno; fresatrice senza motore; sale finito ("sale ✅" scritto in `15` senza resoconto); domanda sul Ray Gun che ha dato un limite; motore del tornio non nominato e smontato dal banco di trafilatura.
- **Causa comune**: nessuna lista completa di ciò che serve a un tornio che filetta, scritta prima del primo blocco.
- **Rimedi**: per ogni macchina o progetto la lista completa dei pezzi e l'ordine, scritta da Claude prima del primo blocco e mostrata a Davide; dal narratore le parole, non la lista; scorte e stato delle macchine solo dai resoconti, senza chiederli di continuo (🗣 12 dic, 00:35: "Questo non serve chiederlo di continuo però"), e con un ripiego nel blocco quando sono incerti; a Iris un lavoro di precisione per turno. 🗣 (00:39) "abbiamo tutte ste macchine senza motori. È una cosa che potresti avere sistemato molto tempo fa" ➜ programma un motore per ogni macchina.

## Che cosa dicono i numeri (quattordici turni, 140 blocchi)
- Pieni 108 su 140 (77 su 100). Falliti 2, tutti e due sulle lastre del 10 dicembre. Dall'Evening del 10 nessun fallito; due parziali all'Evening dell'11 e tre alla Midnight, tutti a casa.
- Cause dei 32 blocchi non pieni: **C 15**, **B 8**, **D 3**, **A 5**, più un blocco mai entrato nel gioco (e le regole mancate senza danno).
- La causa più frequente è **C**, le parole lette in un altro modo: per questo ci sono i modelli di blocco (`02a`, parte E).
- **B** è del 10 dicembre (attrezzi che non c'erano), dell'Evening dell'11 (la scorta di sale) e della Midnight dell'11 (la fresatrice senza motore): per questo il controllo del mondo si scrive nel registro prima dei blocchi, scorte comprese.
- Il Noon dell'11 ha 6 pieni perché dall'11 il conto è più severo. I quattro difetti non hanno fatto danni; due (Nymeris nella nebbia, la Light Glass senza effetto) erano cose già viste nei turni prima.
- Afternoon ed Evening dell'11 hanno 8 pieni a testa; la Midnight ne ha 7: la serie del traguardo riparte da zero. Il Pre-dawn del 12 ne ha 10, il Morning 6, il Noon 8, l'Afternoon 9, l'Evening 8: la serie è a tre, e la prima riga del traguardo è toccata per la prima volta. A e B sono a zero da due turni (Afternoon ed Evening: solo C).
- **B** al Noon del 12, due volte: scorte date per esistenti (una vite corta filettata, il filo di rame). Dove c'era il ripiego nel blocco il turno ha reso lo stesso (Julia); dove era stato tolto no (Baldrik).
- **A** è tornata nei turni alla cieca del 12: troppi lavori nello stesso blocco. Nei turni alla cieca al massimo due lavori di macchina, e il conto mette un pezzo finito per turno.
- All'Evening e alla Midnight dell'11 sono tornate A e B, tutte a casa e quasi tutte sul tornio (vedi l'analisi). All'Evening, una a testa: tutte e due regole già scritte in `02a` B2 (consegne fra personaggi nello stesso turno, scorte).

## Traguardo
- Almeno 8 pieni su 10 per tre turni di fila.
- Zero falliti, zero blocchi senza istruzioni.
- Cause A e B a zero.

**12 dicembre, Midnight** (`07zzk`, resoconti in `07zzk2`)
- Drogath, con difetto (A): il traino è rimasto vuoto (📜 "The rope remained still and unloaded") perché nel blocco di Varrik non c'era l'ordine di legare pezzi alla corda. Regola che c'era: "Mai far dipendere un lavoro da una consegna dello stesso turno" (`02a` B2), e un passaggio fra due personaggi va scritto nei due blocchi. Era previsto ("forse nessun traino"), ma è un ordine sprecato. Rimedio: un ordine che aspetta qualcosa da un altro personaggio entra solo se nel blocco dell'altro c'è l'ordine che lo manda, con le stesse parole; altrimenti un lavoro che non dipende da nessuno. 💡 Allo script: cercare "ties", "gives you", "hands you", "sends you" col nome di un altro personaggio e controllare il blocco di quello.
- Baldrik: pieno secondo la previsione detta a Davide (la chiocciola era un seguito aperto dichiarato prima).
- Funzionate le due correzioni dell'Evening: la domanda di Julia a Kacia legata a un'azione visibile ha avuto la risposta scritta (Aron sfinito, mandato a dormire); "tell the team aloud" ha fatto dire a Durin e Nymeris le stanze e il conto.
- Quattro turni di fila con almeno 8 pieni.

**13 dicembre, Pre-dawn e Morning** (`07zzl`, resoconti in `07zzl2a` e `07zzl2b`)
- Venti pieni su venti. Il regolatore a palle è fatto e provato sul tornio; la centrale è stata visitata; la calce è chiusa all'asciutto; le prove della cattura sono andate lisce alla terza.
- Aeryth al Pre-dawn: pieno, la lezione di Durin c'è nel resoconto di Durin (il suo comincia alle quattro).

**13 dicembre, Noon** (`07zzl`, resoconti in `07zzl3`): da qui 11 blocchi, con Vera Corvino.
- Vera, con difetto (A): campo di Wren Silkfoot vuoto e nessun ripiego per "non c'è nessuno"; poi è rimasta ferma. La regola c'era (`02a` B6). Voto rivisto da parziale dopo 🗣 (10:53) "Non è stato un errorone".
- Durin, con difetto (C): il terzo ordine (riportare Drone 43 al pianerottolo) è saltato dopo la presa e il salvage.
- Baldrik, **senza istruzioni** (probabile): 🗣 (10:56) "non sono riuscito a dare l ordine a tutti"; il suo resoconto comincia da ciò che gli dice Iris, senza pulegge né prova. Detto a Davide alle 11:05, nessuna smentita.
- Pieni gli altri otto: **Drone 43 preso vivo**, nessun ferito, due alieni abbattuti; secondo motore sul banco di trafilatura; staffa e leveraggio del regolatore.

**13 dicembre, Afternoon** (`07zzm`, resoconti in `07zzm2`)
- **Evento: terremoto alle 14:30 del gioco** in tutte e tre le zone dei nostri. Quattro blocchi con difetto per il terremoto, non per i prompt: Iris (centrale da spegnere invece delle misure), Julia (terzo motore finito ma non montato), Gromm e Baldrik (pulegge a mano, niente prova). Una causa nuova, **E (evento del mondo)**: non dipende da Claude e non entra nel traguardo di A e B.
- Vera, con difetto (B): i vasi del campo erano crudi (📜 "fragile gray clay vessels": andava letto). L'acqua non c'è, il resto sì (coltello, lancia, salto a Bright Jungle).
- Pieni gli altri sei: Drone 43 su dal pozzo e salvo nel terremoto (Aeryth), Repel Cart fatto e provato, lista dei mucchi detta da Durin, deleghe di Nyx.

**13 dicembre, Evening** (`07zzm`, resoconti in `07zzm3`)
- Vera, con difetto (B): sacca e corda fatte al buio (sacca rozza, 4 metri di corda su 10, niente frutta); i lavori fini andavano prima del tramonto. Salva dall'onda venuta dalla costa (secondo evento).
- Drogath, con difetto (B): l'alloggiamento del motore alieno non era nel corridoio radiale Sud ma nel vestibolo alto (📜 "already hauled up to the upper vestibule two days ago"); il posto l'aveva preso Claude da un documento vecchio.
- Pieni gli altri nove: **corrente tornata** alle 21:50 (riparazione della centrale in un turno: guarnizioni, cinghia nuova di Aron, malta di Julia, canale di Gromm); Repel Cart carico nel vestibolo alto; nessun ferito; tre deleghe di Nyx e giro del gas e delle crepe.

**13 dicembre, Midnight** (`07zzn`, resoconti in `07zzn2`)
- Vera, con difetto (B): corda di liane a poco più di otto metri sui dieci chiesti, fatta a tatto al buio. Il lavoro fine di notte per un'umana l'aveva dato Claude, il giorno stesso della lezione dell'Evening. Seconda tracolla e seconda lancia intera.
- Nyx, con difetto (B): Arzazi non ha confermato l'argilla nelle crepe (📜 "I need to work around the watch rotation and keep the sally-port secured"): gli era stato dato un lavoro lontano dal suo posto al cancello. Pieni il borsello del fuoco, i sacchetti e il taccuino di Aron, la concia di Kacia; lacci vuoti.
- Pieni gli altri nove: **uscita dalla nave** a UFO Crash Site col Repel Cart e Drone 43, nell'ordine di marcia scritto (il campo, scritto dopo il viaggio, slitta al Pre-dawn come dice la regola: non è un difetto); **regolatore provato sotto corrente** (Baldrik, Gromm); fresatrice col terzo motore e bobine del quarto (Julia); guardia alla centrale con una perdita trovata e chiusa, segni per la staffa (Iris); frana sgombrata (Gromm).

**14 dicembre, Pre-dawn**: resoconti non incollati (Davide dormiva): il turno non è contato.

**14 dicembre, Morning** (`07zzo`)
- Undici pieni: squadra a Volcanic Mouth col Repel Cart e Drone 43, stanza forte pronta, tornio che filetta, quarto motore acceso. Nota (C): Baldrik ha lasciato i pezzi alieni in camera con "using none of your alien pieces"; dal Noon la frase è "keeping your alien pieces in your pack" ✅.

**14 dicembre, Noon** (`07zzp`, resoconti in `07zzp2`)
- Julia, con difetto (A): la mola di arenaria non esiste (📜 "the volcanic rock around here is all hard basalt and dark glass"): ordinata da Claude senza un resoconto che la nominasse; e pezzi alieni lasciati sulla terrazza con "using none of your alien pieces".
- Nyx, con difetto (B nel registro): blocco corto, e il narratore ha riempito il resto del turno col riposo. Rimedio: il turno non pieno è una REGOLA dello script.
- Pieni gli altri nove: squadra a casa, Megalania abbattuta, Drone 43 chiuso, regolatore montato e tarato.
- Regole mancate senza danno (A), prima della consegna dell'Afternoon: blocchi mezzi vuoti dopo il cambio del sonno, Durin solo col gesso (🗣 10:44-10:46); rifatti prima del "Fatto". Rimedio: script (turno non pieno, lavoro che produce) e `02a` A8.

**14 dicembre, Afternoon** (`07zzq`, resoconti in `07zzq2`)
- Iris, parziale (A): tre lavori di precisione (secondo mandrino, primo mandrino sulla fresatrice, maschi e filiere); fatto a metà solo il mandrino. La regola c'era: un pezzo finito per turno (`02a2` I).
- Varrik, parziale (A): punte di lancia senza asta (regola "with its haft of …", `02a` B5) e lampada della stanza forte non fatta: conteggio del bottino e sei pezzi a mano non stanno in un turno. Rimedio: la regola del manico è nello script.
- Baldrik, parziale (fuori dai prompt ❓): ha eseguito il blocco di Durin insieme a lui (casella sbagliata? domanda a Davide alle 14:44). Ha trovato lo stagno con Durin.
- Julia piena: il terzo ordine (lamierini del 7 e dell'8) è a metà, ma era il seguito mentre asciuga la vernice: è la misura del turno.
- Pieni gli altri sette: Vera dentro Ironhaven, Megalania a Kacia, cassiterite trovata, contatto del chiavistello che suona, lampada da segnali, penicillina raccolta.

**14 dicembre, Evening** (fatti in `07zzr`; registro proprio da scrivere)
- Aeryth, parziale (B): in magazzino non c'erano campanelli pronti, quindi ne ha costruiti due e ha steso solo i cavi di ramo in Zone B. Claude aveva dato per esistente un pezzo che nessun resoconto nominava (`02a` B2).
- Pieni gli altri dieci: **primo stagno** (due lingotti), **regolatore che tiene con nessuno alla centrale**, occhialoni di Nyx, motori 5 e 6, scudi e lance ai tre abitanti, Doghdba e Zippy ai loro posti, lampade alla stanza forte e all'apron, Kacia magazziniera con quattro campate di scaffali, Roger curato. Gundren rientrato a Ironhaven.

**14 dicembre, Midnight** (fatti in `07zzr`; registro proprio da scrivere)
- **Undici pieni su undici.** Prima parola comune con Roger: **acqua** (faccia del triangolo sul Cubo); risponde ai segni con clic e fischi. Nymeris ha provato la penicillina su una piaga e poi medicato le altre. Nyx ha fatto da sé tutti e tre i lavori del corredo (lezione del 13-14: troppe deleghe al posto suo). Iris ha finito il ciondolo, Varrik tre elmi, Baldrik la mola d'allumina, Durin i minimi di magazzino con Kacia. La prova dei campanelli ha svegliato **Lollino in Room 2**: è tornato.

**15 dicembre, Pre-dawn**: resoconti non incollati (Davide dormiva); letto di riflesso dai resoconti del Morning. Non contato.

**15 dicembre, Morning** (`07zzr`)
- Baldrik, non fatto (❓ fuori dai prompt): il blocco del piombo era dentro, ma il narratore gli ha fatto portare la mola e i vasi al forno di mattoni e tenere il fuoco tutta la mattina. Causa probabile: un oggetto in attesa di cottura si porta via il suo autore se nessun abitante è nominato per il fuoco nello stesso blocco in cui nasce. Rimedio: la delega ad Aron entra nel blocco del Noon.
- Iris, parziale (A): tre lavori di precisione in un turno (ganasce, maschi e filiere, cassetta); mancano le misure piccole e l'incollaggio. Stessa regola mancata dell'Afternoon del 14 (`02a2` I): un pezzo finito per turno.
- Aeryth, parziale (C): strumento improvvisato e letture prese, ma senza scala, quindi i numeri non sono ripetibili. Nessun danno: il traguardo della centrale è comunque raggiunto.
- Pieni gli altri otto: **Alien Language Handbook e dieci parole**, secondo mandrino sulla fresatrice, sesto motore sull'alesatrice, area d'esame per Gundren, elmo di Vera, campanello della stanza forte, bauxite e magnesite sulla terrazza, Roger medicato e analizzato.
- Regola mancata senza danno (A): nei blocchi della notte e del mattino Claude ha scritto "forge hearth" invece di "at the electric arc forges", e Iris con Lollino ha acceso carbone di legna, contro la direttiva del 7 dicembre.

**15 dicembre, Noon** (`07zzr`; registro proprio da scrivere)
- **Undici pieni su undici**, il secondo turno perfetto di fila con undici blocchi (l'altro è la Midnight del 14). L'undicesimo, Vera, è stato letto dalla sua cronaca alle 13:29, dopo gli altri dieci.
- Fatti: **fusibili provati su ogni ramo del quadro** con un corto voluto e 18 di scorta (Julia); **80 libbre di piombo e sei lastre** (Baldrik); tre carichi di bauxite; dieci vasi fra olio, grasso ed emulsione (Kacia con Lollino); **il Brak** che traina blocchi di magnesite (Gromm); maschi e filiere finiti (Iris); settimo motore acceso (Varrik); Lollino che forgia per Kacia; e nelle crepe delle fumarole **salnitro, allume, gesso, sali amari e croste di zolfo** (Durin).
- Vera, pieno: acqua salata bevuta, sì e no sopra ogni campione (sì a salgemma e **nitrato di potassio**, no a verdure crude e zolfo crudo, indifferente alla potassa caustica), e sei parole d'azione nuove (mangiare, bere, dare, prendere, camminare, contare) scritte nell'Handbook.
- Regola mancata senza danno (A): Aeryth ha fuso lo stagno 📜 "to the lit charcoal main forge hearth" perché il blocco non diceva dove si scalda. Il lavoro è riuscito, ma è carbone di legna, contro la direttiva del 7 dicembre. Rimedi messi subito: due regole nello script (il nome del posto caldo obbligatorio quando si fonde o si forgia; "forge hearth" segnalato) e una riga in `02a`.

**15 dicembre, Afternoon** (`07zzs`): 9 pieni, 2 parziali
- Iris, parziale (A): il cavalletto della mola è montato e gira liscio col motore 7, ma la mola era ancora nel forno. Regola che c'era: una cottura è una consegna dello stesso turno (`02a`, principio 3).
- Aeryth, parziale (C): la prima piastra del laboratorio è fatta (📜 "glowed a dull orange"), la seconda solo preparata. ❗ La barra è stata scaldata 📜 "at the charcoal hearth": da lì la regola che il posto dove si scalda un metallo va sempre nominato (`02a`, principio 2).
- Pieni gli altri nove.

**15 dicembre, Evening** (`07zzs`): 11 pieni su 11.

**15 dicembre, Midnight** (`07zzt`): 9 pieni, 2 parziali
- Julia, parziale (B): materiale finito.
- Drogath, parziale (C): il terzo lavoro è rimasto a metà.

**16 dicembre, Pre-dawn e Morning** (`07zzt`, `07zzu`): 11 pieni su 11 tutti e due.

**16 dicembre, Noon** (`07zzv`): 9 pieni, 2 parziali
- Aeryth, parziale (B): le pietre mostrate a Roger sì (un suono diverso per ognuna); ma Aron non aveva argilla al forno e doveva tenere il fuoco (📜 "I have no raw clay here at the eastern kiln and I must keep stoking this fire through the afternoon"), e la scala dello strumento non è stata fatta.
- Julia, parziale (B): decimo motore avvolto e verniciato, ma ogni macchina aveva già il suo motore (errore di Claude): l'ottavo resta sul banco.
- Pieni gli altri nove.

**16 dicembre, Afternoon** (`07zzw`): 11 pieni su 11. Roger accende la lampada dalla power cell.

**16 dicembre, Evening** (`07zzx`): 11 pieni su 11. Il Volt montato; Iris e Roger a domande e risposte intere. Lezione: il traguardo che si vede, scritto con "until" (`02a`, principio 6, "Salto" e tabella delle forme dell'ordine).

**16 dicembre, Midnight** (`07zzy`): 11 pieni su 11. Roger dice sì all'alleanza e dice i suoi bisogni; primo lotto di stagno.

**17 dicembre, Pre-dawn** (`07zzz`): 11 pieni su 11: i passaggi della notte (Ray Gun a Vera, corredo agli scout, pezzi e celle a Baldrik).

**17 dicembre, Morning** (`07zzz`): 9 pieni, 2 parziali
- Iris, parziale (D ❓): i nomi di Roger e del suo popolo detti ad alta voce, ma il narratore non li scrive (solo "Roger"). Rimedio: non si chiedono più; la richiesta di un attrezzo con una frase intera, nello stesso blocco, è riuscita.
- Julia, parziale (B): imbottigliare la penicillina voleva giare, e le giare di scorta erano a zero nel registro di Kacia (📜 "We are clean out of spare lidded jars"). Cappotto finito; i gambali, il seguito, solo tagliati. Rimedio: giare col coperchio ad Aron dal Noon.
- Pieni gli altri nove: **il Volt muove un motore** dall'uscita regolata (Baldrik con Roger); Roger ridà da solo gli attrezzi (gradino 3); parole di qualità; stufa nella camera di Roger; bauxite, acqua e quarzo.

**17 dicembre, Noon** (`07zza`): 11 pieni su 11. Reptile dentro; il Volt al passo 4; giare da acido pronte.

**17 dicembre, Afternoon** (`07zzb`): 10 pieni, 1 parziale (dettaglio nel registro). Roger sceglie che cosa costruire per primo (la stazione di ricarica) e dice come si ricarica una cella; primo vetro.

**17 dicembre, Evening** (`07zzc`): 9 pieni, 2 parziali
- Julia e Gromm, parziali (B): il filo al nichel-cromo per il forno elettrico non si può fare, perché in casa ci sono solo i minerali (📜 "only raw ore and heavy ingots"). Il materiale non era stato controllato prima. Rimedio: le resistenze aspettano i metalli; i pezzi del forno si cuociono alla Great Magma Furnace 🗣.
- Pieni gli altri nove: **consiglio di Roger** (la stazione disegnata e i pezzi divisi), la stanza di Reptile scavata, le pelli morbide.
- Lezione (C): i pezzi lasciati "on Baldrik's bench" non passano nello zaino di Baldrik; quelli di Julia sono spariti dalla sua scheda. Rimedio 🗣 (19:03): Baldrik li prende lui dal banco ✅ alla Midnight.

**17 dicembre, Midnight** (`07zzd`): 10 pieni, 1 parziale
- Iris, parziale (B): strisce di contatto di rame fatte e approvate, ma senza punta d'argento: 📜 "zero refined silver left anywhere in Ironhaven". Rimedio: al Morning il metallo lo sceglie Roger (lo stagno ✅).
- Pieni gli altri dieci: **i sei pezzi sulla scheda di Baldrik coi nomi esatti**; culla, cassetta dei morsetti e linea, tutte approvate da Roger; stivali di Roger e gilet di Reptile; pemmican.

**18 dicembre, Pre-dawn** (`07zze`): 11 pieni su 11. Nyx trova dove dorme il cinghiale gigante e porta una capra.

**18 dicembre, Morning** (`07zze`): 10 pieni, 1 parziale
- Julia, parziale (C): gilet a Reptile, stivali a Roger e la parola ad Aron sì; il terzo ordine (finire la seconda pelle e cucire la mantellina) non è uscito. Rimedio: di nuovo al Noon.
- Pieni gli altri dieci: **stazione di Roger collegata e approvata tutta**, punte di stagno scelte da Roger, strumento segnato al suo limite, supporto di prova dei motori, porta di Reptile, argento nativo trovato da Durin.

**18 dicembre, Noon** (`07zzzf`): 11 pieni su 11. Prima carica della stazione (📜 "Full"); cinghiale gigante; pasta da lappare; barrette d'argento.

**18 dicembre, Afternoon** (`07zzzg`): 9 pieni, 1 parziale, 1 fallito
- Nymeris, fallito (C): il narratore l'ha rimessa alla stazione di Roger invece dell'acido: un ruolo ripetuto per giorni resta. Rimedio ✅ dall'Evening: la frase esplicita "Aeryth now keeps Roger's station, and your work is the chemistry laboratory" (`02a` principio 6).
- Julia, parziale (C): la delega ad Aron, passata da Kacia, non è uscita.
- Pieni gli altri nove: la cella ricaricata fa girare un motore alieno (📜 "Everything checks out"); catalogo dei pezzi; acqua di condensa; primo calibro; legna.

**18 dicembre, Evening** (`07zzzh`): 11 pieni su 11. Roger dice sì al salvataggio e dice che cosa serve; Fabbro dentro; "share with" riuscito; cavo proprio alla stazione; cella fredda scavata.

**18 dicembre, Midnight** (`07zzzi`): 11 pieni su 11. Roger viene con noi; il Lexicon (📜 "Nothing is missing"); Volt pieno e una cella in più; cella fredda finita; Frozen Ember provata.

**19 dicembre, Pre-dawn** (`07zzzj`): 11 pieni su 11. La festa: il Ray Gun di Durin a Roger, 📜 "a free member of Ironhaven"; tutti a dormire dopo; nessuno partito.

**19 dicembre, Morning** (`07zzzj`): 10 pieni, 1 parziale
- Aeryth, parziale (B): le Light Stones non erano a casa (📜 "still buried under the heavy ceramic debris out in the West corridor"). La scheda di Aeryth le dava nello zaino, quella di Nymeris sepolte; Claude ha contato sulla prima. Regola che c'era: le parole del narratore su ciò che si trova si leggono prima di contarci (`02a` principio 1). Corno fatto di rame (ottone non c'era).
- Pieni gli altri dieci: razioni (📜 "This is right"); **giare di Aron trovate cotte nel forno** (la delega non usciva da quattro turni; con Drogath accanto ad Aron sì: chi delega deve stare accanto all'abitante, `02a` principio 10); telaio di scudo; primo bozzello; due lampade; quattro kit; armatura di Gundren guardata; piani di riscontro.

**19 dicembre, Noon** (`07zzzk`): 11 pieni su 11. Decisa la missione di Nyx; Light Stones riprese nella nave ❓.

**19 dicembre, Afternoon** (`07zzzl`): 11 pieni su 11 (due ⚠️ dentro blocchi pieni).

**19 dicembre, Evening** (`07zzzm`): 9 pieni, 2 parziali
- Gromm e Durin, parziali (B): il cavo d'acciaio non è venuto, la trafila era 📜 "badly scored" e ogni tondino si è spezzato. Rimedio ✅ al Morning del 20: filiera nuova, due gomene provate a strappo.
- Pieni gli altri nove: telaio del Brak II, primo treno di riduttori, attacchi, gli attrezzi detti da Roger.

**19 dicembre, Midnight** (`07zzzn`): 10 pieni, 1 parziale
- Aeryth, parziale (C): al briefing sì, ma le lanterne non le ha fatte (è rimasta nell'atrio di Zone D ad aspettare l'alba). Rimedio ✅ al Morning del 20.

**20 dicembre, Pre-dawn e Morning** (`07zzzo`): 11 pieni su 11 tutti e due. Cavo d'acciaio riuscito; Roger dice che la fonte di energia primaria si può portare via.

**20 dicembre, Noon** (`07zzzp`): 9 pieni, 2 parziali
- Iris, parziale (D): riduttori montati, ma la prova della mech suit con Gundren dentro non regge (📜 "the suit lacked any balance-control mechanism"). Manca il controllo dell'equilibrio: decide Davide.
- Julia, parziale (B): 📜 "there was not a single iron retort anywhere in Ironhaven"; l'ha cominciata lei col Fabbro. Data per esistente senza un resoconto (`02a` principio 1).
- Pieni gli altri nove: la colonna a Cliffs Foot, Nyx una capra e una volpe.

**20 dicembre, Afternoon** (`07zzzq`): 11 pieni su 11. La colonna alla UFO Crash Site; lingotti di nichel-cromo; prima matrice dei bossoli; storta nel magma.

**20 dicembre, Evening** (`07zzzr`): 11 pieni su 11. Campo col muro; Durin trova che l'unico ingresso è il portello centrale in cima; filo di resistenza; banco di caricamento.

**20 dicembre, Midnight** (`07zzzs`): 10 pieni, 1 parziale
- Varrik, parziale (C): kit e carretti a posto, ma non ha dormito (📜 "You kept watch over the quiet camp while the others rested"). Ha dormito al Pre-dawn.
- Pieni gli altri dieci: strada segnata con Roger; Nyx trova Calla; quattro penetratori; cinquanta coppette; salnitro e zinco.

**21 dicembre, Pre-dawn** (`07zzzt`): 11 pieni su 11. Roger medicato; veglie senza allarmi.

**21 dicembre, Morning** (`07zzzt`): 11 pieni su 11. **La squadra entra nella nave** dal portello centrale in cima; forno da ceramica elettrico acceso a vuoto; nove penetratori coi calibri; 300 libbre di salgemma.

**21 dicembre, Noon** (`07zzzu`): 10 pieni, 1 parziale
- Baldrik, parziale (B): il forno elettrico non è stato caricato, perché giare crude e piastre erano date per esistenti da `10` e `23` senza un resoconto recente. Storta dello zinco montata.
- Pieni gli altri dieci: quattro difensori abbattuti nell'atrio; colpi di risposta dietro la porta sigillata; cinquanta inneschi caricati (clorato di Julia).

**21 dicembre, Afternoon** (`07zzzv`): 10 pieni, 1 parziale
- Nyx, parziale (A): entrare nella nave dal campo prende tutto il turno; Ray Gun dei caduti e artefatti non presi.
- La stanza sigillata è vuota (📜 "Zero has come out").

**21 dicembre, Evening** (`07zzzw`): 11 pieni su 11. Drone137 e Drone163 non rispondono alla voce di Roger, ma non sparano; inneschi provati, tre su tre; asse del trapano.

**21 dicembre, Midnight** (`07zzzx`): 8 pieni, 2 parziali, 1 fallito
- Vera, fallito, e Gromm, parziale (mondo): **Roger non c'era più** (📜 "Roger is absent").
- Nyx, parziale (A): l'uscita con Calla ha preso il turno.
- Pieni gli altri otto: primo zinco (circa 24 libbre), mandrino a tre griffe, 195 libbre di zolfo pulito.

**22 dicembre, Pre-dawn** (`07zzzy`): 10 pieni, 1 parziale
- Gromm, parziale (C): svegliato alle quattro si è rimesso a dormire; la veglia l'hanno coperta gli altri.
- Durin legge le orme: Roger se n'è andato da solo.

**22 dicembre, Morning** (`07zzzz`): 11 pieni su 11. Il messaggio graffiato di Roger; trapano a colonna finito; 29 penetratori.

**22 dicembre, Noon** (`07zzzz` §4c, `07zzzzz`): 9 pieni, 2 parziali
- Durin e Varrik, parziali (mondo): un metro di trincea nel metallo fuso, dietro solo tungsteno pieno.
- Pieni gli altri nove: 140 libbre d'ottone da bossoli, prima polvere nera, 36 penetratori.

**22 dicembre, Afternoon ed Evening** (`07zzzzza`, `07zzzzzb`): 11 pieni su 11 tutti e due. Primo smontaggio; i due portelli graffiati aperti (niente Roger); matrici, punzoni e coppette; essiccatoio della polvere; Calla dentro.

**22 dicembre, Midnight** (`07zzzzzc`): 9 pieni, 2 parziali
- Iris e Baldrik, parziali (A): un pezzo di precisione in più di quanti ne regge un turno (seconda guida e piastra; volano). La regola c'era (`02a` principio 4).
- Pieni gli altri nove: Mirfak e Oziggies fermati allo scudo; rete e legacci; slittone e motore della pressa.

**23 dicembre, Pre-dawn** (`07zzzzzc2` §5): 11 pieni su 11. La stanza della fonte primaria trovata sulla mappa col Cubo.

**23 dicembre, Morning** (`07zzzzzd`): 9 pieni, 2 parziali
- Gromm e Nymeris, parziali (C): dovevano restare alla breccia fino al ritorno della colonna e l'hanno seguita al nucleo; Nyx solo col bottino, senza danni. Il narratore tiene insieme il gruppo: al Noon il ritorno alla breccia è il primo ordine, con Vera e un lavoro lì.
- Pieni gli altri nove: **nucleo raggiunto e primo morsetto staccato**; Drone163 ferito; polvere provata; pressa quasi montata.

**Dall'Afternoon del 15 al Morning del 17** (undici turni): 113 pieni su 121, nessun fallito, nessun blocco senza istruzioni, otto parziali (A una volta, B quattro, C due, D una ❓).

**Dall'Afternoon del 15 al Morning del 18** (diciassette turni): 174 pieni su 187, nessun fallito, nessun blocco senza istruzioni, tredici parziali.

**Dall'Afternoon del 15 al Morning del 19** (ventitré turni): 237 pieni su 253, un fallito (Nymeris, Afternoon del 18), nessun blocco senza istruzioni, quindici parziali. L'ultima causa B è una cosa data per presente senza leggere tutte le schede (le Light Stones).

**Dall'Afternoon del 15 al Morning del 21** (trentacinque turni): 363 pieni su 385, un fallito (Nymeris, Afternoon del 18), nessun blocco senza istruzioni, ventuno parziali. Negli ultimi dodici turni sei parziali: B tre (la trafila rigata due volte, la storta che non c'era), C due, D uno (la mech suit). Pre-dawn e Morning del 21 pieni tutti e due.

**Dall'Afternoon del 15 al Morning del 23** (quarantasette turni): 483 pieni su 517, due falliti (Nymeris il 18; Vera alla Midnight del 21, Roger sparito), nessun blocco senza istruzioni, trentadue parziali. Negli ultimi dodici turni undici parziali: quattro A (due volte entrare o uscire dalla nave, due pezzi di precisione di troppo), una B, tre C, tre dal mondo.

**Che cosa dicono gli ultimi otto turni** (dall'Afternoon del 15 all'Evening del 16): 82 pieni su 88 blocchi, nessun fallito, nessun blocco senza istruzioni, sei parziali (causa A una volta, B tre, C due). Il primo traguardo (almeno 8 pieni su 10 per tre turni di fila) è raggiunto da otto turni; "cause A e B a zero" no: tre volte su quattro era il controllo del mondo, cioè una scorta o una macchina data per buona senza guardare il resoconto.
