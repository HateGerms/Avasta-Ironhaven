> Nota per ChatGPT (24 dicembre 2026): documento 20 di Claude, copiato parola per parola, regole e ricette comprese. Non contiene credenziali: niente password, token né cookie. Sul sito si entra col Google di Davide, dal suo Chrome già collegato; nessuno scrive password. Gli strumenti nominati (javascript_tool, get_page_text, read_page, form_input, browser_batch, tabs_context_mcp, tabs_close_mcp) sono quelli di Claude in Chrome: con un altro browser cambiano i nomi, non le ricette.

# Avasta – Accesso al sito del gioco (20)

Nato il 15 dicembre 2026 alle 20:19 (orologio), dalle prove fatte con Davide fra le 19:38 e le 20:20. Dice **che cosa Claude può leggere e scrivere direttamente sul sito**, come si fa, e che cosa non si tocca.
**Allineato il 16 dicembre 2026 alle 21:16 (orologio)** 🗣 (21:03: "finisci tutti i file"): il giro automatico, la ricetta di scrittura con lo script nella pagina, le verifiche dal server, la lettura del Gear che a volte manca. Le parti nuove sono in fondo, nella sezione del 16 dicembre; dove dicono cose diverse valgono quelle.
**Ritoccato il 19 dicembre 2026 alle 07:03 (orologio)**: in fondo la sezione "Aggiunte del 17-19 dicembre", col testo della funzione che scrive le caselle (così non dipende dalla cartella di lavoro), la lettura del Gear intero e del posto, e le schede del browser.
Legenda: ✅ provato · 🗣 Davide · ❓ da verificare · 💡 Claude.

## Che cosa cambia nel ciclo
- 🗣 (19:53) "lo scopo di questa cosa è che tu lo faccia in maniera autonoma, senza chiedermi ogni volta di cliccare, salvare e confermare."
- **Davide non incolla più i resoconti**: Claude li legge dal sito, tutti e undici, e li valuta.
- **Davide non copia più i blocchi**: Claude li scrive nelle caselle e controlla dopo il salvataggio che il testo sia dentro e sotto i 500.
- **Niente più foto delle schede**: Gear, Location, Zone e Health si leggono dal sito. **La scheda sul sito è la fonte** e vale più del resoconto e più dei documenti.
- Restano di Davide le decisioni su alleanze, guerra, rischi grossi, personaggi e rapporti con gli altri giocatori. A lui vanno il punteggio del turno, che cosa è stato messo nelle caselle e le domande.
- 🗣 (16 dic, 19:48) **Il giro è automatico**: Claude lo fa da solo 35 minuti dopo l'ora di ogni turno. Dal 22 dicembre 🗣 (22:56) parte da solo a **orario fisso**, un solo scheduled task nella stessa chat (02:35 leggero, 06:35, 10:35, 14:35, 18:35, 22:35), e **non si ripunta** (numero e motivo in `23`). Se il sito o l'estensione non rispondono, lo dice a Davide e si ferma (`02a`, passi 6, 10 e 12).

## Il sito
- Indirizzo: **avasta-new-god.com**. Pagina dei personaggi: `/dashboard`. Account di Davide: **HateBugs**. Mondo: Atlas.
- Scheda di un personaggio: `/dashboard/characters/<id>`. Gli id cambiano da personaggio a personaggio e si leggono dai link della dashboard.
- In testa a ogni pagina c'è il conto alla rovescia della prossima fase.
- 🗣 (20:00) Il turno scade all'ora piena (02, 06, 10, 14, 18, 22) e **i resoconti arrivano 20-30 minuti dopo**.

