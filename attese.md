# Ironhaven · Attese
<!--scadenze-marcate-->

**Aggiornate al turno 2026-12-30_22** · Midnight of Dec 30. [Registro](registri/2026-12-30_22.md) · [Progetti](allineamenti/progetti.md) · [Stato](stato.md) · [Dove sta che cosa](operativa/dove.md)

Qui sta solo ciò che si aspetta: che cosa guardare, quando, e che cosa fare se è andata o no. Una riga per cosa, in una forma sola. L'ultima cella comincia con `[scade AAAA-MM-GG_OO]`, `[ogni Fase]`, `[ogni giro]` oppure `[se …]`; se parla di un turno lo nomina col mese («Morning of Dec 29: …») e dice che cosa guarda il giro («At the 06:35 round: …», o «Al giro delle 06:35: …» nelle righe in italiano). La storia sta nei registri, lo stato dei pezzi nei [progetti](allineamenti/progetti.md), i numeri nelle [scorte](allineamenti/scorte.md), le macchine nella [manutenzione](allineamenti/manutenzione.md). Una riga verificata si chiude o prende la scadenza nuova: `strumenti/pagina.py` non chiude il giro con una riga scaduta, troppo lunga o fuori forma.

Le voci di «In attesa di Davide» compaiono in cima alla [pagina per il telefono](operativa/pagina.md) e nello [stato](stato.md): una per riga, col trattino, e nella sezione non sta altro. Se non c'è niente si scrive «Niente.», senza trattino. Restano di Davide alleanze, guerra, rischi grossi, personaggi, missioni fuori casa e rapporti con gli altri giocatori.

**In inglese** si scrivono le voci di «In attesa di Davide» e le righe di «Con una scadenza», perché vanno così come sono sulla pagina (Davide, 29 dicembre 2026). Le altre due tabelle servono solo al giro e restano in italiano, coi nomi dei turni nella stessa forma.

## In attesa di Davide

Niente.

## Con una scadenza

