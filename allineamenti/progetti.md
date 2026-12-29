# Ironhaven · Progetti aperti

[Stato](../stato.md) · [Scorte e rese](scorte.md) · [Giro](../operativa/giro.md) · [Decisioni](decisioni.md#sistema-degli-ordini-semplificato)

Tabella di lavoro per scrivere gli ordini (Davide, 27 dicembre 2026). Ogni progetto ha un obiettivo che si riconosce finito, pezzi grossi fatti in parallelo, chi li fa, le scorte che servono e lo stato preso da cronache e Gear. Aspetta solo un pezzo che dipende davvero da un altro. Tre o quattro progetti aperti insieme, così si finiscono. La riga di un progetto vale come sua scheda. **Le quantità non si scrivono qui**: quanto c'è di una cosa sta solo nelle [scorte](scorte.md), e quanto rende un turno nelle [rese](scorte.md#rese-per-turno) (Davide, 29 dicembre 2026). Nello «Stato» si dice a che punto è il pezzo, senza il numero; nella colonna «Serve» che cosa serve, e quanto ne serve se conta. `pagina.py` rifiuta una quantità di scorta scritta in questa pagina. A ogni giro si aggiorna la colonna dello stato, poi si dà a ognuno il pezzo più grosso che può fare adesso; chi non ha un pezzo prepara le scorte dei progetti in arrivo.

La storia dei passi da 1 a 25 resta in [scala.md](scala.md) e [progetti.json](progetti.json), che non si aggiornano più a ogni turno.

Ogni «Stato» comincia con un segno: ✅ fatto, 🔄 si lavora adesso, ⬜ da fare, ⏸️ o ⏹️ fermo. Li legge la [pagina per il telefono](../operativa/pagina.md).

**Ultimo aggiornamento** · Pre-dawn del 29 dicembre (`2026-12-29_02`), con gli ordini del Morning del 29 riletti dal server.

**In ordine d'importanza** · Fonte primaria del Brak II · Lega alluminio-litio · Munizioni armor piercing · Officina delle canne · Telefono a selettore · Filatoio a motore · Binari della miniera

Qui sta lo stato di ogni pezzo e chi lo fa adesso. Quanto c'è di ogni cosa sta nelle [scorte](scorte.md). Che cosa guardare al prossimo giro, e che cosa cambia se un pezzo non riesce, sta nelle [attese](../attese.md) ([dove sta che cosa](../operativa/dove.md)).

## 1. Munizioni armor piercing

> **Sospeso** (Davide, 28 dicembre, 03:46): sabot, penetratori, inneschi, bossoli e montaggio fermi. Dalle 13:19 ferma anche la polvere: si finiscono i lotti cominciati e tutta la polvere nera va a Gundren.

**Obiettivo** · **300 colpi completi**, sabot con penetratore e tutto il resto, **coi materiali che il gioco usa già**: sabot di lega alluminio-litio [prodotta in casa](#7-lega-alluminio-litio) (Davide, 28 dicembre 03:29), bossoli e coppette d'innesco d'ottone, penetratori d'acciaio al tungsteno, polvere nera ([Davide, 28 dicembre 03:06](decisioni.md#trecento-colpi-coi-materiali-ideali)). La polvere che c'è va tutta a Gundren (Davide, 28 dicembre 13:19): da dove prenderla si decide quando Davide riapre. **Priorità di Davide**, 25 dicembre. Quanti pezzi ci sono di ognuno è nelle [scorte](scorte.md).

| Pezzo | Chi | Serve | Stato |
|---|---|---|---|
| Crosta di salnitro | — | — | ⏹️ **Non si raccoglie più** (Davide, 28 dicembre 13:19). Finita al Noon del 28: Nymeris ha lavorato l'ultimo sacco |
| Salnitro raffinato | — | — | ⏹️ Non serve più per la polvere (Davide, 28 dicembre 13:19). Resta in magazzino |
| Polvere nera | — | — | ⏹️ **Produzione chiusa** (Davide, 28 dicembre 13:19). Evening del 28 ✅: Varrik ha dato a Gundren tutta la polvere; alcuni contenitori nel suo zaino, gli altri in una cassa imbottita accanto al banco di caricamento ([decisione](decisioni.md#polvere-nera-basta-produrla-tutta-a-gundren)) |
| Penetratori di tungsteno | Iris al tornio; fermi dal 28 dicembre; al Noon del 28 solo l'utensile sagomato di Varrik | Acciaio al tungsteno, calibri | ⏸️ **Fermi** nella cassa imbottita dal 22 dicembre, ne mancano per arrivare ai bossoli pronti. A mano erano il **collo di bottiglia**. Noon del 28 ✅: utensile sagomato e fermo di Varrik, un penetratore in una passata sola passa i calibri di Iris. Produzione ferma finché Davide non riapre |
| Sabot | Iris | Lamiere di lega dalla nave; poi lega alluminio-litio prodotta in casa (Davide, 28 dicembre, 03:29) | ⏸️ **Produzione sospesa** (Davide, 28 dicembre, 03:37): prima i materiali della lega. Quelli fatti sono sul banco di caricamento. I montanti di lega non tagliati si tolgono dal Brak II ([Davide, 29 dicembre](decisioni.md#la-centrale-più-potente-mai-vista)) |
| Bossoli da 14,50 mm | Pressa a motore | Coppette d'ottone | ✅ Fatti e contati validi |
| Inneschi di rame | — | — | ✅ Caricati il 23 dicembre; la sede dei bossoli è su quella misura |
| Inneschi d'ottone | Nymeris | Miscela umida, coppette con incudinetta di Iris | ⏸️ Fermi: coppette da caricare quando Davide riapre |
| Montaggio delle cartucce | Julia con Lollino al banco di caricamento | Tutti i pezzi sopra | ⏸️ Banco pronto dal Pre-dawn del 28; **montaggio fermo**, primo lotto con tutti i penetratori pronti quando Davide riapre |
| Prova di un colpo | Da decidere | Una cartuccia finita | ⏸️ Al proofing bunker, dopo il primo lotto |

**Scorte da tenere** · vasi col coperchio (crudi di Vera e Lollino sulla rastrelliera, cottura dal Pre-dawn del 28), zolfo per l'acido. Carbone e potassa solo quando Davide riapre.

## 2. Fonte primaria del Brak II

**Obiettivo** · Prima accensione controllata della fonte aliena, con raffreddamento funzionante e arresto provato: **raggiunto alla Midnight del 28**. Ora una fonte **autonoma**, che fa girare da sola la sua pompa senza il Volt, e di cui si sa **quanto è potente** ([Davide, 29 dicembre](decisioni.md#fonte-autonoma-e-potenza-misurata)). L'apertura della fonte resta col sì di Davide, per prudenza.

| Pezzo | Chi | Serve | Stato |
|---|---|---|---|
| Nome del fluido e funzione della fonte | Vera e Baldrik | Lexicon, schema | ✅ Scritti sullo schema nel Gear di Baldrik, mai detti nel racconto dopo tre tentativi: non chiederli di nuovo |
| Pompa del raffreddamento | Baldrik | — | ✅ Con tubi, guarnizioni e interruttore, provata in circuito chiuso senza perdite; nel Gear di Baldrik |
| Collegamento della pompa al circuito alieno | Baldrik | Brak II sulla Central Promenade, fonte chiusa e spenta | ✅ Morning del 28: pompa fissata al telaio del Brak II, tubi alle bocche di raffreddamento, acqua dalla cisterna; gira col Volt senza perdite |
| Radiatore del raffreddamento | Baldrik | Tubi di rame, collettori, flange per i tubi della pompa | ✅ Afternoon del 28: imbullonato sul telaio del Brak II accanto alla pompa, flangia su flangia; 3,5 litri d'acqua, aria spurgata, la pompa gira col Volt e ogni giunto è asciutto |
| Cavi pesanti e interruttori dell'uscita | Varrik | Lingotti di rame, trafila | ✅ Evening del 28: capicorda imbullonati ai morsetti d'uscita della fonte, interruttore a coltello a due poli montato sulla sua base accanto |
| Quadro di comando con interblocchi | Aeryth | Comando a distanza di Aeryth | ✅ Evening del 28: collegato alla pompa e all'interruttore; chiave, pulsante d'arresto, relè della pompa e comando a distanza aprono ogni volta il circuito, provati con la lampada. Resta sulla scheda di Aeryth |
| Montaggio al Brak II | Baldrik guida, Varrik e Aeryth | Tutti i pezzi sopra | ✅ Evening del 28: 📜 "leaving the whole rig fully wired, safety-tested, and sitting ready for its first startup". Fonte chiusa e spenta, pompa provata col Volt |
| Comando a distanza | Aeryth | — | ✅ Evening del 28: collegato al quadro, col cavo dietro lo scudo, e provato con la pompa sul Volt; resta sulla scheda di Aeryth |
| Strumento ad ago per le prove | Aeryth | Nastro di nichel-cromo per lo shunt, galvanometro del quadro per la scala | ✅ Noon del 28: 📜 "heavy-current moving-needle ammeter … calibrated up to 60 amperes", sulla scheda di Aeryth, tarato contro lo strumento del quadro principale |
| Scudo d'acciaio e ceramica | Baldrik | — | ✅ In piedi davanti al Brak II sulla Central Promenade dal Morning del 28 |
| Prima accensione | Baldrik, Aeryth al quadro e al comando a distanza, Varrik alle lampade di prova | Montaggio riuscito; Davide avvisato al giro delle 14:35 e alle 18:52 del 28 | ✅ **Midnight del 28**: due avvii e due arresti di fila da dietro lo scudo, pompa sul Volt, le quattro lampade accese dalla sola fonte e spente dal pulsante d'arresto. 📜 "All four caged electric lamps burn bright and steady from the primary power source alone!" Radiatore tiepido, giunti asciutti. Ampere non detti come numero |
| Motore a vuoto | Baldrik guida, Aeryth avvia e legge lo strumento, Varrik collega il motore | Undicesimo motore di Julia, finito e provato all'Evening del 27: dal Pre-dawn del 29 è sulle lastre accanto al Brak II, con puleggia a gradini, interruttore e fusibile | 🔄 **Morning del 29**: il motore come carico al posto delle lampade, due avvii e due arresti. La pompa gira ancora col Volt. Poi Baldrik dice a Varrik quali pezzi alieni del suo zaino servono alla fonte per muovere da sola la pompa e dare tutta la potenza: ciò che nomina si monta, con le sue parole |
| Cella d'avvio con regolatore | Baldrik; proposta, sceglie il gestore | Una cella aliena attiva, culla d'acciaio, rete micro-YBCO, regolatore di motore, tutti nel Gear di Baldrik | ⬜ Da fare, a fonte chiusa e spenta. Prova: la pompa gira dal Brak II col Volt staccato |
| Pompa mossa dalla fonte | Baldrik, Varrik e Aeryth | Cella d'avvio, relè regolatore, volt letti, ciò che Baldrik dice al Morning | ⬜ Da fare, solo dopo aver letto i volt. Prova: la fonte parte e resta accesa col Volt staccato e tiene carica la cella |
| Voltmetro ad ago | Aeryth; proposta | Filo di nichel-cromo in serie, batterie da 12 volt per la scala | ⬜ Da fare insieme allo strumento per correnti grandi: senza volt la potenza non si calcola |
| Ventola e vasca grande | Baldrik; la vasca a chi è libero | Motore d'aria e regolatore di Baldrik; lamiera, acqua dolce | ⬜ Da fare. Serve prima di passare i 60 ampere |
| Potenza misurata | Aeryth, con Varrik ai carichi | [Strumento per correnti grandi](#9-strumenti-e-saldatura), carichi veri | ⬜ Da fare. Carico a gradini, guardando ogni volta cavi, interruttore e fusibile. Prova: volt e ampere detti a voce con un carico grosso, e quanto regge accesa |
| Pezzi alieni sulla fonte | Baldrik, che li ha tutti nel Gear | Gruppo valvola, condotti di niobio, involucro dell'unità ambientale, rete niobio-YBCO, componente di instradamento ([Davide, 29 dicembre](decisioni.md#la-centrale-più-potente-mai-vista)) | ⬜ Da fare, dopo aver misurato la fonte: prima l'uscita forte, niobio, instradamento e rete micro-YBCO. Ordine proposto nel [piano della centrale](centrale-aliena.md); l'involucro ambientale e le reti spezzate non servono |
| Stabilizzatore dal Volt | Baldrik | Il Volt smontato ([sì di Davide, 29 dicembre](decisioni.md#la-centrale-più-potente-mai-vista)) | ⬜ Da fare, dall'Evening del 29: solo se la pompa gira senza il Volt e i volt della fonte e di una cella attiva sono letti e vicini. Va sul ramo della pompa, non sull'uscita forte. Dal Volt ogni pezzo esce per nome e resta a Baldrik |
| Uso della fonte | Da decidere con Davide | Ciò che Baldrik dice mancare | ⬜ Rete della terrazza oppure cella dell'alluminio: domanda aperta a Davide. La fonte resta chiusa: aprirla solo col suo sì |

## 3. Binari della miniera

> **In pausa** per decisione di Davide (27 dicembre, 18:35): il minerale si porta col Brak. Vene segnate da Durin alle vecchie coltivazioni: ferro nativo, rame, galena, grafite; niente calcare.

**Obiettivo** · Carrelli ribaltabili su rotaie dal fronte di scavo alla promenade, tirati da un argano elettrico: un carico pieno arriva ai piedi dello skid way senza portarlo a spalle.

| Pezzo | Chi | Serve | Stato |
|---|---|---|---|
| Tracciato | Durin con Gromm | — | ✅ Misurato: 2860 passi fino alle vecchie coltivazioni, pendenze da 2 a 4 gradi. Servono 1334 rotaie da tre metri per le due file, 1340 con curve e giunti |
| Rotaie e traversine | Da decidere | Acciaio per circa 4 km di rotaia | ⏸️ **Ferme**: troppe per la forgia. Proposta a Davide: spola col Brak al posto dei binari. Acciaio da utensili in rastrelliera |
| Carrelli ribaltabili | Drogath con Fabbro | Acciaio, legno duro | 🔄 Uno pronto: il carro a ruote flangiate con culla e leva. Ne serve un secondo |
| Argano elettrico | Varrik, motore nuovo di Julia | Un motore: il decimo è per il filatoio | ⬜ Da fare: prima il motore |
| Tramoggia ai piedi dello skid way | Lollino con Varrik | Pietra, malta | ⬜ Da fare |
| Posa e collaudo | Drogath e Gromm la posa, poi Gromm carica e Varrik all'argano | Tutti i pezzi | ⬜ Dopo rotaie, argano e tramoggia |

## 4. Filatoio a motore

**Finito.** Gira col suo motore nell'angolo tessile di Zone D. Quanto rendono filatoio e telaio è nelle [rese](scorte.md#rese-per-turno). Serve per la tela, che si tiene per vestiti e tele: niente altre bende ([Davide, 29 dicembre](decisioni.md#basta-garze-la-tela-si-tiene)).

## 5. Telefono a selettore

**Obiettivo** · Da ognuno dei sei punti si chiama un altro punto girando la manopola, squilla solo lì e si parla a voce. Punti: terrazza della forgia, sala di Kacia, laboratorio, cancello con la strong room, postazione di Aron, imbocco dei tunnel secondari.

| Pezzo | Chi | Serve | Stato |
|---|---|---|---|
| Sei apparecchi con gancio | Vera e Aeryth | — | ✅ Fatti all'Afternoon del 27 |
| Centralino a selettore | Aeryth | — | ✅ Sulla parete accanto al tubo acustico |
| Sala di Kacia, laboratorio, cancello, Aron | Aeryth | — | ✅ Rispondono |
| Imbocco dei tunnel secondari | Aeryth | 19 metri di linea isolata di Varrik | ✅ Morning del 28: linea stesa, sesto apparecchio montato, suona. Alla prova rispondono Kacia e Nymeris; cancello, Aron e imbocco muti perché non c'era nessuno. **Progetto finito** |
| Uso negli ordini | Chi è lontano dall'abitante | — | ✅ Evening del 28: due chiamate riuscite. Durin dal centralino: Aron's post muto, Aron risponde dalla sala di Kacia. Nymeris dal telefono del laboratorio chiama il cancello e Arzazi risponde: funziona anche da una stazione all'altra ([Davide, 28 dicembre 12:45](decisioni.md#telefono-al-posto-del-tubo-acustico)) |

## 6. Officina delle canne

**Obiettivo** · Forare e rigare canne da 14,50 mm a macchina.

| Pezzo | Chi | Serve | Stato |
|---|---|---|---|
| Deep hole barrel boring rig | Baldrik, Iris | — | ✅ **Completa e pronta a forare** (Iris a Durin, Noon del 28): motore 8, cinghia, linea d'olio, boccole guida, testa di taglio a 14,50 mm, barra lunga, due staffe a V coassiali, pozzetto di ritorno e serbatoio pieno di emulsione |
| Barre da forare | Durin | — | ✅ Dritte, da 95 cm, intestate e centrate all'alesatrice orizzontale (Iris, Noon del 28) |
| Mechanical rifling bench | — | — | ✅ Rimesso dov'era da Ratiba il 27 sera (era un errore del gioco). Per Davide vale come trovato e funzionante (28 dicembre, 01:16): la rigatura della prima canna forata ci può contare |
| Canne forate | Iris | Perforatrice pronta | ✅ Evening del 28: le canne da 95 cm sono forate a 14,50 mm e provate col calibro a tampone |
| Rigatura | Iris | Mechanical rifling bench | ✅ **Midnight del 28**: seconda canna rigata dalla culatta alla volata. 📜 "Two 95-cm barrels stand rifled". **Progetto finito**: le canne rigate restano in magazzino ([Davide, 29 dicembre](decisioni.md#canne-rigate-in-magazzino)) |

## 7. Lega alluminio-litio

**Obiettivo** · Lega alluminio-litio prodotta in casa, in lastre ([Davide, 28 dicembre](decisioni.md#trecento-colpi-coi-materiali-ideali)). Prima le attrezzature, poi i materiali.

| Pezzo | Chi | Serve | Stato |
|---|---|---|---|
| Cella della soda | Vera | Vaso poroso, bacchette di carbone, salgemma | ✅ Due celle in funzione. Pre-dawn del 29 ✅: i vasi di soda forte sono in terrazza, accanto al recipiente a pressione; al Morning Vera continua a farne |
| Recipiente a pressione, dalla bauxite all'allumina | Durin con Fabbro il corpo, Varrik il coperchio; la prima carica Nymeris con Drogath | Bauxite macinata, soda forte, completi da lavoro | 🔄 Finito all'Afternoon del 28, manometro dalla Midnight. Pre-dawn del 29 ✅: soda forte e completi sono accanto al recipiente. **Morning del 29: prima carica**, bauxite macinata e soda forte, coperchio sui dodici bulloni e sulla guarnizione di piombo, in pressione tutto il turno col riscaldatore. Poi si lascia raffreddare chiuso e si filtra |
| Manometro del recipiente a pressione | Iris | Tornio | ✅ Midnight del 28: corpo d'ottone e acciaio con pistone, molla, ago e quadrante, avvitato nel coperchio. Il segno contro la valvola a leva non è narrato: si legge alla prima carica |
| Grembiuli e guanti per la soda calda | Nyx | 4 pelli finite | ✅ Midnight del 28: i completi sono fatti, grembiule lungo con le cinghie e manopole fino al gomito, ingrassati col sego. Pre-dawn del 29 ✅: appesi accanto al recipiente a pressione |
| Mattoni refrattari | Lollino con Arzazi | Caolino, bauxite | 🔄 Midnight del 28: la prima infornata cuoce nel forno dei vasi, Lollino la sorveglia; lui e Arzazi ne pressano altri tutto il turno. Morning del 29: se il forno è freddo Lollino li scarica e li conta, poi ancora mattoni. Si contano cotti. Le prossime cotture alla Great Magma Furnace, col calore del vulcano e senza legna ([Davide, 29 dicembre](decisioni.md#mattoni-alla-great-magma-furnace)) |
| Mulino a sfere per la bauxite | Durin con Fabbro; motore di Julia; cinghia di Aron; Drogath alla bauxite | Bauxite sulla terrazza, accanto al big arc furnace; filone segnato da Durin nei tubi profondi | ✅ **Finito alla Midnight del 28**: sfere temprate di Fabbro, dodicesimo motore, cinghia di tela di bast di Aron; la prima carica è macinata fine. Bauxite spaccata in un mucchio accanto. Morning del 29: Drogath macina altre cariche |
| Grafite per le celle | Drogath; Gromm col Brak; Iris la taglia | Vena segnata da Durin alle vecchie coltivazioni (📜 "the black baked graphite layer") | 🔄 Midnight del 28: il primo carico è alla baia di carico, gli altri ancora alle vecchie coltivazioni. Pre-dawn del 29 ✅: Gromm ha portato il carico in terrazza, in un mucchio asciutto accanto al motorized lathe. Morning: va per quelli rimasti; Iris ne taglia anodi e lastre di catodo |
| Recipiente chiuso di piombo, per la criolite | Varrik al Noon del 29, se Fabbro ha colato i lingotti ([Davide, 29 dicembre](decisioni.md#recipiente-di-piombo-a-varrik)); il piombo lo fonde Fabbro | Piombo, fluorite, acido | ⬜ Da fare. Acido ✅: l'acido forte è pronto. Piombo 🔄: la galena è accanto alle forge elettriche e alla baia di carico; **Morning del 29** Fabbro la fonde nei crogioli col ferro nativo, che prende lo zolfo, e cola lingotti. Fluorite: sacchi mai usati sulla terrazza e vena nella pegmatite |
| Filtro e vasche per l'allumina | Nymeris | Tela di bast, vasche | ✅ Midnight del 28: vasca di raffreddamento chiusa e calafatata, secondo filtro di tela doppia sopra la vasca di lavaggio, vassoi di lamiera per asciugare; filtro e vasca di decantazione dall'Evening. L'allumina si cuoce nel forno dei vasi, in vasi col coperchio: niente da costruire |
| Cella grande dell'alluminio | Iris le parti di carbone; cassa d'acciaio e mattoni da assegnare | Mattoni cotti, grafite, criolite, sbarre di rame, corrente da misurare | 🔄 **Morning del 29**: Iris taglia dalla grafite gli anodi con le aste filettate e le lastre di catodo per il fondo. Poi: cassa d'acciaio chiodata (Durin con Fabbro), rivestimento di mattoni (Lollino), sbarre di rame (Varrik), e da dove prende la corrente. I lingotti di rame sono finiti (Kacia, Pre-dawn del 29): prima delle sbarre va fusa la malachite |
| Minerale di litio | Durin | Pegmatite nei tubi secondari, due chilometri giù, dentro casa | 🔄 **Morning del 29**: Durin legge la muscovite pegmatite intrusion, segna col gesso lepidolite e spodumene e ne porta a casa un primo carico. Mai trovato finora |
| Cella piccola del litio | Da assegnare | Grafite, ferro | ⬜ Da fare |

## 8. Casse e secondo carro

**Obiettivo** · Il carro arriva, lascia a Kacia la cassa piena, prende quella vuota e riparte ([Davide, 29 dicembre](decisioni.md#casse-per-kacia-e-secondo-carro)). Va nei buchi: fonte e lega vengono prima.

| Pezzo | Chi | Serve | Stato |
|---|---|---|---|
| Casse tutte uguali, col contenuto scritto sopra | Un nano con Fabbro, da scegliere | Lamiera d'acciaio, dal ferro nativo | ⬜ Da fare, con l'acciaio che avanza dalla cassa della cella dell'alluminio |
| Secondo carro, su misura per le casse | Un nano con Fabbro, da scegliere | Acciaio per telaio, ruote a flangia, assi e perni | ⬜ Da fare dopo le casse, gemello del carro con la culla |

## 9. Strumenti e saldatura

**Obiettivo** · Misurare la corrente e il calore, e saldare l'acciaio: i primi tre passi della [scala tecnologica](tecnologia.md#prossimi-gradini) ([Davide, 29 dicembre](decisioni.md#scala-tecnologica-e-primi-tre-passi)). Va nei buchi: fonte e lega vengono prima, e nessun lavoro della lega aspetta questi pezzi.

| Pezzo | Chi | Serve | Stato |
|---|---|---|---|
| Strumento ad ago per correnti grandi | Aeryth, che ha fatto quello da 60 ampere; proposta, sceglie il gestore | Dieci nastri di nichel-cromo affiancati per lo shunt (quanto ce n'è è da verificare), morsetti di rame, scala segnata contro lo strumento che c'è | ⬜ Da fare, dopo la prova della fonte col motore; **non aspetta i buchi**, serve a misurare la fonte. Prova: l'ago dà un numero, detto a voce, con un carico grosso |
| Termocoppia per forni e cella | Iris; proposta, sceglie il gestore | Filo di nichel-cromo, filo di nichel dal minerale, tubetto di ceramica, galvanometro | ⬜ Da fare. Prova: l'ago sale e scende col calore del forno, e la scala è segnata |
| Saldatura ad arco | Varrik o Baldrik; proposta, sceglie il gestore | Corrente e reostati delle forge elettriche, elettrodi di grafite, pinza isolata, bacchetta d'acciaio, maschera scura | ⬜ Da fare; se è pronta prima, serve alla cassa della cella, alle casse e al carro. Prova: due lamiere unite che tengono l'acqua |

## In pausa e in coda

- **Bronzo, poi acciaio inossidabile** · a lega alluminio-litio finita, nessun ordine prima ([Davide, 29 dicembre](decisioni.md#leghe-dopo-quella-della-nave)). Prima del bronzo si verifica quanto stagno resta.
- **Posta pneumatica** · in pausa dal 27 dicembre. Ruota e cassa del ventilatore di Aeryth pronte.
- **Attrezzi di Aron** · mancano lesina e aghi d'acciaio, da fare quando c'è cuoio da cucire.
- **Motori** · Julia monta il tredicesimo al Morning del 29, dopo la notte nella nicchia calda; l'undicesimo fa da carico alla fonte. Quanti sono e dove stanno è nelle [scorte](scorte.md).
- **Vasca dello zinco** · sospesa ([Davide, 28 dicembre 02:11](decisioni.md#vasca-dello-zinco-sospesa)). Lo zinco viene dalla storta. La vasca è costruita e a tenuta, mai usata.
- **Idee non scelte** · maglio con la Repeated Motion Stone e primo drone, proposte di Claude del 26 dicembre. Non aspettano una risposta.
- **Bottino del primo carro** · Davide, 24 dicembre: Baldrik tiene nel suo Gear tutto il [bottino](artefatti.md). Quattro piastrelle ceramiche ci sono già; due sono state deposte fuori corsia sulla promenade e passano a lui quando un suo ordine ha spazio. Brak e quattro pietre restano a Gromm.
- **Mech suit** · manca il controllo dell'equilibrio e batterie che reggano la corrente di spunto. Quando Davide decide.
- **Silenziatore e fucile da cecchino di Nyx** · decisi il 12 dicembre, mai fatti.
- **Vetro nel crogiolo col Ray Gun, stazione a quattro celle** · rimandati.
- **Creste vetrificate fra Cliffs Foot e il relitto** · solchi di slitta d'acciaio, segni di scalpello, attrazione magnetica sugli attrezzi di ferro ([05](../fonti/05.md)). È una missione fuori casa: la decide Davide.

## Lavori fissi di ogni giorno

- **Aron** · manutenzione, rapporto alla Midnight.
- **Kacia** · totali delle scorte e carenze al Pre-dawn, a Nymeris.
- **Baldrik** · prima di dormire, i componenti alieni proposti dal programma; il Volt è fra i suoi dal Pre-dawn del 28 ([componenti](componenti.md)).
- **Stazione di ricarica** · una carica ogni due giorni, alternando una cella di Baldrik e il Volt: una riga dentro il lavoro di chi è al banco, che con la scusa di ammirarla nomina i pezzi alieni che la compongono (Davide, 26 dicembre 18:49). Nell'ordine 📝 "the alien stabilizer and regulator box", senza «salvaged». Niente Ray Gun in carica; mai col big arc furnace acceso né con un'altra carica grossa. La prossima data è nelle [attese](../attese.md).
- **Drone163** · una visita al giorno, al Pre-dawn, secondo il [piano](drone163.md).
- **Abitanti** · coi loro [mestieri](decisioni.md#mestieri-degli-abitanti): Aron manutenzione; Kacia magazzino, viveri, conti e cuoio; Arzazi ai mattoni refrattari con Lollino; Lollino ceramica e muratura; Fabbro fucina. Si nominano negli ordini a ogni turno fino al 29 dicembre circa.