## Che cosa si legge ✅
- **Dashboard**: gli undici personaggi vivi con l'inizio dell'ultimo resoconto e da quanto è arrivato; sotto, i caduti, anche degli altri mondi.
- **Scheda**: tutta la storia in ordine di tempo. Per ogni turno un'intestazione ("Dec 15, 2026 · Evening") con l'**istruzione con cui il turno è girato**, poi il resoconto col titolo, poi l'illustrazione; in mezzo gli avvisi di viaggio fra zone.
- **Instructions**: l'istruzione del turno che viene e, sotto, quella opzionale del turno dopo.
- **Health, Gear, Location, Zone**, e i tratti di razza e di personalità.
- **Personal notes**: appunti privati che il personaggio non legge e il narratore non usa. Non servono al gioco.

## Che cosa si scrive ✅
- "Edit instruction for the coming turn": casella di testo, Save, Cancel. È la **prima casella**.
- "Add optional instruction for the following turn": la **seconda casella**, col contatore 0/500. Dopo il salvataggio il sito scrive "Turn-after-next instructions saved".
- **Un salvataggio vuoto non viene accettato**: per svuotare la seconda casella serve "Remove instruction" (risposta: "Turn-after-next instructions removed").
- Prova del 15 dicembre alle 20:10 sulla seconda casella di Vera: scritto "Test.", riletto dal server, tolto, casella di nuovo vuota, prima casella intatta.
- Dopo ogni inserimento si rilegge **dal server** (non dalla pagina) e si confrontano testo e lunghezza col file del batch.

## Che cosa non si tocca
- **Crediti e Store** (5.377 crediti il 15 dicembre), **Account**, **Chat e Discord**, "Create image", creazione di personaggi.
- Niente che esca dal gioco verso altri giocatori. I prompt che dicono dov'è la base non si mostrano a nessuno.

## Strumenti e limiti
- Funziona con **Claude in Chrome** (l'estensione nel Chrome di Davide, dov'è già loggato). Il browser interno dell'app non è loggato: lì il sito chiede "Sign in with Google".
- Dal controllo del computer Chrome si può solo guardare, non cliccare.
- **Le conferme**: il 15 dicembre ogni chiamata allo strumento ha chiesto a Davide una conferma a mano. Con lui sveglio costa un tocco; **con lui che dorme l'inserimento si ferma**. ✅ Nei giri automatici del 16 dicembre le caselle sono state scritte senza conferme; se una conferma torna a comparire vale la riga qui sotto.
- Per questo la notte non si affida a una sessione che si sveglia: si usano **le due caselle**. Dopo i resoconti della Midnight si mettono Pre-dawn nella prima e Morning nella seconda, e i turni delle 02:00 e delle 06:00 girano da soli.
- **Messaggio programmato dentro la stessa chat** (provato alle 20:09: rientra da solo e la chat riparte con tutto il contesto). Un compito programmato normale apre invece una **chat nuova**, che sa solo ciò che sta nei documenti e nel testo del compito.
- Il computer di Davide è sempre acceso 🗣; servono comunque Chrome aperto e l'estensione collegata (la sera del 15 ha rifiutato tre volte prima di collegarsi).

## Ricetta di lettura (per Claude)
Tutto con `javascript_tool` nella scheda del gioco. Tre cose da sapere:
1. Le pagine sono rese dal server: con `fetch(href, {credentials:'include'})` e `DOMParser` si leggono tutte e undici senza navigare.
2. L'uscita di `javascript_tool` viene troncata dopo circa 1.500 caratteri. Per testi lunghi: si costruisce il testo nella pagina, si mette in un `<article id="claude-dump">` in cima a `<main>`, si tolgono gli altri `<article>` dalla pagina viva (`get_page_text` sceglie l'articolo più lungo) e si legge con `get_page_text`.
3. Le liste lunghe (Gear) arrivano a pezzi: nel contenitore ci sono i primi elementi e dei `<template id="P:n">`; il resto sta in `<div hidden id="S:n">`. Vanno seguiti a mano.

