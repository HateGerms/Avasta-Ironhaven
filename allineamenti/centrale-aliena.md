# La centrale aliena: autonoma, misurata, potente

[Progetto](progetti.md#2-fonte-primaria-del-brak-ii) · [Attese](../attese.md) · [Decisioni](decisioni.md#la-centrale-più-potente-mai-vista)

> È una proposta, da rivedere a ogni giro su ciò che racconta il narratore: di Davide sono le decisioni, non l'ordine dei pezzi. A che punto è ogni pezzo sta nel progetto.

Proposta tecnica di Claude, 29 dicembre 2026, mattina presto. Mette in ordine ciò che Davide ha deciso fra le 04:48 e le 04:53: fonte senza il Volt, potenza misurata, pezzi e batterie aliene usati per «la centrale più potente mai vista». Alle 04:55 aggiunge lo stabilizzatore: si prende dal Volt, col suo sì delle 04:57. L'ordine e i collegamenti sono proposte. La fonte resta chiusa: tutto si monta da fuori.

Segni: 📜 detto dal narratore · 💡 fisica reale o ragionamento di Claude, nel gioco decide il narratore.

## In breve

1. **Autonoma**: una cella aliena fissa sul Brak II avvia la pompa, poi la fonte la tiene carica. Il Volt torna libero.
2. **Misurata**: lo strumento per correnti grandi non basta da solo, perché la potenza è volt per ampere e i volt non li ha mai letti nessuno. Servono un voltmetro e un carico a gradini.
3. **Potente**: i pezzi alieni non aumentano ciò che la fonte sa dare, ma ci permettono di tirarlo fuori. I limiti di oggi sono nostri: acqua, cavi, fusibile.

## Che cosa sappiamo

- 📜 Midnight del 28: due avvii, quattro lampade ferme, radiatore tiepido. Ampere mai detti con un numero, volt mai nominati.
- 📜 Strumento di Aeryth fino a 60 ampere. Pompa sul Volt. Nel circuito 3,5 litri d'acqua.
- 💡 L'ago magnetico è salito e si è fermato: la corrente è quasi di sicuro continua.
- Non si sa: volt, durata, carico massimo, se la fonte produce energia o la conserva. Neppure la carica delle quattro celle nel sacco.

## I pezzi: dove e in che ordine

La catena segue la ricetta di Roger per le celle (📜 17 dicembre): "seated through Niobium and YBCO conductive mesh into a regulated power-routing and stabilizer interface".

| Passo | Pezzo di Baldrik | Dove va |
|---|---|---|
| 1. Pompa | Una delle due celle attive | Culla d'acciaio sul telaio, contatti di rete micro-YBCO come nella stazione di ricarica, fusibile di stagno accanto |
| 1. Pompa | Primo "motor-regulator unit" | Fra cella e pompa |
| 1. Aria | "air-circulation motor unit" e secondo "motor-regulator unit" | Ventola dietro il radiatore: 💡 è il modo più rapido per smaltire più calore |
| 2. Ricarica | "stabilizer control unit" e "power-distribution control unit", **presi dal Volt** | Su un ramo piccolo dell'uscita, verso cella e pompa, **solo dopo aver letto i volt** |
| 2. Ricarica | "relay-regulator unit" | Fra stabilizzatore e cella: apre quando la cella è piena |
| 3. Uscita forte | Condotti corti di niobio | Barre dai morsetti della fonte al componente di instradamento. Non nel raffreddamento: nelle nostre carte sono conduttori, non tubi |
| 3. Uscita forte | "power-routing component" | 📜 "directs high current": divide l'uscita fra le macchine. Resta sigillato. Già provato il 6 dicembre nel trapano alieno: cella, control unit, instradamento, motore. Si apre con una mano viva ([registro](../storico/registri/07zf-stato-6-dicembre-sera.md)) o con una lampada sulle lenti-sensore collegate alla control unit, e senza comando si chiude. Si comanda con la lampada, accesa da dietro lo scudo. 💡 Se la lampada passa dal relè della pompa di Aeryth, quando la pompa si ferma l'uscita forte si chiude da sola. Servono le lenti-sensore e la control unit di Baldrik |
| 3. Uscita forte | Rocchetti interi di micro-YBCO | 📜 "carries current without loss": in parallelo ai cavi di rame, dopo il confronto qui sotto |
| 4. Corrente ferma | "rectangular control-unit module" | 📜 una control unit "regulates power and signals": da provare sull'uscita forte, dove lo stabilizzatore del Volt non va messo |
| 4. Corrente ferma | Capsule al tantalio | Sull'uscita, contro i salti come quello dell'ago all'avvio. Solo dopo i volt: un condensatore ha un limite di tensione |
| 5. Riserva | Una cella ausiliaria | Con quella attiva della pompa fa due, e [non di più](decisioni.md#due-batterie-aliene-nella-centrale-non-di-più): tutte le altre restano nello zaino di Baldrik |
| 6. Acqua | "valve-actuator assembly" con "small cylindrical actuator motor" | Regola l'acqua della vasca grande, fatto in modo che da ferma resti **aperta** |

**Fuori**: reti spezzate, perché sono rotte, e "environmental-control unit housing", che è un involucro per l'aria. I sotto-pannelli di sensori (📜 "monitor diagnostics") possono venire alla fine, come quadro della centrale.

**Confronto rete e rame**: stessa corrente, sotto i 60 ampere, prima nel cavo di rame e poi nella rete, leggendo i volt ai due capi. Vince chi ne perde meno. 💡 Nella realtà lo YBCO conduce senza perdite solo a freddo intenso, quindi si prova prima di fidarsi. Se va, risparmia rame: i lingotti in terrazza sono finiti e servono alle sbarre dell'alluminio.

## La pompa senza il Volt

L'acqua deve girare prima dell'avvio e ancora un po' dopo l'arresto. Collegare la pompa solo all'uscita della fonte quindi non basta: serve la cella.

- Cella, regolatore di motore, pompa: sempre collegati. La pompa non cambia mai alimentazione in corsa, quindi nessun buco fa scattare il relè.
- Uscita della fonte, fusibile, stabilizzatore, relè regolatore, cella: a fonte accesa la cella si ricarica. È come batteria e alternatore in un'automobile.
- Il relè di Aeryth che sente la pompa resta, spostato sul collegamento nuovo e riprovato con la lampada prima dell'avvio.

**Prova che vale**: Volt portato via, avvio dalla cella, poi si stacca la cella e la pompa continua con la sola fonte. La cella si riattacca prima dell'arresto.

## Lo stabilizzatore del Volt

**È quello giusto per il ramo della pompa.** Ha già lavorato: un motore dall'uscita regolata al Morning del 17 dicembre, le lampade, e la nostra pompa in tutte le prove del 28. Quello della stazione resta dov'è, altrimenti si ferma la ricarica delle celle.

**Non per l'uscita forte.** Finora ha regolato una cella sola. Che regga la fonte intera non lo dice nessuna prova, ed è l'unico già provato che possiamo spostare. Un carico di strisce, un motore o la cella dell'alluminio si possono provare anche senza.

**Deciso da Davide, 29 dicembre, 04:57**: «Sì, smontiamolo», dall'Evening se la pompa gira senza il Volt, sapendo che si perde la centrale da zaino.

**Quando**: dall'Evening del 29, a due condizioni. La prima è quella di Davide, la seconda è una prudenza mia.

1. La pompa gira sul Brak II con la cella nuova, senza il Volt.
2. I volt sono letti, sulla fonte **e su una cella attiva**. Se sono vicini, lo stabilizzatore lavora come ha sempre fatto. Se la fonte ne dà molti di più, non si collega finché non c'è un modo per abbassarli.

**Che cosa si perde**: il Volt come centrale da zaino, per luce e attrezzi fuori casa. Telaio, interruttore, portafusibile e lampada restano da parte per rifarlo, ma manca un secondo stabilizzatore. Cambiano anche due lavori fissi, la ricarica del Volt alla stazione e la sua lucidatura al Pre-dawn. La ricarica prevista al Noon del 29 serve lo stesso, perché la sua cella passa alla centrale già piena.

Se al Morning Baldrik nomina un altro pezzo, vale quello che dice lui.

## Quanto è potente

| Che cosa | Come |
|---|---|
| Volt | Ago con filo di nichel-cromo in serie, scala segnata sulle batterie da 12 volt. Aeryth l'ha già fatto il 16 dicembre a passi di due volt; con più filo la scala sale di dieci o cento volte. **Mai una cella diretta sull'ago**: il [6 dicembre](../storico/registri/07ze-stato-6-dicembre-giorno.md) fece da corto e bruciò il galvanometro. Sempre col filo in serie, dalla scala più larga |
| Ampere | Stesso ago: per **600** ampere dieci nastri di nichel-cromo uguali affiancati, come lo strumento da 60 fatto dieci volte, senza barra di rame; per **6000** una barra di rame, più avanti, quando il rame c'è. 💡 500 kW, come la Great Dynamo sulla carta, a 100 volt sono 5000 ampere |
| Carico | Strisce d'acciaio uguali in un trogolo d'**acqua dolce** accanto al Brak II, una in più a ogni gradino. Non acqua salata: 💡 con la corrente continua il sale può dare cloro, e la Promenade è al chiuso |

**Prima stima già con i 60 ampere** 💡: si leggono i volt a vuoto e poi a 60. Se calano dell'1%, a un calo del 10% saremmo verso i 600 ampere. Se non si muovono, la fonte è molto più grande di ciò che sappiamo caricarle. Vale se non ha un regolatore suo dentro.

**Gradini**: 60, 120, 250, 500 ampere, poi si decide. A ognuno Aeryth dice volt e ampere a voce, e si va avanti quando l'acqua smette di scaldarsi.

**Ci si ferma** se i volt calano più del 10%, se il radiatore fuma, se un cavo scotta o se salta il fusibile.

**Produce o conserva?** Un turno intero allo stesso carico: volt fermi, probabilmente produce; volt che scendono piano, è una riserva.

### Protezioni

- **Acqua**: 3,5 litri sono pochi. 💡 Con 10 kW di calore salgono di 60 gradi in circa un minuto e mezzo, se il radiatore non smaltisce. Oltre i 60 ampere si va con ventola e vasca grande: 📜 Baldrik aveva già detto "a proper cooling radiator or a big reservoir".
- **Fusibile**: nuovo a ogni gradino, poco sopra il carico previsto. Quelli di Varrik, come cavi e interruttore, sono fatti per le prove e la loro portata non è mai stata detta.
- **Tutti dietro lo scudo**, comando a distanza, forno ad arco grande spento.

## Ordine dei turni proposto

| Turno | Lavoro |
|---|---|
| Morning del 29 | Prova col motore, e Baldrik nomina i pezzi |
| Noon | Baldrik monta la centrale coi pezzi nominati, a fonte spenta, e prova la pompa senza il Volt. Aeryth: voltmetro e strumento da 600. Chi è libero: trogolo, strisce e vasca |
| Afternoon | Se al Noon la pompa ha girato senza il Volt: interblocchi riprovati sui fili nuovi, poi **prima accensione della centrale** sotto i 60 ampere ([Davide, 05:08](decisioni.md#la-centrale-più-potente-mai-vista)). Volt e ampere a voce; Baldrik dice quante volte supera la Great Dynamo. Se gli strumenti nuovi non sono pronti si accende lo stesso |
| Evening | Uscita forte e vasca grande, dopo aver letto i volt. Il Volt si smonta solo se Baldrik dice che serve lo stabilizzatore, e alle due condizioni sopra; se la centrale va senza, resta intero |
| Dalla Midnight | Gradini oltre 60 ampere, uno per turno, col confronto fra rete e rame; poi riserva e valvola |

## I nuclei che mancano

Dal Noon del 29 (Baldrik): l'involucro della control unit e lo stabilizer-gimbal actuator housing sono gusci vuoti. Proposta di Claude, per l'Evening, dopo aver letto i volt; se all'Afternoon Baldrik nomina altri pezzi, valgono i suoi.

**Prima di montarli**, si guarda l'esito del [palmo nudo](decisioni.md#il-palmo-nudo-sulla-fonte) all'Afternoon. Il 6 dicembre il circuito cella, control unit, power routing, motore girò con la mano viva di Baldrik sull'instradamento, e poi con una lampada sulle lenti-sensore. Se la control unit di allora è la stessa dell'involucro che ora risulta vuoto (da verificare: il nome è simile), forse non manca un nucleo ma il comando. Le lenti-sensore, "cluster of glasslike sensor lenses", non sono ancora collegate alla centrale.

| Guscio vuoto | Nucleo proposto | Di riserva |
|---|---|---|
| "intact alien control unit housing" | "rectangular control-unit module" di Baldrik, mai provato | "intact layered circuitry cluster" |
| "heavy stabilizer-gimbal actuator housing" | "stabilizer control unit" del Volt, che ha già regolato un motore il 17 dicembre | "compact layered sensor-and-relay module" |

**Alternativa per la control unit** (coordinatore, 29 dicembre 11:52): il "power-distribution control unit" del Volt, provato con Roger il 16 dicembre, al posto del modulo mai provato. Si sceglie al giro delle 14:35, da ciò che dice Baldrik. Il "salvaged alien stabilizer and regulator box" della stazione di ricarica resta dov'è, perché serve a ricaricare le celle.

**Prima di scegliere si sente il narratore.** Davide, 29 dicembre 12:33: «E poi il narratore ce li ha chiesti?» No: al Noon Baldrik ha detto solo che mancano i nuclei di logica e di regolazione, e i pezzi qui sopra sono una deduzione nostra. All'Afternoon Julia gli chiede quali pezzi, per nome, possono esserlo, nel suo zaino o nel Volt (Davide, 13:05: «sembra che alcuni pezzi del [Volt] saranno necessari nella centrale»). Davide, 12:34: «tutti i pezzi che il narratore ci ha chiesto non serve che smontiamo il [Volt]. Ok.» Superato alle 13:05: «No, può già smontarlo. Il volt era... cioè questa fonte di energia che abbiamo è meglio del volt.» **Quindi il Volt si smonta all'Evening**, senza un altro sì. Come nuclei valgono i pezzi che Baldrik nomina a Julia; se non ne nomina, lo stabilizer control unit del Volt per la regolazione. Gli altri pezzi restano nel suo zaino.

**Risposta di Baldrik, Afternoon del 29**: possono fare da nuclei il rectangular control-unit module, il compact layered control-unit housing, il sound layered control-unit housing, il compact layered sensor-and-relay module e l'intact layered circuitry cluster del suo zaino, e del Volt il power-distribution control unit e lo stabilizer control unit. All'Evening ([ordine](../piani/2026-12-29_14.json)) lo stabilizer control unit va nello stabilizer gimbal housing; nel control unit housing quello che indicano i segni, letti da Vera col Lexicon e il Cubo (Davide, 17:23).

**Il tocco non serve**: palmo nudo sulla fonte spenta e sull'instradamento, nessun effetto ([registro](../registri/2026-12-29_14.md)).

**Montati all'Evening del 29** ([registro](../registri/2026-12-29_18.md)): stabilizer control unit nello stabilizer gimbal housing, rectangular control-unit module nel control unit housing. La pompa gira attraverso la centrale completa e il Brak II galleggia. Il Volt è in pezzi nello zaino di Baldrik. Prima misura alla Midnight.

## A che serve saperlo

💡 Una cella dell'alluminio vuole circa 5 volt e moltissimi ampere. Se la fonte dà molti più volt serve un modo per abbassarli, per esempio un motore che muove una dinamo a bassa tensione: con la corrente continua un trasformatore non funziona. **I volt vanno letti prima di scegliere fra terrazza e cella dell'alluminio.**

## Bozze per il Noon e l'Afternoon

Da adattare a ciò che racconta il Morning. Lunghezza e caratteri sono a posto. La cella e i pezzi restano montati, perché la centrale è un impianto (regola 9 di fonti/06.md): per questo c'era "fixed in place", che dal 29 dicembre 12:44 non si usa più. Dopo il montaggio vanno segnati fra gli impianti.

**Il circuito è quello del [6 dicembre](../storico/registri/07zf-stato-6-dicembre-sera.md)**, che Davide ha fatto riguardare (05:29): cella, control unit, instradamento, motore, con la rete di niobio e YBCO. Senza control unit e senza un comando l'instradamento resta chiuso; lo aprì la mano nuda, poi la luce sulle lenti-sensore. Nella centrale la fonte prende il posto della cella e il carico quello del motore; la cella muove solo la pompa.

**Baldrik al Noon** (493 caratteri)
> On the Central Promenade build a power plant around the primary power source of the alien starship, shut and off, its heart that gives all its power, the Brak II only its cart. All fixed in place on a steel frame, wire the source with YBCO mesh through your alien control unit and sensor lenses to your power routing component, and an alien power cell block whose energy is far beyond any dynamo to your coolant pump unit. Run the pump from the plant alone and tell Varrik what it still needs.

Se al Morning Baldrik nomina altri pezzi, valgono i suoi. Adattandola restano la fonte "its heart that gives all its power", il Brak II "only its cart" e la cella collegata solo alla pompa ([Davide](decisioni.md#la-centrale-più-potente-mai-vista)).

**Aeryth** (493 caratteri; prima si guarda quanto nichel-cromo c'è, nelle scorte non è scritto)
> At your workbench on the upper forge terrace build a second heavy current moving needle ammeter with a shunt of ten equal nickel chromium ribbons side by side, rolling them first at the automated rolling mill, marked up to 600 amperes from your ammeter of 60. Then build a moving needle voltmeter with a nickel chromium wire coil in series, marked in two volt steps against the 12 volt battery bank. Prove both on the main switchboard, call volts and amperes aloud, then put both in your pack.

**Baldrik all'Afternoon** (489 caratteri; vale se al Noon la centrale è montata e la pompa gira senza il Volt, altrimenti prima si finisce il montaggio)
> Behind the steel and ceramic blast shield start with Aeryth your power plant, the primary power source of the alien starship its heart, and open your alien power routing component to the test load with lamp light on your alien sensor lenses. As Aeryth reads her ammeter aloud, feel with your structural intuition how great the power of the source is and tell Aeryth and Varrik aloud how many times it goes beyond the Great Dynamo. Then have Aeryth stop it, the pump running a while longer.

**Aeryth all'Afternoon** (472 caratteri; in coppia con Baldrik, vale se al Noon ha finito il voltmetro)
> On the Central Promenade, the primary power source shut and off, prove with a lamp each interlock of your wired control box on the new wiring of the coolant pump. Then, behind the steel and ceramic blast shield, as Baldrik leads, start the source with your masterwork remote control assembly, your elven hearing on the coolant loop. Call volts and amperes aloud, first with the output open, then on the test load, until it runs steady, then stop it while the pump runs on.
