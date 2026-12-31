# La centrale aliena: autonoma, misurata, potente

[Progetto](progetti.md#2-brak-ii-primary-source) · [Attese](../attese.md) · [Decisioni](decisioni.md#la-centrale-più-potente-mai-vista)

> È una proposta, da rivedere a ogni giro su ciò che racconta il narratore: di Davide sono le decisioni, non l'ordine dei pezzi. A che punto è ogni pezzo sta nel progetto.

**Fatto fino al Pre-dawn del 31 dicembre**: la centrale parte, gira e si ferma senza il Volt, che non esiste più; ha dato 📜 400 volt e 2.600 ampere, circa un megawatt, ed è un minimo ([registro](../registri/2026-12-30_14.md)). Sta sul Brak II nell'[officina di Baldrik](decisioni.md#la-centrale-sta-in-laboratorio), con tutta l'acqua a bordo.

Qui resta ciò che serve ancora. Raffreddamento, misuratore e artefatti hanno la loro pagina: [raffreddamento](raffreddamento-centrale.md) · [misuratore](misuratore-centrale.md) · [studio degli artefatti](studio-artefatti-centrale.md). Le proposte e le bozze del 29 e 30 dicembre già usate sono in [archivio](../storico/riordino-2026-12-31/centrale-29-30-dicembre.md). La fonte resta chiusa: tutto si monta da fuori.

Segni: 📜 detto dal narratore · 💡 fisica reale o ragionamento di Claude, nel gioco decide il narratore.

## I pezzi: dove e in che ordine

**Montati finora**: una cella attiva e una ausiliaria, il regolatore della pompa, i due nuclei nei loro gusci (stabilizer control unit del vecchio Volt e rectangular control-unit module), il relay assembly e il power distribution control unit al posto dei fusibili di stagno, la rete micro-YBCO lungo le sbarre e il pannello dei sensori. Il resto della tabella è una proposta del 29 dicembre: la conferma il narratore.

La catena segue la ricetta di Roger per le celle (📜 17 dicembre): "seated through Niobium and YBCO conductive mesh into a regulated power-routing and stabilizer interface".

| Passo | Pezzo di Baldrik | Dove va |
|---|---|---|
| 1. Pompa | Una delle due celle attive | Culla d'acciaio sul telaio, contatti di rete micro-YBCO come nella stazione di ricarica, fusibile di stagno accanto |
| 1. Pompa | Primo "motor-regulator unit" | Fra cella e pompa |
| 1. Aria | "air-circulation motor unit" e secondo "motor-regulator unit" | Ventola dietro il radiatore: 💡 è il modo più rapido per smaltire più calore |
| 2. Ricarica | "stabilizer control unit" e "power-distribution control unit", presi dal Volt | Montati, vedi sopra |
| 2. Ricarica | "relay-regulator unit" | Fra stabilizzatore e cella: apre quando la cella è piena |
| 3. Uscita forte | Condotti corti di niobio | Barre dai morsetti della fonte al componente di instradamento. Non nel raffreddamento: nelle nostre carte sono conduttori, non tubi |
| 3. Uscita forte | "power-routing component" | 📜 "directs high current": divide l'uscita fra le macchine. Resta sigillato. Già provato il 6 dicembre nel trapano alieno: cella, control unit, instradamento, motore. Si apre con una mano viva ([registro](../storico/registri/07zf-stato-6-dicembre-sera.md)) o con una lampada sulle lenti-sensore collegate alla control unit, e senza comando si chiude. Si comanda con la lampada, accesa da dietro lo scudo. 💡 Se la lampada passa dal relè della pompa di Aeryth, quando la pompa si ferma l'uscita forte si chiude da sola. Servono le lenti-sensore e la control unit di Baldrik |
| 3. Uscita forte | Rocchetti interi di micro-YBCO | 📜 "carries current without loss": montata lungo le sbarre di rame al Noon del 30 |
| 4. Corrente ferma | "rectangular control-unit module" | 📜 una control unit "regulates power and signals": montato nel control unit housing all'Evening del 29 |
| 4. Corrente ferma | Capsule al tantalio | Sull'uscita, contro i salti come quello dell'ago all'avvio. Un condensatore ha un limite di tensione: la fonte dà 400 volt |
| 5. Riserva | Una cella ausiliaria | Con quella attiva della pompa fa due, e [non di più](decisioni.md#due-batterie-aliene-nella-centrale-non-di-più): tutte le altre restano nello zaino di Baldrik |
| 6. Acqua | "valve-actuator assembly" con "small cylindrical actuator motor" | Regola l'acqua della vasca grande, fatto in modo che da ferma resti **aperta** |

**Fuori**: reti spezzate, perché sono rotte, e "environmental-control unit housing", che è un involucro per l'aria. Un sotto-pannello di sensori (📜 "monitor diagnostics") è già montato e fa da quadro.

## Dai 400 volt alla cella dell'alluminio

💡 Una cella dell'alluminio vuole circa 5 volt e moltissimi ampere. La fonte ne dà 400: serve un modo per abbassarli, per esempio un motore che muove una dinamo a bassa tensione: con la corrente continua un trasformatore non funziona. Per portare la corrente lontano, invece, i 400 volt vanno bene.

## Durante una misura

- **Tutti dietro lo scudo**, comando a distanza, forno ad arco grande spento.
- **Produce o conserva?** Da vedere con un turno intero allo stesso carico: volt fermi, probabilmente produce; volt che scendono piano, è una riserva 💡.
- Negli ordini [nessun limite](decisioni.md#niente-limiti-negli-ordini-sulla-centrale) e nessun accenno a ciò che manca.