Passi:
- **Elenco**: da `/dashboard`, i link `a[href^="/dashboard/characters/"]` il cui `h2`/`h3` è uno dei nostri undici nomi.
- **Resoconti di un turno**: nella scheda, l'`article` il cui `h3` è "Dec 15, 2026 · Evening" (attenzione agli spazi: normalizzare); l'istruzione è nel suo `strong`; il resoconto sono gli `article` che seguono fino alla prossima intestazione con una data. Di ognuno si prendono `h3, h4, p, li`.
- **Istruzioni in coda**: nel testo del corpo, ciò che sta fra "Instruction for turn in" (più l'orologio) e "(optional) Instruction for turn in"; la seconda finisce prima di "Health".
- **Schede**: gli `h2` "Gear", "Location", "Zone", "Health"; il contenitore è il genitore; per Gear gli `span`, seguendo i `template`.

## Ricetta di scrittura
1. Aprire la scheda, trovare il bottone ("Edit instruction for the coming turn" oppure "Add optional instruction for the following turn" / "Edit optional instruction…"), cliccarlo.
2. `read_page` filtrato sugli elementi interattivi: dà la casella di testo e Save.
3. `form_input` col testo del blocco, poi clic su Save.
   (Dal 16 dicembre i passi 1-3 si fanno con uno script nella pagina: ricetta in fondo.)
4. Rileggere dal server e confrontare.
5. Un personaggio alla volta, nell'ordine della lista; mai due schede insieme.

## Prime cose trovate leggendo le schede (15 dicembre, 20:17)
In `07zzs`: Vera e Julia senza Light Glass; i dodici Frozen Embers nel Gear di Aeryth e non nello zaino condiviso; i 36 colpi da mortaio sulla scheda di Gromm; sei Repel Stones a Durin e quattro nel Brak.

## Da fare
- 💡 Rifare il censimento dei corredi (`17b`) dalle schede del sito.
- 💡 Una strada per portare i testi lunghi dal sito ai documenti senza ricopiarli (un file scaricato sul computer e poi preso da lì): serve il permesso di Davide per lo scaricamento e per la cartella.
- ✅ (15 dic, 20:25) Storia: la pagina mostra gli ultimi 43 turni e il bottone "Earlier turns" ne carica altri 42 per clic; su Durin sei clic arrivano al 28 ottobre e il bottone c'è ancora. I resoconti vecchi restano quindi sul sito.

## Le schede per lo script (dal 15 dicembre, 20:59)
Prima di ogni batch Claude legge dal sito, per ognuno degli undici, le voci del Gear che lo script conosce (`OGGETTI_GEAR` nello script, `09d`: gli artefatti, Ray Gun, Light Glass, Ironcrown's Aegis, Kingsbane, Shadowveil cloak, i due quaderni) e le mette nel file json del batch come `gear={personaggio: "voci"}`. Il filtro si fa nella pagina, così esce una riga corta a personaggio. Lo script segnala un oggetto ordinato come suo che sulla scheda non c'è, e un passaggio scritto in un blocco solo (`09d`).

## Aggiunte del 16 dicembre: come si fa nei giri automatici ✅
**Strumenti**: `tabs_context_mcp` con `createIfEmpty`, una scheda nuova a ogni giro, chiusa alla fine; i passi in un solo `browser_batch` (navigate, `javascript_tool` con `javascript_exec`, `get_page_text`). Lo script accetta `await` in cima al testo e restituisce l'ultima espressione; una funzione async chiamata e non attesa restituisce `{}`. Le risposte vengono troncate dopo circa mille caratteri: i testi lunghi si mettono nella pagina (`<article id="claude-dump">`) e si leggono con `get_page_text`.

**Schede dei nostri** (`/dashboard/characters/<id>#instructions`): Vera 6831d465-d1ac-4a6e-a41f-33b7958363ca · Nyx 028dac3d-9b71-441d-a311-40058e5a6ce0 · Iris 21be3dc1-f17f-4e50-8001-28741d9a051d · Julia bf0f2773-b4cc-4d89-b2f5-b92886872a0b · Varrik a377bcb5-7a6b-4f80-a8d7-14b69d05f544 · Aeryth 20968717-84c9-4fb5-b726-e9a13650acd5 · Drogath 37adc389-3844-4bf8-9817-db054b35fcd2 · Nymeris 546a37e9-80a8-48de-96f8-b8dfdd6f4062 · Gromm b5d38b6b-e4e2-4197-bb64-6526560c56da · Baldrik 0b87eca1-308c-41b4-9fcf-c5947a830017 · Durin 991ca651-d551-45ab-9eb0-4ab85dfc4776.

**Leggere** (da `/dashboard`, senza navigare): `fetch('/dashboard/characters/'+id, {credentials:'include', cache:'no-store'})` e `DOMParser`.
- Resoconti: le intestazioni sono gli `article` il cui `h3` comincia con la data ("Dec 16, 2026 · Evening"); l'ultima è il turno più recente, e il resoconto è l'`article` che segue.
- Gear: l'`h2` o `h3` "Gear", il suo contenitore, le foglie del contenitore e, per ogni `template` con id "P:n", le foglie del `div` con id "S:n". ⚠️ Nella prima lettura dopo l'apertura della pagina la sezione Gear a volte manca: si rilegge finché nel testo c'è ">Gear<" (tre o quattro tentativi a un secondo e mezzo).
- Abitanti e Roger non hanno una scheda.

**Scrivere** (nella scheda del personaggio): i pulsanti si riconoscono dall'etichetta (aria-label) e dal testo. Prima casella: "Give the character new instructions" oppure "Edit instruction for the coming turn". Seconda casella: "Add optional instruction" oppure "Edit optional instruction". Si aspettano due secondi e mezzo, si clicca (fino a cinque tentativi) finché compare la `textarea`, si mette il testo col setter nativo di `HTMLTextAreaElement` più un evento `input`, si clicca il pulsante "Save" e si aspetta che la `textarea` si chiuda. 💡 Prima di sovrascrivere si guarda che il testo vecchio nella casella sia quello atteso (stessa lunghezza del file del batch): se no non si salva. Durante il calcolo del turno (dall'ora piena fino a circa 25 minuti dopo) le caselle non si aprono.

**Verificare dal server** (testo del corpo senza script e stili, spazi compattati): prima casella fra "Instruction for turn in", l'orologio e "(optional) Instruction for turn in"; seconda casella dopo "before that turn begins." e prima di "Health". Si confrontano lunghezza e impronta col file json del batch; l'impronta è la stessa in Python e nella pagina: si parte da 7 e per ogni carattere si fa per 31, più il codice, modulo 1000000007.

**Messaggio programmato**: superato dal 22 dicembre, i giri hanno un orario fisso (`23`). Il testo del compito non si può cambiare da qui senza una conferma sul computer: le correzioni si scrivono nei documenti.

## Aggiunte del 17-19 dicembre ✅ (usate in tutti i giri del 17, del 18 e del 19)
**Schede del browser** (Claude in Chrome): `navigate` senza `tabId` apre la scheda in un gruppo nuovo; il resto in un solo `browser_batch`; alla fine `tabs_close_mcp`. In ogni scheda nuova si rimettono in `sessionStorage` sia `av_pay` (i testi del batch, un oggetto json nome → testo) sia `av_fn` (la funzione qui sotto).
**Scrivere una casella**: la funzione sta in `sessionStorage` come testo e si chiama così (nome, casella 1 o 2, lunghezza attesa del testo vecchio, id della scheda):
```
const AF=Object.getPrototypeOf(async function(){}).constructor; const F=new AF('NAME','SLOT','OLDLEN','ID', sessionStorage.getItem('av_fn')); await F(name,slot,oldlen,id)
```
Risponde `OK lunghezza/impronta` se il server ha il testo giusto, `ABORT old N` se nella casella c'era un testo di lunghezza diversa da quella attesa (non salva), `NO TEXTAREA` se la casella non si apre (per esempio durante il calcolo del turno). Il testo della funzione:
```
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const txt=JSON.parse(sessionStorage.getItem('av_pay'))[NAME];
await sleep(2500);
const re = (SLOT=='1') ? /Give the character new instructions|Edit instruction for the coming turn/i : /Add optional instruction|Edit optional instruction/i;
const before=new Set([...document.querySelectorAll('textarea')]);
let ta=null;
for(let k=0;k<10&&!ta;k++){const b=[...document.querySelectorAll('button')].find(x=>re.test((x.getAttribute('aria-label')||'')+' '+x.textContent)); if(b) b.click(); await sleep(800); ta=[...document.querySelectorAll('textarea')].find(t=>!before.has(t));}
if(!ta) return NAME+' s'+SLOT+': NO TEXTAREA';
if(ta.value.length!==Number(OLDLEN)){const c=[...document.querySelectorAll('button')].find(x=>/^cancel$/i.test(x.textContent.trim())); if(c) c.click(); return NAME+' s'+SLOT+': ABORT old '+ta.value.length;}
const setter=Object.getOwnPropertyDescriptor(HTMLTextAreaElement.prototype,'value').set;
setter.call(ta,txt); ta.dispatchEvent(new Event('input',{bubbles:true}));
await sleep(500);
const save=[...document.querySelectorAll('button')].find(x=>/^save/i.test(x.textContent.trim()));
if(!save) return NAME+' s'+SLOT+': NO SAVE';
save.click();
let closed=false; for(let k=0;k<24;k++){await sleep(500); if(!document.contains(ta)){closed=true;break;}}
const h=await (await fetch('/dashboard/characters/'+ID,{credentials:'include',cache:'no-store'})).text();
const d=new DOMParser().parseFromString(h,'text/html'); d.querySelectorAll('script,style').forEach(e=>e.remove());
const t=d.body.textContent.replace(/\s+/g,' ');
const m=(SLOT=='1')?t.match(/Instruction for turn in\s*([\d:]+)\s*(.*?)\s*\(optional\) Instruction for turn in/):t.match(/\(optional\) Instruction for turn in\s*([\d:]+)\s*Set instructions one extra turn ahead\..*?before that turn begins\.(.*?)Health/i);
const got=m?m[2].trim():'';
let x=7; for(const c of got) x=(x*31+c.charCodeAt(0))%1000000007;
return NAME+' s'+SLOT+': '+(got===txt?'OK':'MISMATCH')+' '+got.length+'/'+x+' closed='+closed;
```
**Leggere resoconti e schede**: come nella sezione del 16, con `window.__R[nome]={last, prev, gfull, health, loc, zone, give}` e il testo messo in un `<article><pre>` letto con `get_page_text` (le risposte di `javascript_tool` si fermano a circa mille caratteri per stringa).
- **Gear intero**: si clona il genitore dell'etichetta "Gear" e si aggiunge " | " in coda al testo di ogni suo elemento, poi si legge il testo del clone. La lettura delle sole foglie perde una parte delle voci (16-17 dic).
- **Posto e zona**: dal testo del corpo, `/Location(.*)Zone\s*(Volcanic Mouth|…)\s*Personal notes/`, con le zone della mappa al posto dei puntini.
- **Casella vuota**: "Give the character new instructions" nel testo vuol dire che la prima casella è vuota.

## Aggiunte del 23 dicembre ✅
- **I resoconti si leggono un personaggio alla volta**, quattro, quattro e tre per chiamata: tutti e undici insieme, con espressioni pesanti sul testo, superano i 45 secondi dello strumento e non torna niente.
- **Il giro in cifre** (06:35 del 23): resoconti e schede in quattro minuti, undici blocchi salvati e riletti in un minuto e mezzo con due `browser_batch` (sei e cinque personaggi, `navigate` più la funzione).
- **Gear dalla pagina aperta**: `document.body.innerText` fra "GEAR" e "LOCATION", riletto finché due letture di fila sono uguali; si stampa a pezzi di circa 950 caratteri. Con `fetch` è incompleto (22 dic).
- **Prima di salvare**: i testi del batch in `av_pay` e l'impronta di ognuno confrontata con quella dello script; poi si salva. Nella prima casella vuota la lunghezza vecchia è 0.
- Dopo aver sostituito il corpo di una pagina con un testo lungo si va a un altro indirizzo prima di tornarci: ricaricare lo stesso indirizzo con `#instructions` non ridisegna la pagina.

## Da quanto il narratore non nomina una cosa (22 dic, dopo le 20:40) ✅
Serve per il ripasso (`02a` principio 6, `23` §2b). Per ognuno degli undici: `fetch` della pagina, `DOMParser`, gli `article` con testo (esclusi quelli che cominciano con "Create video"); un `article` che comincia con "Dec 22, 2026 · Evening" è l'intestazione con l'istruzione e **non si conta**, quelli dopo sono il resoconto di quel turno. Su ogni resoconto si prova l'espressione della cosa e si tiene il turno più recente, col pezzo di testo intorno. La pagina tiene circa 43 turni (una settimana). Attenzione ai falsi: "Thirty-Six" trova anche "thirty-six penetrators", "alarm" anche "raising an alarm": si legge sempre il testo intorno. Le voci delle schede si leggono dalla pagina aperta.

## Le due caselle in un colpo solo (22 dic, 22:42) ✅
Dopo la Midnight si riempiono tutte e due. In `av_pay` le chiavi sono nome più casella ("Vera1", "Vera2"); la funzione sta in `av_fn2` e si chiama nella scheda di ogni personaggio, tutti in un solo `browser_batch`: `await (new AF('NAME','OLDLEN',sessionStorage.getItem('av_fn2')))('Vera',0)`. Lo 0 vale per le caselle vuote; se il testo vecchio ha un'altra lunghezza quella casella non si salva. Alla fine una sola lettura dal server di tutti e undici (con le due espressioni della funzione di sopra) e il confronto coi testi: circa due minuti in tutto. Per rifare una casella sola resta la funzione di sopra.
```
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const pay=JSON.parse(sessionStorage.getItem('av_pay'));const out=[];
await sleep(2500);
for(const SLOT of ['1','2']){const txt=pay[NAME+SLOT];
const re=(SLOT=='1')?/Give the character new instructions|Edit instruction for the coming turn/i:/Add optional instruction|Edit optional instruction/i;
const before=new Set([...document.querySelectorAll('textarea')]);let ta=null;
for(let k=0;k<10&&!ta;k++){const b=[...document.querySelectorAll('button')].find(x=>re.test((x.getAttribute('aria-label')||'')+' '+x.textContent)); if(b) b.click(); await sleep(800); ta=[...document.querySelectorAll('textarea')].find(t=>!before.has(t));}
if(!ta){out.push('s'+SLOT+' NO TEXTAREA');continue;}
if(ta.value.length!==Number(OLDLEN)){const c=[...document.querySelectorAll('button')].find(x=>/^cancel$/i.test(x.textContent.trim())); if(c) c.click(); out.push('s'+SLOT+' ABORT old '+ta.value.length);await sleep(600);continue;}
Object.getOwnPropertyDescriptor(HTMLTextAreaElement.prototype,'value').set.call(ta,txt); ta.dispatchEvent(new Event('input',{bubbles:true}));await sleep(500);
const save=[...document.querySelectorAll('button')].find(x=>/^save/i.test(x.textContent.trim()));
if(!save){out.push('s'+SLOT+' NO SAVE');continue;}
save.click();let ok=false;for(let k=0;k<24;k++){await sleep(500); if(!document.contains(ta)){ok=true;break;}}
out.push('s'+SLOT+(ok?' salvato':' ancora aperta'));await sleep(1200);}
return NAME+': '+out.join(', ');
```
