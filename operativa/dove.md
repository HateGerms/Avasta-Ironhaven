# Un fatto, un posto

[Giro](giro.md) · [Stato](../stato.md) · [Attese](../attese.md) · [Progetti](../allineamenti/progetti.md) · [Decisioni](../allineamenti/decisioni.md)

Davide, 28 dicembre 2026, 23:31: «dobbiamo risolvere in maniera definitiva». Lo stesso fatto scritto a mano in più pagine, dopo un giro, non diceva più la stessa cosa. Da allora **ogni fatto si scrive in una pagina sola**. Le altre rimandano, oppure le scrive un programma.

| Che cosa | Dove sta | Chi lo scrive |
|---|---|---|
| Che cosa è successo in un turno | `registri/<turno>.md` | Il giro, una volta; dopo non si ritocca |
| Lo stato di ogni pezzo di un progetto e chi lo fa adesso | [progetti](../allineamenti/progetti.md) | Il giro |
| Che cosa si aspetta, entro quando, e che cosa si fa se è andata o no | [attese](../attese.md) | Il giro |
| Che cosa aspetta una decisione di Davide | [attese](../attese.md#in-attesa-di-davide), in cima | Il giro |
| **I numeri**: quanto c'è di ogni cosa e quanto rende un turno | [scorte](../allineamenti/scorte.md), e solo lì | Il giro, con la fonte: chi l'ha detto e a che turno |
| Com'è fatta Ironhaven: la mappa e l'inventario | [inventario](../allineamenti/inventario.md) | Riallineato ogni tanto, con la data in cima: è un riferimento, e i suoi numeri sono quelli di quel giorno. Quelli di adesso stanno nelle scorte |
| A che gradino è ogni campo della tecnologia e che cosa conviene sviluppare dopo | [scala tecnologica](../allineamenti/tecnologia.md) | Si corregge quando un campo sale di gradino o Davide cambia le priorità, non a ogni turno |
| I pezzi alieni, uno per uno | [catalogo dei componenti](../allineamenti/componenti.csv); nelle scorte sta solo ciò che è montato | Il giro, quando cambia il Gear; chi li ha esaminati lo tiene `componenti.py` |
| Le macchine: nominate, in scadenza, non trovate | diario di Aron, da cui la [manutenzione](../allineamenti/manutenzione.md) | `manutenzione.py` |
| Gli ordini e le loro righe brevi | `piani/<turno>.json` | `piano.py` |
| Posto, salute e Gear di ognuno | `letture/<turno>.json` | `gear.py` |
| Il piano per un tema, come [Drone163](../allineamenti/drone163.md) o la [centrale aliena](../allineamenti/centrale-aliena.md), col suo diario se ce l'ha | La pagina del tema | Il giro |
| I lavori fissi di ogni giorno e le loro parole, coi mestieri degli abitanti | [progetti](../allineamenti/progetti.md#lavori-fissi-di-ogni-giorno) | Quando Davide li cambia |
| Le decisioni di Davide | [decisioni](../allineamenti/decisioni.md), in ordine di tempo; quelle concluse o superate in [archivio](../storico/decisioni-archiviate.md) | Si aggiunge, non si riscrive |
| I casi per Ratiba | [segnalazioni](../allineamenti/segnalazioni.md) | Il giro, o quando Davide riferisce |
| Chi gestisce | [gestore](gestore.md) | Solo per decisione di Davide |
| **Lo stato** e la pagina per il telefono | [stato](../stato.md) e `docs/dati.json` | `pagina.py`, da tutte le pagine qui sopra: **mai a mano** |

## Come si usa

- **Prima di scrivere una cosa ci si chiede dov'è la sua casa.** Se c'è già, si corregge lì. In un'altra pagina si mette il rimando, non la copia.
- **I numeri stanno nelle scorte** (Davide, 29 dicembre 2026). Nei progetti si dice a che punto è un pezzo, senza la quantità; quanto ne serve va nella colonna «Serve». Su «Atlas Today» i numeri si leggono nella parte «Stock», e ciò che un turno ha prodotto negli esiti.
- **Le attese guardano avanti.** Una riga dice che cosa guardare e che cosa fare; ciò che è successo va nel registro, a che punto è un pezzo va nei progetti. Una riga verificata si chiude, oppure prende la scadenza nuova.
- **Le macchine non si scrivono a mano.** Quando è stata nominata una macchina e quando scade lo sa il diario di Aron. Nelle attese va solo ciò che si aspetta da un giro di Aron.
- **Un piano per un tema ha la sua pagina.** Regole e criteri di [Drone163](../allineamenti/drone163.md) stanno lì: le attese dicono solo quando si guarda.

## Che cosa controlla il programma

`python3 strumenti/pagina.py` chiude il giro, e si rifiuta dicendo che cosa sistemare:

- la lettura di un turno già salvata senza il suo registro: il giro è rimasto a metà e si riprende da lì; un file di turno col nome di un turno che non esiste;
- una riga di tabella che il programma non riesce a leggere, nei progetti, nelle scorte, nelle segnalazioni o nel registro: una cella in più o in meno, la riga di trattini o la barra davanti che mancano, due righe vuote in mezzo. Resterebbe nel file e sparirebbe dalla pagina. Una riga rientrata si legge come le altre, e un'intestazione ripetuta a metà non fa perdere le righe dopo;
- una colonna con un altro nome nella tabella di un progetto o negli esiti del registro, un personaggio con due righe negli esiti, il titolo di un progetto che non è «## N. Nome»;
- un'attesa scaduta, con una data che non esiste, più lunga del limite, senza `[scade …]`, `[ogni …]` o `[se …]`, scritta due volte o rimasta fuori dalla sua tabella; in «In attesa di Davide» una riga che non è una voce col trattino né «Niente.» (una voce rientrata è una voce); in «In coda» e «In pausa» dei progetti una riga che non è «- **Titolo** · testo»;
- un testo della pagina rimasto in italiano, o un turno nominato in un modo diverso da «Midnight of Dec 28» ([che cosa va in inglese](pagina.md#in-inglese-scritto-una-volta-sola));
- attese o progetti non aggiornati al turno dell'ultimo registro, o un pezzo di un progetto senza il suo segno;
- una quantità di scorta scritta nei progetti: un numero davanti al nome di una voce delle scorte («18 bricks»), davanti a jars, loads, lb, sacks, ingots e simili («6 jars of soda»), o da solo nello stato di un pezzo che porta il nome di una voce («64 valid»). Misure, date, ore, «it needs 40 bricks», «a capacity of 40 bricks» e «they work in two» passano. È un aiuto, non capisce l'inglese: una frase girata in un altro modo può sfuggirgli o fermarlo a torto;
- nelle scorte una voce scritta due volte, col «Quanto» vuoto o più lungo di 24 caratteri, una tabella senza la sua categoria o con altre colonne; dopo un Pre-dawn, le carenze che non portano quella notte;
- un rimando che porta a una pagina o a un titolo che non c'è più;
- ordini non riletti dal server dopo l'ultimo turno girato, o senza la riga breve;
- una voce per Ratiba che dice «Text ready» quando nessun caso è da mandare;
- il diario di Aron senza l'evento del turno, o la sua pagina e il suo richiamo nelle attese non allineati; il diario dei componenti in disordine.

Lo stato scritto a mano non c'è più: il programma lo riscrive ogni volta, e una correzione fatta lì sparirebbe al giro dopo.

Ciò che un programma non può vedere resta a chi scrive: due pagine che dicono con parole diverse la stessa cosa, o una quantità detta senza cifre («una ventina», «quasi tutti»). Per questo la regola è una sola, e viene prima dei controlli.