| Cosa | Chi e dove | Da dove nasce | Quando, e che cosa si guarda |
|---|---|---|---|
| **Alien power plant** | Baldrik's team, his workshop on the upper forge terrace; load basin on the promenade | Davide, Dec 29, 21:14; Dec 30, 09:39 and 09:40 | [scade 2026-12-31_02] Pre-dawn of Dec 31: Gromm finishes the basin with one Ray Gun and fills it. At the 02:35 round: if it is not done, the Morning orders change. Morning of Dec 31: second measurement on the promenade, [no limits in the orders](allineamenti/decisioni.md#niente-limiti-negli-ordini-sulla-centrale), Vera [studies the panel](allineamenti/decisioni.md#studiare-i-segni-del-pannello-alieno), [two cells](allineamenti/decisioni.md#due-batterie-aliene-nella-centrale-non-di-più). At the 06:35 round: volts, amperes, how cold the copper stayed, Baldrik's words; thermal pump tried at the Noon |
| **Aluminum-lithium alloy** | Nymeris, Drogath, Durin, Julia, Iris, Nyx | Davide, Dec 28, 03:29: make it from scratch | [scade 2026-12-31_02] Pre-dawn of Dec 31: Nyx turns the crust into white lithium salt; at the Morning Nymeris fires the third alumina ([pieces](allineamenti/progetti.md#7-aluminum-lithium-alloy)). At the 02:35 round: how much salt there is; the cell stays off until the alien plant reaches its maximum power (Davide, Dec 30, 14:43) |
| **Hides in the tannin** | Kacia, leather workshop | Nyx to Kacia, Midnight of Dec 28 | [scade 2026-12-31_02] Pre-dawn of Dec 31: Kacia tells Nymeris how many hides are finished and how many still in the tannin; her look in the Midnight was not told. At the 02:35 round: the number goes in the stock; the 4 finished ones are free for whoever needs leather |
| **Recharging station** | Whoever is at the bench, with one of Baldrik's cells | Davide, Dec 26, 18:49 | [scade 2026-12-31_02] Pre-dawn of Dec 31: Baldrik charges one spare auxiliary cell, big arc furnace cold, in the words of the [fixed jobs](allineamenti/progetti.md#lavori-fissi-di-ogni-giorno). At the 02:35 round: after the charge the deadline moves by two days |
| **Bast cloth** | Kacia, Zone D | Davide, Dec 28, 00:22; Dec 29: for clothes and cloths | [scade 2026-12-31_06] Morning of Dec 31: Kacia weaves the thread on the loom. At the 06:35 round: how much cloth goes in the stock and the line closes |
| **L.U.N.A. console** | On no sheet | Pre-dawn of Dec 23: twenty-seven relays, all free | [scade 2027-01-04_02] Pre-dawn of Jan 4: another mention inside a real job, so the narrator remembers it. In the Pre-dawn of Dec 30 Julia set the ring ammeter next to its twenty-seven relays. Project on hold until Davide decides; discretion with strangers |

## A ogni giro o a ogni fase

| Cosa | Chi e dove | Da dove nasce | Quando, e che cosa si guarda |
|---|---|---|---|
| **Drone163** | Vera con un troll di scorta, strong room presso Gate 2 | Davide, 28 dicembre 18:20-18:29 | [ogni Pre-dawn] Una visita al giorno: la tattica, diversa dall'ultima del diario, e che cosa fare se funziona stanno nel [piano](allineamenti/drone163.md). Pre-dawn of Dec 31: tattica 3, la stessa barca; accanto a lui restano sale e due tazze d'acqua, mai toccati. Al giro delle 02:35: l'esito va nel diario del piano e si dice a Davide; che cosa fa Vera al Morning lo dice il piano, in «Se qualcosa funziona» |
| **Componenti alieni** | Baldrik, prima di dormire | Davide, 26 dicembre 18:51 e 19:37 | [ogni Pre-dawn] Nel blocco del sonno Baldrik lucida ed esamina i componenti che propone `python3 strumenti/componenti.py`. I pezzi del Volt non si lucidano più (Davide, 30 dicembre 15:23). Senza elenchi e senza accensione; esiti col [metodo](strumenti/componenti.md) |
| **I numeri della centrale** | Baldrik a Durin, accanto alla centrale, prima di dormire | Davide, 30 dicembre 15:50 | [ogni Pre-dawn] Uno sguardo alla centrale spenta e i numeri letti ad alta voce, con la frase nei [lavori fissi](allineamenti/progetti.md#lavori-fissi-di-ogni-giorno). Numeri di oggi: 1 megawatt, 400 volt, 2.600 ampere, Afternoon of Dec 30. Dopo ogni misura si aggiornano qui e nella frase |
| **Cubo, Lexicon, lingua aliena, Alien Machine Handbook** | Vera, le elfe, Baldrik, Iris e Julia | Davide, 22 dicembre 20:38-20:40 | [ogni Pre-dawn] La conoscenza si tiene viva dentro un lavoro vero. Se nei registri degli ultimi due o tre giorni uno di questi non compare, diventa la cosa breve prima del sonno di chi lo tiene. Il nome del fluido non si chiede più; che cos'è la fonte si chiede dentro la prova di accensione ([progetti](allineamenti/progetti.md#2-brak-ii-primary-source)) |
| **Aron · manutenzione** · <!--aron-->Ultima verifica 30/12/26 · 22 in Fonderia, Upper forge terrace. Confermate dal narratore 32 su 32. Nessuna macchina scaduta, né in casa né fuori: Aron fa un lavoro di progetto. Prossima scadenza 01/01/27 · Charging and motor testing station.<!--/aron--> | Aron, Ironhaven | [Decisione](allineamenti/decisioni.md#manutenzione-nominata-vale-come-controllata) | [ogni giro] Scadenze e proposta in cima al [registro di manutenzione](allineamenti/manutenzione.md): fino a tre nomi per frase, con «service», e alla fine dice quali ha fatto. Senza macchine scadute riceve un lavoro di progetto |

## Se succede

| Cosa | Chi e dove | Da dove nasce | Quando, e che cosa si guarda |
|---|---|---|---|
| **Quanti mattoni per cottura** | Lollino, Arzazi e chi scarica la Great Magma Furnace | Davide, 29 dicembre 04:13 | [se si scarica una cottura alla Great Magma Furnace] Chi scarica dice il numero, che va nelle [rese](allineamenti/scorte.md#rese-per-turno). Il confronto è col forno elettrico, 18 mattoni o 16 vasi: se ne escono di più si lascia il forno elettrico e si rivedono il ritmo e il posto di Arzazi ([decisione](allineamenti/decisioni.md#mattoni-alla-great-magma-furnace)), e si dice a Davide |
| **Macchina dichiarata assente** | Aron | [Procedura](allineamenti/segnalazioni.md) | [se Aron, chiesta una macchina per nome, dice che non c'è] Si segna l'assenza nel diario, si verificano le prove e si prepara per Davide il testo per Ratiba, con data e turno. Una macchina solo non nominata non è assente |
| **Drone137** | Relitto | Gromm: ha sparato da est ed è stato respinto | [se c'è un nuovo contatto] Lo si dice a Davide. Nessun nuovo tentativo di cattura |
| **Mirfak e Oziggies** | Fuori dalla nave | Usciti dal portello all'Afternoon of Dec 23 col fumo, non più visti | [se ricompaiono in una cronaca] Se tornano a mani vuote, Nymeris cura Mirfak |
| **Ospiti del 26 dicembre** | Thiggak, Kaldrak, Littletoe e Black Rose, accolti in Zone D | Partenza non narrata | [se compaiono in una cronaca] Riserbo su terrazza, ambienti privati, tecnologia aliena, L.U.N.A. e fucili; ciò che chiedono lo decide Davide |
| **Doghdba e Zippy** | Aeryth, gatehouse | Sazi, calmi e illesi all'Afternoon of Dec 26 | [se una cronaca li dà affamati, feriti o agitati] Aeryth se ne occupa nel turno dopo |
| **Gundren e la mappa** | Gundren Ironskin | [Midnight of Dec 24](registri/2026-12-24_22.md): Vera gli ha dato la mappa originale, lui ha copiato gli appunti ed è uscito | [se si pensa di coinvolgerlo in un ordine] Prima si verifica nelle cronache che sia in casa. La consegna della mappa non si ripete: la mappa non è più nel Gear di Vera |
| **Lavori di Gundren** | Gundren Ironskin, laboratorio e upper forge terrace | Davide, 29 dicembre 02:44: lavora a progetti suoi, probabilmente di chimica | [se in una cronaca compare qualcosa che nessun nostro ordine ha chiesto] Può essere suo, come l'acido nitrico del Pre-dawn of Dec 29: va nelle scorte su una riga sua, si può usare e non si segnala a Ratiba. Vale anche per stanze nuove: ne ha scavate coi Ray Gun e non le abbiamo mai viste (Davide, 29 dicembre 09:13) ([decisione](allineamenti/decisioni.md#gundren-lavora-a-progetti-suoi)) |
