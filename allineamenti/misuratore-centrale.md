# Misuratore per la centrale aliena

Proposta di Claude, 29 dicembre 2026, 21:10 di Dublino. Davide, 21:04: «Ok niente misurazioni della potenza ancora. Serve un misuratore molto più potente». 📜 narratore · 💡 ragionamento di Claude, nel gioco decide il narratore.

## Quello che abbiamo non basta

Aeryth ha uno strumento da 600 ampere e un voltmetro da 600 volt. Insieme leggono al massimo 360 kilowatt, meno di una sola Great Dynamo (500). Baldrik stima 📜 "multiple 500-kW Great Dynamos once properly regulated".

I volt della fonte non sono mai stati detti. Contano molto:

| Se la fonte dà | Una Great Dynamo sono | Cinque sono |
|---|---|---|
| 12 volt | 42.000 ampere | 208.000 ampere |
| 100 volt | 5.000 ampere | 25.000 ampere |
| 600 volt | 830 ampere | 4.200 ampere |

💡 Le stesse quattro lampade hanno bruciato ferme sul Volt e sulla fonte: i volt sono probabilmente vicini a quelli del Volt, quindi non altissimi. Il voltmetro da 600 dovrebbe bastare. **Sono gli ampere a dover salire molto.**

## Il misuratore: un anello attorno alla sbarra

- Un anello d'acciaio di lamierini sottili, apribile, che si chiude attorno a **una sola** delle due sbarre, senza toccarla. Attorno a tutte e due leggerebbe zero.
- Nella fessura dell'anello, un ago magnetico su una molla: lo muove il campo della corrente. È il modo delle fonderie d'alluminio vere per correnti di questa grandezza 💡.
- Due aghi con molle diverse: fino a **30.000** ampere e fino a **300.000**.
- Rispetto ai nastri di nichel-cromo: la corrente non ci passa dentro, quindi non scalda e non si brucia. Non mangia il rame della cella.

**Taratura senza accendere la fonte**: si fanno passare cento giri di filo di rame isolato dentro l'anello. Con 60 ampere nel filo l'anello ne sente 6.000, e il resto della scala si segna in proporzione. Il numero vero lo dà lo strumento da 600 che Aeryth ha già. La scala da 300.000 si ricava col confronto fra i due aghi.

La potenza è poi volt per ampere, detta in Great Dynamos.

## Che cosa serve oltre al misuratore

1. **Sbarre**: all'Afternoon del 29 Baldrik dava la colpa anche alle 📜 "makeshift buswork". All'Evening Varrik ha montato quelle di rame, ma quanta corrente portano non è detto. Alla Midnight Baldrik dice quali farebbe più grosse. Il rame serve anche alla cella: la rete micro-YBCO affiancata può rinforzarle senza altri lingotti.
2. **Carico**: il misuratore legge solo ciò che il carico prende. Le dodici strisce di Julia vanno aumentate. 💡 Bastano prove di pochi secondi: 1.000 litri d'acqua assorbono 5.000 kilowatt per dieci secondi scaldandosi di 12 gradi.
3. **Acqua della centrale**: la vasca grande, da finire.
4. **Fusibili di stagno** nuovi a ogni gradino.

## Chi lo fa e con che cosa

**Julia alla Midnight, al posto del quattordicesimo motore. Aeryth lo tara al Morning.** Gli altri ordini della Midnight restano come sono, a fonte spenta.

Julia ha già fatto tredici motori con lamierini impilati, vernice e filo: l'anello è la stessa lavorazione, e lei è già al banco giusto. Lo strumento da 600, che serve per tarare, ce l'ha Aeryth sulla Promenade: per questo la scala si segna un turno dopo.

| Materiale | Verificato? |
|---|---|
| Filo di rame isolato | Sì, bobine nel Gear di Varrik, "partially used": quanto ne resta non è detto. Il filo si riprende dopo la taratura |
| Lamierino di ferro dolce | Non è nelle scorte. È quello dei motori di Julia, che l'ordine del quattordicesimo già chiedeva |
| Mica, magnetite per l'ago, acciaio per le molle | Usati da Aeryth al Noon del 29 per lo strumento da 600; quantità non nelle scorte |
| Lingotti di rame, nichel-cromo | Non servono |

**Julia, Midnight del 29** (492 caratteri)
> At your workbench on the upper forge terrace build a great ring ammeter for the alien power plant, a split ring of thin soft iron sheets, varnished and stacked like your motor laminations, that closes around one copper bus bar without touching it. Set in its gap two lodestone magnetized needles on tempered steel springs, the second ten times stiffer, under a mica window. Then lead current through a hundred turns of Varrik's insulated copper wire in the ring until both needles swing true.

**Aeryth, Morning del 30** (468 caratteri; vale se l'anello è finito)
> At the main switchboard on the upper forge terrace mark the two scales of Julia's great ring ammeter, one up to 30000 amperes and one up to 300000. Lead current through a hundred turns of insulated copper wire in the ring with your ammeter of 600 amperes beside it, and ink every mark at a hundred times its reading until all marks agree, the second needle at ten times the first. Call the highest mark aloud to Julia, then put the great ring ammeter in your own pack.

## Dopo

Davide, 29 dicembre 21:14: «Fai il più potente possibile. Poi fai la misurazione.» L'ordine di Julia ora chiede tre aghi, ognuno dieci volte più rigido del precedente: la bozza di Aeryth va adattata. La misura si fa con l'anello tarato, le sbarre rinforzate, il carico più grande e la vasca piena.

## Com'è venuto

- Midnight del 29: Julia costruisce l'anello, con tre aghi.
- Morning del 30: Aeryth lo tara fino a circa **3.000 ampere** sul secondo ago. Oltre, la bobina scotta e il nucleo di ferro dolce si satura: il terzo ago resta senza scala.
- Per andare oltre 💡: nucleo più grosso e fessura più larga, e per tararlo meno spire di filo più spesso, che non scaldi. Se serve lo dice Baldrik al Noon del 30, prima di misurare (Davide, 30 dicembre 09:40).

## Proposta nuova: misuratore a sbarra

Dal thread della tecnologia, 30 dicembre 09:42. Senza ferro, quindi niente saturazione: una sbarra di rame piena in serie all'uscita, e l'ago legge i volt che si perdono lungo la sbarra. Si tara a 600 ampere veri, poi una bobina in serie moltiplica per cento, come per il voltmetro da 600 volt. La sbarra è una di quelle sottili tolte dal Brak II al Morning del 30. Si ordina all'Afternoon se Baldrik chiede un misuratore più forte. Bozza per Aeryth (493 caratteri):

> Take one of the thin copper bus bars Baldrik unbolted from the Brak II to your workbench on the upper forge terrace and build from it a great bar ammeter, the solid copper bar its shunt, with a fine wire copper sensing coil and a magnetized steel needle under mica. Mark its scale beside your ammeter of 600 amperes at the main switchboard. Then wind it a nickel chromium multiplier coil of a hundred times, as you did for your voltmeter, until its dial reads up to 60000 amperes, and pack it.
