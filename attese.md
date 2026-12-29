# Ironhaven · Attese
<!--scadenze-marcate-->

**Aggiornate al turno 2026-12-29_18** · Evening del 29 dicembre 2026. [Registro](registri/2026-12-29_18.md) · [Progetti](allineamenti/progetti.md) · [Stato](stato.md) · [Dove sta che cosa](operativa/dove.md)

Qui sta solo ciò che si aspetta: che cosa guardare, quando, e che cosa fare se è andata o no. Una riga per cosa, in una forma sola. L'ultima cella comincia con `[scade AAAA-MM-GG_OO]`, `[ogni Fase]`, `[ogni giro]` oppure `[se …]`; se parla di un turno lo nomina («Morning del 29: …») e dice che cosa guarda il giro («Al giro delle 06:35: …»). La storia sta nei registri, lo stato dei pezzi nei [progetti](allineamenti/progetti.md), i numeri nelle [scorte](allineamenti/scorte.md), le macchine nella [manutenzione](allineamenti/manutenzione.md). Una riga verificata si chiude o prende la scadenza nuova: `strumenti/pagina.py` non chiude il giro con una riga scaduta, troppo lunga o fuori forma.

Le voci di «In attesa di Davide» compaiono in cima alla [pagina per il telefono](operativa/pagina.md) e nello [stato](stato.md): una per riga, col trattino, e nella sezione non sta altro. Se non c'è niente si scrive «Niente.», senza trattino. Restano di Davide alleanze, guerra, rischi grossi, personaggi, missioni fuori casa e rapporti con gli altri giocatori.

## In attesa di Davide

Niente.

## Con una scadenza

