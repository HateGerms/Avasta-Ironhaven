# Avasta – Guida ai prompt (manuale operativo)

**In una riga**: ogni prompt ha **massimo 3 frasi d'azione**, dense di specifiche e di numeri, in inglese, entro 500 caratteri e con i soli caratteri ammessi. **Per ogni personaggio una sola tappa nuova per turno**, cioè l'attrezzo o il lavoro che il narratore ha indicato come mancante, messa nella prima frase. Il perché sta nelle leggi misurate (sezione 2).

Fonti: cronache complete dei personaggi (14 ott – 10 nov 2026); analisi quantitativa del 9 nov (circa 900 resoconti, 313 con prompt); taratura dell'accelerazione del 10 nov (07); indicazioni di Davide. Legenda: ✅ verificato nelle cronache · 🗣 detto da Davide · ❓ ipotesi non dimostrata.

## 1. Formato (se è sbagliato, il gioco rifiuta il prompt)
- **Inglese**, **imperativo in seconda persona** ("Forge…", "Take…", "Apply your expertise…"). Il prompt è la volontà del personaggio stesso.
- **Nessuna voce che parla**: niente "my King", "big brother" o frasi che sembrano dette da un altro personaggio (il narratore può credere che l'ordine venga da qualcun altro).
- **Da 1 a 500 caratteri, spazi inclusi.** Contare sempre con lo script.
- **Caratteri ammessi**: lettere, cifre, spazio e . , ' ! ?
- **Caratteri vietati**: trattino "-", due punti ":", "#", ";", parentesi, virgolette doppie, "/" e ogni altro simbolo. ✅ (il gioco ha rifiutato prompt con "-" e ":")
  - Parole composte senza trattino: "long range", "steel core", "bolt action", "point contact".
  - Etichette senza "#": "Exterior Gate 1", "Inner Siege Gate 2", "Relay 24".
  - Al posto dei due punti, una frase nuova.
  - "L.U.N.A." e l'apostrofo ("Durin's") sono ammessi.
- **Consegna a Davide**: in chat, un blocco di codice per personaggio, con il conteggio dei caratteri accanto al nome. Ordine: Durin, Baldrik, Gromm, Drogath, Nymeris, Aeryth, Varrik.
- **Una sola versione per turno.** Se un batch va corretto dopo la consegna, dire chiaramente quali prompt sostituiscono quali: Davide incolla subito, e le correzioni tardive vanno perse (✅ l'8 nov sono entrate in gioco versioni vecchie). Se Davide lo chiede, ridare il batch completo del turno, tutti e sette, anche quelli invariati.

## 2. Le leggi misurate (il perché)
Misure automatiche e grezze (conteggio di titoli e parole), ma con tendenze nette. Le leggi 11-25 vengono dalla taratura, dai turni del 10 nov e dai prompt di Krystil (prove e parole del narratore in 07).

1. **Budget fisso: 2-3 scene per resoconto.** ✅ Ogni resoconto ha quasi sempre 3 scene con titolo (59% esattamente 3, 98% tra 2 e 4) e 300-400 parole, **qualunque sia la lunghezza del prompt**. Dal 7 nov la media è 2,8 scene. Ogni turno vale **4 ore di gioco**.
2. **Il narratore esegue circa 3 frasi del prompt.** ✅ Con 3 frasi ne ignora in media 0,7; con 4 ne ignora 1,2; con 5 ne ignora 1,8; con 6 ne ignora 2,2; con 7 ne ignora 3,8. La **prima frase** è la più rispettata, le ultime le meno.
   → **Massimo 3 frasi d'azione**, ciascuna densa (oggetto, destinatario, misure, numeri, etichette). La cosa più importante **per prima**. Il narratore poi ordina le scene secondo logica, non secondo l'ordine del prompt.
3. **Frasi senza effetto visibile: toglierle.** ✅ Vincoli generici ("Preserve antibiotic production": 3 volte su 3 nessuna traccia; "Report anything unusual to Durin"; "Keep the lookout ledge manned"; "Follow skilled guidance"; "Wake Durin if anything approaches") e compiti-coda ("then train X as marksmen": chiesto 3 volte in fondo, mai eseguito). Costano 30-60 caratteri e non producono nulla.
4. **Gli eventi condivisi costano una scena a ogni presente.** ✅ Il narratore fa una sola simulazione e la racconta a ognuno: in media il 21% delle scene è un doppione dello stesso evento. Assemblea del 7 nov ("gather everyone", "meet X to divide the project"): scena di consiglio in 5 resoconti su 6, e a Baldrik è rimasta una sola scena di lavoro. Prova e taratura del fucile dell'8 nov: **8 scene su 18** per un solo evento.
   → Alle prove e alle riunioni solo chi serve davvero. Non scrivere "then help zero / watch the test" a chi non è indispensabile. "Gather everyone" solo per decisioni vere.
5. **Quantità: il narratore consegna esattamente il numero chiesto, se è fattibile.** ✅ Quindi **un numero basso è un tetto**: Durin ha portato 80 lb perché ne avevamo chieste 40+40, mentre Arzazi da solo, senza prompt, portava 300-400 lb a turno. Se il numero è troppo alto, il narratore dà ciò che entra nelle scene disponibili (100 cartucce chieste → 40 fatte in una scena).
   → Chiedere numeri **alti ma plausibili** (tarature nella sezione 5). ⚠️ Vale per **trasporti e produzioni rodate** (10 nov: 500 lb di carbone e legna chieste a King e Arzazi, eseguito). **Non vale per i dispositivi nuovi fatti a mano** (legge 14).
6. **Slancio dell'autopilot: dura un turno.** ✅ Nel turno senza prompt resta circa un terzo dell'effetto del prompt precedente, poi quasi nulla.
   → Prompt a ogni turno sui progetti prioritari. Se un turno salterà, il prompt precedente deve già contenere il "poi". L'autopilot va bene per i troll di guardia.
7. **Notte e riposo.** 🗣 Davide non ha mai visto uno stato di stanchezza nel campo Health; altri giocatori dicono che compare **se non li si manda mai a dormire**; in autopilot i personaggi vanno a dormire da soli. ✅ Nelle cronache il narratore fa **crollare dal sonno** solo chi ha fatto sforzi fisici pesanti e prolungati (soprattutto i troll dopo i trasporti), e allora si perde un turno intero. ✅ Un prompt di **solo riposo** produce 2 scene vuote.
   → Un sonno al giorno è obbligatorio. A Midnight: **un compito leggero e utile, poi "Then sleep"**. Mai lavoro pesante di notte, mai saltare il sonno. Il sonno però dura più di un turno: vedi legge 15.
8. **L.U.N.A.: solo hardware misurabile.** ✅ Il narratore rifiuta le capacità astratte ("see, hear, understand and reason": in gioco Baldrik ha risposto "She has no mind" e poi "We need millions of logic gates… we need solid-state switches") e concede solo pezzi concreti con una funzione verificabile (sensori, relè, diodo). La strada l'ha indicata lui: **stato solido**. ✅ Dal 10 nov logica e memoria funzionano già con i **transistor su galena** fissati con la gommalacca: è la via corta (04, strategia 2); forno ad arco e silicio puro sotto vuoto sono un miglioramento per dopo.
   → Chiedere sempre oggetti contabili con una prova misurabile. Mai "make her think / understand / superintelligence".
9. **Il Gear si aggiorna con un turno di ritardo.** 🗣 Un oggetto appena fabbricato spesso non compare nell'inventario nello stesso turno, ma appare nel turno dopo **senza scrivere nulla** (✅ il fucile di Nymeris e Kingsbane di Drogath sono comparsi così il 10 nov).
   → **Niente "equip yourself" per gli oggetti appena fatti.** Aspettare un turno e guardare la scheda. Usarlo solo se dopo un turno l'oggetto manca, o se è finito a qualcun altro (✅ Kingsbane era da King: alla richiesta il narratore gliel'ha fatto riprendere).
10. **Il metodo concreto funziona.** ✅ Dal 7 nov sera (prompt concreti, etichette, numeri) la quota di parole del prompt ritrovate nel racconto è passata dal 22-27% al **49%**, e le frasi ignorate da 1,4-1,9 a **0,4** per prompt. I prompt astratti di prima ("Develop the ability to…", "Progress from… to…") erano quelli meno eseguiti.
11. **Chiedere di più non dà di più: circa una tappa vera per personaggio per turno.** ✅ (10 nov) Che il prompt chieda 1 tappa o 6, il narratore ne concede circa una (due se sono piccole e i prerequisiti esistono). Tre tappe in fila nello stesso prompt (forno ad arco → silicio → barra purificata): fatta la prima, tentata e fallita la seconda, la terza ignorata.
    → **Una tappa nuova per personaggio per turno, nella prima frase.** Le altre due frasi: un lavoro rodato con il numero, una delega, una verifica.
    ✅ Conferma (10 nov: Noon, Afternoon, Evening): con una sola tappa nuova a testa e gli attrezzi pronti il narratore ha concesso **tutte e 3 le frasi** a quasi tutti. Il tetto vero è 3 frasi; la legge limita le tappe nuove senza attrezzi.
12. **Il salto lungo dà zero.** ✅ (10 nov, laser a gas chiesto ad Aeryth con tutte le sotto-parti elencate) Se mancano i prerequisiti, il narratore giudica il dispositivo intero, lo dichiara impossibile ("Knowing when to stop"; "the machine is impossible") e produce **solo carta** (roadmap, progetti). Elencare le sotto-parti nella stessa frase non le fa costruire. Al secondo turno avvia un solo attrezzo di base. Parole sue: "If you ever want advanced tools, you have to build the basics first."
    → Mai chiedere un dispositivo i cui attrezzi non esistono. Chiedere l'attrezzo.
13. **Il narratore nomina sempre l'attrezzo che manca.** ✅ Ogni rifiuto contiene il nome preciso dell'ostacolo ("a sealed chamber and a proper vacuum pump"; "encasing the parts in hardened shellac"; "a high-temperature glass-blowing furnace"). È la mappa della strada.
    → Al turno dopo ordinare **esattamente quell'oggetto, con le sue parole**, un attrezzo per frase. Tenere in 07 l'elenco degli attrezzi nominati.
14. **Lavoro di precisione a mano: circa 3 pezzi per turno.** ✅ (10 nov) 12 e poi 40 transistor chiesti; 1 preparato in mezz'ora, 3 in un turno intero. Un numero alto qui non serve.
    ✅ **Corretto al Noon del 10 nov**: con supporto a vite, banco su sabbia e gommalacca sui contatti, **8 su 8 più una porta logica e una memoria da un bit** nello stesso turno. Il limite era l'attrezzatura.
    → Per un dispositivo nuovo: prima l'attrezzo che lo rende veloce (supporto, banco, fissaggio) e 6-8 pezzi; quando riesce, raddoppiare il numero a ogni turno finché il narratore dà meno.
15. **Il Pre-dawn dopo una Midnight di riposo vale meno di mezzo turno.** ✅ (10 nov) Chi va a dormire a Midnight si sveglia verso le 5:30 ("You woke up around five-thirty"; "at dawn"; "rose before dawn"): al lavoro resta circa mezz'ora. Il sonno costa quasi due turni. (Il 9 nov il Pre-dawn aveva reso di più: non è una regola fissa, ma non ci si può contare.)
    → Nel Pre-dawn **un solo compito breve** per chi ha dormito; il lavoro vero comincia al Morning. I troll di guardia notturna lavorano normalmente.
16. **Lavori che si disturbano.** ✅ (10 nov) La forgia pesante sulla upper forge terrace fa tremare il laboratorio che sta sotto: "the microscopic copper wires slipped right off their sweet spots on the crystals".
    → Mai forgia a martello e lavoro di precisione nello stesso turno, finché i contatti non sono fissati e il banco non è isolato. Prima di consegnare un batch controllare luoghi e macchine: un solo motore elettrico, un solo tornio, un solo banco di rigatura.
17. **Gli altri giocatori costano scene.** ✅ (10 nov) Il briefing di Krystil è costato una scena ad Aeryth e una a Nymeris; le richieste di King e di Krystil occupano parte di una scena di Durin quasi a ogni turno.
    → Contare **2 scene di lavoro per Durin**, non 3. Non si può evitare: tenerne conto nelle quantità.
18. **La delega funziona come prima frase del prompt di Durin**, con nomi e numero. ✅ (10 nov: "Ask King and Arzazi to haul 500 pounds of charcoal and firewood to the upper forge terrace" → eseguito nello stesso turno.) Kacia organizza le scorte e King le dà retta. Funziona anche dalla prima frase di Aeryth (cenere, conteggio delle scorte), e si può chiedere nella stessa frase un'altra cosa alla stessa persona ("…and ask King what weapon of his own he wants").
19. **Il narratore fa esattamente ciò che è scritto.** ✅ (9-10 nov) "Brass cartridges" ordinate senza dire la palla → 85 cartucce con palla di piombo semplice, non perforanti. 🗣 "Bisogna essere precisi negli ordini."
    → Per ogni oggetto scrivere **le caratteristiche che contano**, non solo la quantità. Munizioni: sempre "copper jacketed steel core".
20. **Plausibile e a versioni, non "reale".** ✅ Il narratore non applica la fisica reale in senso stretto: concede ciò che è plausibile, concreto e costruito a passi (i nostri transistor su galena; l'armatura invisibile MK.6 di un altro giocatore).
    → Non scartare un'idea perché "non esiste": descriverla come una serie di oggetti concreti con una funzione misurabile, **una versione alla volta** (MK.1 piccola, poi MK.2). Restano le leggi 11-13: niente salti, un attrezzo per volta; i limiti fisici noti li applica (silicio fuso all'aria: ossidato).
21. **Un salto di zona occupa tutto il turno.** ✅ (Varrik, 10 nov Evening) Con "go west to Rocky Shores" come prima frase: 4 ore di marcia, tutte le scene. Eseguiti solo i piccoli compiti lungo la strada; il compito da fare all'arrivo slitta al turno dopo.
    → A chi viaggia: il comando per primo, poi al massimo una cosa da raccogliere strada facendo. I compiti all'arrivo vanno nel prompt del turno successivo.
22. **Le azioni di parola costano poco.** ✅ (10 nov: prompt di Krystil; Midnight di Durin) Chiedere, riferire, chiudere a chiave, controllare un elenco: il narratore ne mette 4-5 in una scena sola. Durin ha dato due incarichi a Krystil in una scena.
    → Si possono unire più domande o richieste in **una sola frase**, e usarle per avere fatti sul mondo quasi gratis. La frase conta comunque come una delle 3.
23. **Un dato scritto in un registro non compare nel racconto.** ✅ (10 nov Midnight: polvere pesata, "wrote the final numbers down", numero mai detto)
    → Quando serve un numero, farlo **dire a voce a qualcuno** ("tell Durin how many…") oppure chiederlo a Kacia: così entra nel resoconto.
24. **L.U.N.A. cresce anche con l'uso e con i collegamenti.** ✅ (prompt di Krystil, 10 nov) Dati concreti su schede più un confronto con una risposta già nota: funzione nuova accettata in un turno ("compare its suggested routes against our known safe paths"). Collegare due cose che esistono e provarle: una scena ("a supervised test linking Nymeris memory register to LUNA").
    → Un passo di questo tipo a turno, come terza frase, senza attrezzi nuovi. Resta la legge 8: sempre un oggetto, una funzione e una prova.
25. **La delega a un personaggio di un altro giocatore arriva un turno dopo.** ✅ (Krystil, 10 nov) Il suo giocatore deve scriverla nel proprio prompt. Nominare la persona e la cosa esatta, e non contarci per il turno in corso. ❓ Un invito di un altro giocatore ai nostri, messo in fondo al suo prompt, non toglie scene a chi ha un prompt pieno (un caso solo).

**Non dimostrati** ❓ (costano poco, usarli senza contarci):
- "Apply your expertise in [campo]": utile quando si dà a un personaggio un campo nuovo, perché dichiara la competenza.
- "Read the stone": ha trovato minerali nuovi (zinco, bauxite), ma la quantità dipende dal numero chiesto.
- "Masterwork": entra nel nome dell'oggetto nel Gear; usarlo per armi, attrezzi e macchine finite.
- "Read the wind" e "elven precision": il narratore li riprende nel racconto.
- "List in the laboratory log exactly what limits…": il 10 nov ha prodotto l'elenco degli ostacoli, ma il narratore li nomina comunque quando rifiuta.

## 3. Come si costruisce un batch (procedura)
1. **Leggere i resoconti di tutti e 7 i personaggi.** Per ognuno: quali frasi sono state eseguite, quali saltate; quantità ottenute rispetto a quelle chieste; cosa il narratore dice che **resta da fare** o **che manca** (spesso lo scrive nell'ultima scena); oggetti ed etichette nuove; scene occupate da altri giocatori; a che ora si sono svegliati.
2. **Aggiornare i documenti** (07 risultati, 04 stato, 03 e 05 se serve). Il resoconto vince sempre sul documento.
3. **Scegliere i colli di bottiglia del turno**: per primi gli **attrezzi nominati dal narratore** (legge 13), poi la strategia di 04. Assegnare le persone dove servono (00: nessun mestiere fisso, tranne i troll).
4. **Fare la griglia**: 7 personaggi × 3 scene (Durin 2; chi cambia zona 0). Per ogni personaggio **una tappa nuova** più al massimo due attività rodate. Se parteciperà a un evento condiviso (prova, riunione, consegna), quell'evento è una delle sue 3.
5. **Controllare i conflitti** (legge 16): chi martella e chi fa lavoro di precisione; chi usa il motore, il tornio, il banco di rigatura, il micromanipolatore.
6. **Scrivere ogni prompt** con lo schema della sezione 4 e i numeri della sezione 5.
7. **Controllare** con lo script (lunghezza e caratteri) e con la checklist (sezione 8).
8. **Consegnare** in chat, una sola versione.
9. **Registrare in 07** i prompt con una previsione numerica, per poter tarare al turno dopo.

## 4. Schema del prompt
- **Frase 1 – il compito principale**: verbo, oggetto, destinatario, specifiche, numero. Per i progetti nuovi è **l'attrezzo che manca**. Uno scopo in poche parole solo se informa ("for Gromm's Gatling gun").
- **Frase 2 – il secondo compito** o il proseguimento, con specifiche e numero.
- **Frase 3 – il terzo compito, la verifica o la guardia.**
- Dentro le frasi: **risorse esistenti con le etichette** ("on the lathe bed boring machine", "with Baldrik's drawing dies"); **qualità** ("masterwork") per gli oggetti finiti; sicurezza solo se specifica ("proof test it from behind cover").
- **Armi nuove**: dire sempre **chi la porta e quanto pesa** ("portable, light enough for an elf", "under 150 pounds so Gromm can carry and fire it"). ✅ Senza, un "sniper rifle" è diventato un cannone da muro da 70 lb.
- **Tappe importanti**: "…then hold a grand celebration once you judge it complete" funziona da indicatore di completamento (la festa compare solo se l'obiettivo si chiude nel turno).
- **Delega**: come prima frase o prima metà della prima frase ("Ask King and Arzazi to haul 400 pounds of…, and…").
- Niente aperture decorative, niente vincoli generici, niente quarta e quinta attività.

Esempio (228 caratteri):
```
Forge the 6 identical bolts of Gromm's Gatling gun, each with a spring striker and extractor, sized to Nymeris's brass cartridges. Check all 6 with calipers so they interchange. Then forge 100 copper jacketed steel core bullets.
```
Frase 1: oggetto, destinatario, specifiche, numero. Frase 2: verifica concreta. Frase 3: secondo compito con numero alto.

Esempio di attrezzo nominato dal narratore (339 caratteri, 10 nov Noon):
```
Set 8 galena point contact transistors on your board, sealing each contact with a drop of hardened shellac as soon as the galvanometer shows the best spot, and write the measured current gain of each in the laboratory log. Wire 3 of them into one logic gate and 2 into a flip flop that stores one bit, and prove both with the galvanometer.
```

## 5. Tarature e casi particolari
**Quanto entra in un turno (4 ore)** ✅
- Cartucce a mano: circa 50 in 2 scene (30, 40, 50, 50 nei quattro turni osservati).
- Proiettili perforanti: 50 in 1 scena di Durin.
- Canne: forgiarne 6 e forarne 2 a mano in un turno; col motore elettrico 4 forate in 1 scena; 1 rigata col motore in un Pre-dawn corto.
- Un fucile da cecchino: circa 2-3 turni di due persone, più 1-1,5 turni per il mirino.
- Primo motore elettrico: 1 turno in tre.
- **Forgia pesante: un gruppo di pezzi per turno** (10 nov: 2 piastre della Gatling in un turno; il solo blocco della camma in un altro).
- **Transistor a punta di contatto**: circa 3 per turno a mano libera; **8 per turno più due circuiti** con supporto a vite, banco su sabbia e gommalacca (10 nov).
- **Lappatura e finitura a mano** (cilindro di una pompa, flange di una camera): un turno intero ciascuna.
- **Rigatura col motore**: 5 canne e 6 camere in un turno, più lavoro al tornio (Durin, 10 nov Noon).
- **Palle perforanti a mano (swage), in due**: circa 70 a turno (chieste 150). **Ottone**: 60 lb in un turno (numero chiesto). **Inneschi**: 200 in una scena. **Transistor**: 16 in due ore. **Montaggio di un'arma con i pezzi pronti**: una scena.
- **Salto di zona**: un turno intero; spedizione in una zona confinante: almeno 3 turni.
- **Arco elettrico**: una fusione da un'ora a raffiche dal banco batterie dà "a decent lump" di silicio; la dinamo non regge un arco lungo.
- Minerale: 270 lb con un nano e un troll (numero chiesto); storicamente 300-500 lb a turno per la squadra dei trasporti. Chiedere **400-500 lb**. Delega a King e Arzazi: 500 lb di combustibile in un turno.
- **Una tappa tecnologica per personaggio per turno** (legge 11); gli obiettivi enormi danno zero (legge 12).

**Midnight e Pre-dawn** (leggi 7 e 15)
```
Draw the full plan of the Gatling cam housing on bark and list every part still missing. Then sleep in the Dwarven Engineers' Suite.
```
Compiti leggeri adatti a Midnight: disegni e progetti, procedure scritte, conteggi di magazzino, controlli, avviare processi lenti (ricottura, asciugatura, carbonaia, bagni elettrolitici), insegnare a un apprendista. ✅ Il 7 nov "sketch the remaining steps for the rifling machine" ha prodotto i progetti su corteccia.
Pre-dawn per chi ha dormito: un solo compito breve, da mezz'ora (preparare il banco, accendere il forno, montare un pezzo già pronto).

**Turno impostato in anticipo** (Davide dorme o lavora)
- "If X is not finished, complete it first. Then…" ✅ Il narratore salta ciò che è già fatto e prosegue. Conta come una delle 3 frasi. ⚠️ Non usarlo per chiedere una seconda tappa nuova dopo una prima non ancora verificata (10 nov: la seconda è fallita).

**Guardia dei troll** 🗣 niente micromanagement
- Una frase sola: "Coordinate the watches with Gromm and Arzazi so the gates are never unguarded." Per i troll la guardia è una scena utile. Ai crafter non dare frasi di vedetta.

**Miniera**
```
Take Drogath into the deep tubes and read the stone with your dwarven intuition to find the richest copper vein. Bring back 400 pounds of copper ore and 100 pounds of zinc ore with Drogath digging and carrying.
```
Nominare i minerali e i numeri. Un nano legge la pietra, un troll scava e porta.

**Viaggio tra zone** (regole complete in 01; legge 21)
```
go west to Dire Jungle with Aeryth. On the way pick up any clean white shells you see.
```
- Il comando è la prima frase, nel prompt di **ognuno** di quelli che partono; i compagni si nominano con "with", purché abbiano anche loro il comando. Mai "move the group" o "lead everyone".
- Chi è fuori regione è senza contatto: i suoi prompt devono bastare a sé stessi e **non contenere segreti** (posizione di Ironhaven, L.U.N.A., armi da fuoco).
- Chi parte da zero (un personaggio appena nato) può chiedere solo cose fatte con pietra, legno e fibre.

**Delega agli altri abitanti** (Bobo, Kacia, King, Arzazi, Krystil) 🗣 Davide ci tiene: la delega resta sempre.
- Per nome e con il numero, dentro la prima frase: "Ask King and Arzazi to haul 400 pounds of copper ore with the sled." Solo compiti non critici: possono sparire (crediti finiti). Con i personaggi altrui è sempre una richiesta, mai un ordine garantito.
- Kacia: scorte, raccolte, organizzazione. King e Arzazi: trasporti. Bobo: aiutante di Baldrik. Krystil: ricognizione e informazioni (dove si trovano i materiali).

**L.U.N.A. e stato solido** (leggi 8, 11-14)
```
Build a point contact transistor on a cleaved galena crystal with the micro manipulator, using three contacts. Measure with the galvanometer whether a small current controls a larger one, and record every trial in the laboratory log.
```
Sempre un oggetto, una funzione e una misura. Usare le parole che il narratore ha già usato (04 e 07, "Attrezzi e ostacoli nominati dal narratore").

**Conoscenza e continuità**
- Le abilità sono di tutti (00), ma la conoscenza di un progetto specifico non è condivisa. Per passare un lavoro a qualcuno: affiancarlo a chi lo conosce ("Work with Aeryth on…") oppure citare gli oggetti e le etichette esistenti. "Learn about X from Y" e "gather everyone and explain" funzionano ma costano una scena a ogni presente.
- I componenti fatti da un altro reparto non nascono da soli ✅ (Nymeris ha fatto 30 cartucce su 80 perché c'erano solo 30 proiettili): ordinarli a qualcuno, con il numero.
- ⚠️ Non dare per scontata una capacità perché esiste un oggetto simile ✅ (10 nov: avevamo vetro e lenti, ma per il narratore non esiste un forno per soffiare tubi di vetro).
- L'AI salta da sola i passi ovvi: nominare l'obiettivo finale e solo i colli di bottiglia veri (materiali che non esistono, macchine critiche).
- Prima gli strumenti, poi i prodotti: prima di una produzione in serie, la macchina che la accelera.

**Altre regole di Davide** 🗣
- Inventario: non scrivere chi consegna cosa a chi; se serve un oggetto, i personaggi sanno dove prenderlo.
- Armi per nome ma con misura: "with Kingsbane at hand" circa una volta al giorno per personaggio e quando è essenziale (guardia, uscite, miniera, combattimento). Non in ogni prompt.
- Munizioni: **tutte perforanti, Gatling compresa** ("copper jacketed steel core"); sempre il totale da fare e quante portarne addosso ("Make 50 rounds and carry 20"). Se restano in polveriera non sono nel Gear: farle **prendere in modo esplicito** almeno una volta e un turno dopo chiedere a Davide la schermata.
- Niente metagaming: mai nominare Purgatori, Discord, i nomi dei giocatori (Kvark, Big Xaq), gli alieni della nave, nomi di AI di film o luoghi che i personaggi non hanno visto. Eccezione: un luogo d'incontro concordato da Davide con un alleato ("the place called Three Stones") e "an airship" che il personaggio vede arrivare. Difese generiche: "a large hostile warband", "intruders who are hard to see", "attackers from the air".
- Contro la dispersione: un ordine esplicito di priorità o di esclusiva diventa un decreto reale ✅ (30 ott).

## 6. Doti di razza
- **Nani** (forza, resistenza, intuizione strutturale): miniera, forgia pesante, lavori lunghi.
- **Elfe** (precisione, intelligenza, udito, visione notturna, equilibrio; meno forti): lavori di fino, tiro ("Read the wind, light and air shimmer with your elven senses before each shot" ✅), vedetta. Da testare ❓: "Use your keen elven hearing to listen for footsteps, breathing and the creak of armor that eyes cannot see"; guardia notturna senza luci; ricognizione dall'alto.
- **Troll** (forza enorme, guarigione; poco intelligenti): "Apply your troll strength to…" per miniera, trasporto, battitore, forza motrice. Dopo trasporti pesanti prolungati crollano dal sonno: alternarli.
- Formulare sempre le doti come abilità e sensi, mai come magia.
- 🗣 **Veleni**: rischio uguale per tutte le razze; la rigenerazione dei troll non li rende immuni (03).

## 7. Frasi utili e cose da evitare
**Funzionano** ✅
- "Challenge Baldrik to… / Accept Durin's challenge… Compare both when done." (due oggetti gemelli in un turno)
- "Consult [X] and tailor it to his build and fighting style."
- "Using the existing design / the existing jigs."
- "If [X] is not finished, complete it first."
- "Proof test it from behind cover."
- "Check all 6 with calipers so they interchange."
- "Teach [Y] to…" / "Write the full procedure step by step in the laboratory log."
- "Stop when tired and finish X tomorrow." (Baldrik l'ha rispettato)
- "Appoint skilled citizens to…" / "Ask King to…" / "Ask King and Arzazi to haul 500 pounds of…"
- "Tell everyone to stop making X except…" (esclusiva)
- "…then hold a grand celebration once you judge everything complete."

**Non funzionano**
- Caratteri vietati.
- Più di 3 attività.
- Vincoli generici e frasi di routine.
- Capacità astratte per L.U.N.A.
- Mandare tutti a una prova o a una riunione.
- Numeri bassi (tetto) o nessun numero (quantità a caso).
- Prompt di solo riposo.
- Aperture decorative ("X is a masterpiece"), appellativi, "keep X at hand" ripetuto, "equip yourself" di routine.
- "Do not stop until… / work autonomously": non vale per i turni successivi.
- **Salti tecnologici senza materiali o macchine** (10 nov: laser a gas → zero, solo progetti su carta).
- **Più tappe nuove in fila nello stesso prompt** (10 nov: una fatta, la seconda fallita).
- **Numeri alti per dispositivi nuovi fatti a mano** (10 nov: 40 transistor chiesti, 3 fatti).
- **Forgia a martello e lavoro di precisione nello stesso turno.**
- **Compiti grossi nel Pre-dawn** a chi ha dormito a Midnight.
- Richieste generiche senza qualità: oggetti di fortuna.

## 8. Checklist e script
- [ ] ≤ 500 caratteri e **nessun carattere vietato** (script).
- [ ] **Massimo 3 frasi d'azione**; la più importante per prima; nessun vincolo generico.
- [ ] **Una sola tappa nuova per personaggio**, ed è l'attrezzo nominato dal narratore.
- [ ] Nessun dispositivo i cui attrezzi non esistono ancora.
- [ ] Seconda persona, nessuna voce che parla, nessuna apertura decorativa.
- [ ] Coerente con 04, 07 e con i resoconti dell'ultimo turno; riprende ciò che il narratore dice che resta da fare.
- [ ] **Numeri alti ma plausibili** per trasporti, munizioni e produzioni rodate; per i pezzi di precisione 6-8 la prima volta, poi raddoppiare.
- [ ] Eventi condivisi contati: presenti solo quelli che servono. Durin: 2 scene di lavoro.
- [ ] **Nessun conflitto**: martello contro precisione; un solo motore, tornio, banco di rigatura.
- [ ] Strumenti prima dei prodotti; componenti ordinati a chi li fa.
- [ ] Etichette e risorse citate; arma per nome solo quando serve; niente "equip" di routine.
- [ ] Armi nuove: chi la porta e quanto pesa.
- [ ] L.U.N.A.: solo hardware contabile con una misura.
- [ ] Midnight: compito leggero utile, poi sonno. Pre-dawn: un compito breve. Dopo la Midnight consegnare Pre-dawn e Morning insieme.
- [ ] **Delega presente**, per nome e con il numero, nella prima frase (di solito di Durin).
- [ ] Nessun personaggio fermo senza motivo.
- [ ] **Ogni oggetto ha scritte le caratteristiche che contano** (munizioni: copper jacketed steel core, quante addosso).
- [ ] Chi viaggia: "go … to …" come prima frase nel prompt di ognuno; niente segreti nei prompt di chi è fuori regione.
- [ ] I dati che servono vengono detti a voce a qualcuno, non solo scritti in un registro.
- [ ] Nessun metagaming.

```
import re
for nome, testo in prompts.items():
    print(nome, len(testo), set(re.findall(r"[^A-Za-z0-9 .,'!?]", testo)))
```
L'insieme stampato deve essere vuoto e la lunghezza non deve superare 500.