| Cosa | Chi e dove | Da dove nasce | Quando, e che cosa si guarda |
|---|---|---|---|
| **Centrale aliena** | Baldrik, Varrik e Aeryth, Central Promenade | Davide, 29 dicembre 12:44, 13:05 e 13:12 | [scade 2026-12-29_22] Midnight del 29: coi nuclei montati, prima misura a gradini dietro lo scudo. Al giro delle 22:35: volt e ampere letti a voce, quanti gradini retti, quanta energia dice Baldrik, se restano solo [due celle](allineamenti/decisioni.md#due-batterie-aliene-nella-centrale-non-di-più) e se il [Brak II](allineamenti/decisioni.md#il-brak-ii-resta-un-carro-sospeso) resta un carro. I numeri si dicono a Davide, che decide a che serve la fonte. Se una sbarra scalda, prima si rinforza quella. La Light Glass non si usa più: l'eccezione valeva solo per l'Evening |
| **Lega alluminio-litio** | Nymeris, Drogath, Durin, Julia, Iris, Nyx | Davide, 28 dicembre 03:29: «Produrla da zero» | [scade 2026-12-29_22] Midnight del 29: criolite, allumina cotta, catodo e pareti della cella, sbarre, acido concentrato, seconda carica in pressione ([pezzi](allineamenti/progetti.md#7-lega-alluminio-litio)). Al giro delle 22:35: se c'è acido forte, il litio cotto col suo acido; si apre la seconda carica; se c'è criolite, si asciuga e si prepara la cella |
| **Mattoni e vasi** | Gromm e Aron alla Great Magma Furnace; Lollino in terrazza | Davide, 29 dicembre 04:13 | [scade 2026-12-29_22] Midnight del 29: Gromm riporta a casa Aron e la seconda cottura, e dice quanti mattoni sono buoni; la prima ha reso bene ([rese](allineamenti/scorte.md#rese-per-turno)). Al giro delle 22:35: il numero nelle scorte e, se bastano per la cella che ne vuole 152, la Great Magma Furnace si ferma e Aron torna alle macchine |
| **Pelli nel tannino** | Kacia, leather workshop | Nyx a Kacia, Midnight del 28 | [scade 2026-12-29_22] Midnight del 29: Kacia finisce le sottili già conciate e dice quante; all'Evening ha promesso di guardarle, senza esito. Al giro delle 22:35: il numero nelle scorte, le altre restano a mollo |
| **Stazione di ricarica** | Chi è al banco, con una cella di Baldrik | Davide, 26 dicembre 18:49 | [scade 2026-12-30_02] Morning del 30, scritto al giro delle 22:35: rimandata, alla Midnight chi è in terrazza usa le forge. Si carica una delle celle staccate dalla centrale, una riga dentro il lavoro di chi è al banco, a big arc furnace freddo, con le parole dei [lavori fissi](allineamenti/progetti.md#lavori-fissi-di-ogni-giorno). Dopo ogni carica la scadenza si sposta di due giorni |
| **Fibra d'ibisco** | Kacia, Zone D | Davide, 28 dicembre 00:22 | [scade 2026-12-30_02] Afternoon del 29: la fibra era ancora attaccata, 14 fasci di nuovo a mollo. Si riguarda al Morning del 30, scritto alla Midnight: se si stacca si pulisce e si appende, poi il filatoio a motore ([decisione](allineamenti/decisioni.md#fibra-dibisco-vicino-casa)) |
| **Console di L.U.N.A.** | Non è su nessuna scheda | Pre-dawn del 23: ventisette relè, tutti liberi | [scade 2026-12-30_02] Pre-dawn del 30: un richiamo dentro un lavoro vero, perché il narratore la ricordi. Progetto sospeso finché Davide non decide; riserbo con gli estranei |

## A ogni giro o a ogni fase

| Cosa | Chi e dove | Da dove nasce | Quando, e che cosa si guarda |
|---|---|---|---|
| **Drone163** | Vera con un troll di scorta, strong room presso Gate 2 | Davide, 28 dicembre 18:20-18:29 | [ogni Pre-dawn] Una visita al giorno: la tattica, diversa dall'ultima del diario, e che cosa fare se funziona stanno nel [piano](allineamenti/drone163.md). Pre-dawn del 30: tattica 2, il Cubo; sale e acqua della prima visita sono rimasti accanto a lui. Al giro delle 02:35: l'esito va nel diario del piano e si dice a Davide; che cosa fa Vera al Morning lo dice il piano, in «Se qualcosa funziona» |
| **Componenti alieni** | Baldrik, prima di dormire | Davide, 26 dicembre 18:51 e 19:37 | [ogni Pre-dawn] Nel blocco del sonno Baldrik lucida ed esamina i componenti che propone `python3 strumenti/componenti.py`. Il Volt è smontato: i suoi pezzi vanno in rotazione come gli altri. Senza elenchi e senza accensione; esiti col [metodo](strumenti/componenti.md) |
| **Cubo, Lexicon, lingua aliena, Alien Machine Handbook** | Vera, le elfe, Baldrik, Iris e Julia | Davide, 22 dicembre 20:38-20:40 | [ogni Pre-dawn] La conoscenza si tiene viva dentro un lavoro vero. Se nei registri degli ultimi due o tre giorni uno di questi non compare, diventa la cosa breve prima del sonno di chi lo tiene. Il nome del fluido non si chiede più; che cos'è la fonte si chiede dentro la prova di accensione ([progetti](allineamenti/progetti.md#2-fonte-primaria-del-brak-ii)) |
| **Aron · manutenzione** · <!--aron-->Ultima verifica 29/12/26 · 18 in Energia. Confermate dal narratore 32 su 32. Nessuna macchina scaduta, né in casa né fuori: Aron fa un lavoro di progetto. Prossima scadenza 31/12/26 · Cooling beds.<!--/aron--> | Aron, Ironhaven | [Decisione](allineamenti/decisioni.md#manutenzione-nominata-vale-come-controllata) | [ogni giro] Scadenze e proposta in cima al [registro di manutenzione](allineamenti/manutenzione.md): fino a tre nomi per frase, con «service», e alla fine dice quali ha fatto. Senza macchine scadute riceve un lavoro di progetto |

## Se succede

| Cosa | Chi e dove | Da dove nasce | Quando, e che cosa si guarda |
|---|---|---|---|
| **Quanti mattoni per cottura** | Lollino, Arzazi e chi scarica la Great Magma Furnace | Davide, 29 dicembre 04:13 | [se si scarica una cottura alla Great Magma Furnace] Chi scarica dice il numero, che va nelle [rese](allineamenti/scorte.md#rese-per-turno). Il confronto è col forno elettrico, 18 mattoni o 16 vasi: se ne escono di più si lascia il forno elettrico e si rivedono il ritmo e il posto di Arzazi ([decisione](allineamenti/decisioni.md#mattoni-alla-great-magma-furnace)), e si dice a Davide |
| **Macchina dichiarata assente** | Aron | [Procedura](allineamenti/segnalazioni.md) | [se Aron, chiesta una macchina per nome, dice che non c'è] Si segna l'assenza nel diario, si verificano le prove e si prepara per Davide il testo per Ratiba, con data e turno. Una macchina solo non nominata non è assente |
| **Drone137** | Relitto | Gromm: ha sparato da est ed è stato respinto | [se c'è un nuovo contatto] Lo si dice a Davide. Nessun nuovo tentativo di cattura |
| **Mirfak e Oziggies** | Fuori dalla nave | Usciti dal portello all'Afternoon del 23 col fumo, non più visti | [se ricompaiono in una cronaca] Se tornano a mani vuote, Nymeris cura Mirfak |
| **Ospiti del 26 dicembre** | Thiggak, Kaldrak, Littletoe e Black Rose, accolti in Zone D | Partenza non narrata | [se compaiono in una cronaca] Riserbo su terrazza, ambienti privati, tecnologia aliena, L.U.N.A. e fucili; ciò che chiedono lo decide Davide |
| **Doghdba e Zippy** | Aeryth, gatehouse | Sazi, calmi e illesi all'Afternoon del 26 | [se una cronaca li dà affamati, feriti o agitati] Aeryth se ne occupa nel turno dopo |
| **Gundren e la mappa** | Gundren Ironskin | [Midnight del 24](registri/2026-12-24_22.md): Vera gli ha dato la mappa originale, lui ha copiato gli appunti ed è uscito | [se si pensa di coinvolgerlo in un ordine] Prima si verifica nelle cronache che sia in casa. La consegna della mappa non si ripete: la mappa non è più nel Gear di Vera |
| **Lavori di Gundren** | Gundren Ironskin, laboratorio e upper forge terrace | Davide, 29 dicembre 02:44: lavora a progetti suoi, probabilmente di chimica | [se in una cronaca compare qualcosa che nessun nostro ordine ha chiesto] Può essere suo, come l'acido nitrico del Pre-dawn del 29: va nelle scorte su una riga sua, si può usare e non si segnala a Ratiba. Vale anche per stanze nuove: ne ha scavate coi Ray Gun e non le abbiamo mai viste (Davide, 29 dicembre 09:13) ([decisione](allineamenti/decisioni.md#gundren-lavora-a-progetti-suoi)) |
