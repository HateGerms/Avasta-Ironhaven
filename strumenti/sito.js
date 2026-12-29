// Funzioni per la pagina di avasta-new-god.com (browser integrato o cloud) per il giro.
// Vivono in window finché la pagina non si ricarica: la navigazione fra le schede si fa
// cliccando i collegamenti del sito, così restano. Provate il 26-27 dicembre 2026.
// Dal 28 dicembre stanno nella memoria del browser e si riattivano con la riga di `python3 strumenti/gear.py sito`;
// se questo file cambia (i commenti non contano), la riga risponde «diverso» e si incolla `gear.py sito --intero`.
//
//   await window.__L('Durin')                      legge una scheda dalla pagina aperta
//   await window.__scrivi('Durin', testo)          scrive la prima casella vuota e la rilegge
//   await window.__scrivi2('Durin', testo)         scrive la seconda casella vuota (Morning, dopo la Midnight)
//   await window.__correggi('Durin', vecchio, nuovo)  cambia una prima casella già scritta
//   await window.__correggi2('Durin', vecchio, nuovo) cambia una seconda casella già scritta
//   await window.__server('Durin')                 rilegge le caselle dal server; «errore» se non è la sua scheda
//   window.__leggiTutti()                          legge tutti e undici in background: aspettare window.__Rfine
//   window.__compatta(base)                        la lettura leggera, per `gear.py ricomponi` (base: `gear.py impronte`)
//   await window.__serverImpronte()                le caselle di tutti rilette dal server, per `piano.py segna-tutti`
//
// Il Gear si prende solo da __L: l'HTML scaricato con fetch lo dà incompleto.
// Mentre il turno è in calcolo le caselle sono bloccate e __L dà inCalcolo: true.

(() => {
window.__IDS = {
  Vera: '6831d465-d1ac-4a6e-a41f-33b7958363ca',
  Nyx: '028dac3d-9b71-441d-a311-40058e5a6ce0',
  Iris: '21be3dc1-f17f-4e50-8001-28741d9a051d',
  Julia: 'bf0f2773-b4cc-4d89-b2f5-b92886872a0b',
  Varrik: 'a377bcb5-7a6b-4f80-a8d7-14b69d05f544',
  Aeryth: '20968717-84c9-4fb5-b726-e9a13650acd5',
  Drogath: '37adc389-3844-4bf8-9817-db054b35fcd2',
  Nymeris: '546a37e9-80a8-48de-96f8-b8dfdd6f4062',
  Gromm: 'b5d38b6b-e4e2-4197-bb64-6526560c56da',
  Baldrik: '0b87eca1-308c-41b4-9fcf-c5947a830017',
  Durin: '991ca651-d551-45ab-9eb0-4ab85dfc4776',
};

// La pagina può tenere in fondo al body una copia nascosta della prima scheda aperta (div[hidden]): si legge solo ciò che sta fuori da [hidden].
// Il 28 dicembre, all'Afternoon, le cronache di tutti e undici uscivano uguali a quelle di Vera, la prima scheda aperta.
window.asideH = () => [...document.querySelectorAll('aside')].find(a => a.querySelector('h1') && !a.closest('[hidden]'));
window.__arts = () => [...document.querySelectorAll('main article')].filter(a => !a.closest('[hidden]'));
window.__eTurno = a => { const h = a.querySelector('h3'); return h && /\d{4} ·/.test(window.__tx(h)) ? window.__tx(h) : null; };
window.__tx = e => ((e && (e.innerText || e.textContent)) || '').trim();
const PRIMA = 'Edit instruction for the coming turn';
const SECONDA = 'Edit optional instruction for the following turn';
const AGGIUNGI = 'Add optional instruction for the following turn';
const APERTO = 'campo di scrittura gia aperto, non si sa di quale casella: ricaricare la pagina';

// Va alla scheda cliccando il collegamento del sito. Il collegamento alla zona (?view=zone) non va toccato.
window.__vai = async (id) => {
  const dove = '/dashboard/characters/' + id;
  const nome = Object.keys(window.__IDS).find(k => window.__IDS[k] === id);
  if (location.pathname !== dove) {
    const trova = () => [...document.querySelectorAll(`a[href="${dove}"], a[href="${dove}#instructions"]`)].find(a => !a.closest('[hidden]'));
    let a = trova();
    if (!a) { [...document.querySelectorAll('a[href="/dashboard"]')].find(x => !x.closest('[hidden]')).click(); for (let i = 0; i < 40 && !trova(); i++) await new Promise(r => setTimeout(r, 300)); a = trova(); }
    a.click();
    for (let i = 0; i < 40 && location.pathname !== dove; i++) await new Promise(r => setTimeout(r, 250));
  }
  // Si aspetta che il pannello mostri il nome giusto: l'indirizzo cambia prima del contenuto (28 dicembre, dieci «pagina sbagliata» di fila).
  // e che l'ultima cronaca visibile sia la sua.
  for (let i = 0; i < 80; i++) { const as = asideH(); const arts = window.__arts(); const teste = arts.filter(window.__eTurno); if (as && window.__tx(as.querySelector('h1')).split(' ')[0] === nome && arts.length > 3 && location.pathname === dove && !location.search && (!teste.length || window.__tx(teste[teste.length - 1]).includes(nome + ' '))) break; await new Promise(r => setTimeout(r, 300)); }
  await new Promise(r => setTimeout(r, 500));
};

// Legge la scheda: salute, posto, zona, caselle, Gear completo e le scene dell'ultimo turno.
window.__L = async (nome) => {
  const tx = window.__tx;
  await window.__vai(window.__IDS[nome]);
  const as = asideH();
  if (!as || tx(as.querySelector('h1')).split(' ')[0] !== nome) return {nome, errore: 'pagina sbagliata'};
  const sez = t => { const h = [...as.querySelectorAll('h2')].find(h => tx(h).toUpperCase() === t); return h ? h.nextElementSibling : null; };
  const g = sez('GEAR'), lo = sez('LOCATION'), ist = sez('INSTRUCTIONS');
  const voci = g ? [...g.children].map(tx).filter(Boolean) : [];
  const bt = l => { const b = as.querySelector(`button[aria-label="${l}"]`); return b ? tx(b) : null; };
  const arts = window.__arts();
  const teste = arts.map((a, i) => [i, window.__eTurno(a)]).filter(x => x[1]);
  const ult = teste[teste.length - 1];
  if (ult && !tx(arts[ult[0]]).includes(tx(as.querySelector('h1')) + ' has entered')) return {nome, errore: 'cronaca di un altro personaggio'};
  return {
    nome: tx(as.querySelector('h1')), salute: tx(sez('HEALTH')), luogo: lo ? tx(lo.querySelector('p') || lo) : null, zona: tx(sez('ZONE')),
    prima: bt(PRIMA), seconda: bt(SECONDA), inCalcolo: ist ? /being calculated/i.test(tx(ist)) : null,
    turno: ult ? ult[1] : null, intestazione: ult ? tx(arts[ult[0]]) : null,
    voci, scene: ult ? arts.slice(ult[0] + 1).map(tx).filter(Boolean) : [],
  };
};

// Scrive la prima casella, solo se è vuota, e la rilegge dalla pagina.
// Prima di scrivere la destinazione dev'essere certa: la prima casella già piena ferma tutto, e un campo di scrittura
// trovato già aperto non si usa mai, perché non si sa di quale casella è. Si scrive solo nel campo che si apre col
// pulsante della prima casella, quando prima non ce n'era nessuno. (Prima, con la casella piena e il campo della
// seconda aperto, l'ordine finiva nella seconda.)
window.__scrivi = async (nome, testo) => {
  await window.__vai(window.__IDS[nome]);
  const aside = asideH();
  if (!aside || aside.querySelector('h1').innerText.trim().split(' ')[0] !== nome) return {nome, errore: 'pagina sbagliata'};
  const ed = aside.querySelector(`button[aria-label="${PRIMA}"]`);
  if (ed) return {nome, errore: 'casella gia piena', uguale: ed.innerText.trim() === testo};
  if (aside.querySelector('textarea')) return {nome, errore: APERTO};
  const give = [...aside.querySelectorAll('button')].find(b => /new instructions/i.test(b.innerText));
  if (!give) return {nome, errore: 'nessun pulsante'};
  give.click();
  let ta; for (let i = 0; i < 20 && !(ta = aside.querySelector('textarea')); i++) await new Promise(r => setTimeout(r, 200));
  if (!ta || ta.value) return {nome, errore: 'textarea assente o non vuota'};
  Object.getOwnPropertyDescriptor(HTMLTextAreaElement.prototype, 'value').set.call(ta, testo);
  ta.dispatchEvent(new Event('input', {bubbles: true}));
  await new Promise(r => setTimeout(r, 300));
  [...aside.querySelectorAll('button')].find(b => b.innerText.trim() === 'Save').click();
  let letto = null;
  for (let i = 0; i < 30; i++) { await new Promise(r => setTimeout(r, 300)); const as = asideH(); if (!as) continue; const ed = as.querySelector(`button[aria-label="${PRIMA}"]`); if (ed && !as.querySelector('textarea')) { letto = ed.innerText.trim(); break; } }
  return {nome, ok: letto === testo, len: (letto || '').length};
};

// Scrive la seconda casella, solo se è vuota. Il pulsante compare quando la prima è piena.
// Come per la prima: un campo trovato già aperto non si usa, si scrive solo in quello che si apre col suo pulsante.
window.__scrivi2 = async (nome, testo) => {
  await window.__vai(window.__IDS[nome]);
  const aside = asideH();
  if (!aside || aside.querySelector('h1').innerText.trim().split(' ')[0] !== nome) return {nome, errore: 'pagina sbagliata'};
  const gia = aside.querySelector(`button[aria-label="${SECONDA}"]`);
  if (gia) return {nome, errore: 'seconda gia piena', uguale: gia.innerText.trim() === testo};
  if (aside.querySelector('textarea')) return {nome, errore: APERTO};
  const add = aside.querySelector(`button[aria-label="${AGGIUNGI}"]`);
  if (!add) return {nome, errore: 'pulsante seconda assente'};
  add.click();
  let ta; for (let i = 0; i < 20 && !(ta = aside.querySelector('textarea')); i++) await new Promise(r => setTimeout(r, 200));
  if (!ta || ta.value) return {nome, errore: 'textarea assente o non vuota'};
  Object.getOwnPropertyDescriptor(HTMLTextAreaElement.prototype, 'value').set.call(ta, testo);
  ta.dispatchEvent(new Event('input', {bubbles: true}));
  await new Promise(r => setTimeout(r, 300));
  const sv = [...aside.querySelectorAll('button')].find(b => b.innerText.trim() === 'Save');
  if (!sv) return {nome, errore: 'Save assente'};
  sv.click();
  let letto = null;
  for (let i = 0; i < 30; i++) { await new Promise(r => setTimeout(r, 300)); const as = asideH(); if (!as) continue; const e2 = as.querySelector(`button[aria-label="${SECONDA}"]`); if (e2 && !as.querySelector('textarea')) { letto = e2.innerText.trim(); break; } }
  return {nome, ok: letto === testo, len: (letto || '').length};
};

// Cambia una prima casella già scritta, solo se il testo attuale è quello atteso, sul pulsante e nella textarea che si apre:
// se lì c'è altro, per esempio una modifica a mano non ancora salvata, non si tocca niente.
window.__correggi = async (nome, vecchio, testo) => {
  await window.__vai(window.__IDS[nome]);
  let aside = asideH();
  if (!aside || aside.querySelector('h1').innerText.trim().split(' ')[0] !== nome) return {nome, errore: 'pagina sbagliata'};
  const ed = aside.querySelector(`button[aria-label="${PRIMA}"]`);
  if (!ed) return {nome, errore: 'nessuna casella da modificare'};
  if (ed.innerText.trim() !== vecchio) return {nome, errore: 'testo attuale diverso', attuale: ed.innerText.trim().slice(0, 80)};
  ed.click();
  let ta; for (let i = 0; i < 20 && !(ta = aside.querySelector('textarea')); i++) await new Promise(r => setTimeout(r, 200));
  if (!ta) return {nome, errore: 'textarea assente'};
  for (let i = 0; i < 10 && ta.value.trim() !== vecchio; i++) await new Promise(r => setTimeout(r, 200));
  if (ta.value.trim() !== vecchio) return {nome, errore: 'la textarea non mostra il testo atteso', mostra: ta.value.slice(0, 60)};
  Object.getOwnPropertyDescriptor(HTMLTextAreaElement.prototype, 'value').set.call(ta, testo);
  ta.dispatchEvent(new Event('input', {bubbles: true}));
  await new Promise(r => setTimeout(r, 300));
  const sv = [...aside.querySelectorAll('button')].find(b => b.innerText.trim() === 'Save');
  if (!sv) return {nome, errore: 'Save assente'};
  sv.click();
  let letto = null;
  for (let i = 0; i < 30; i++) { await new Promise(r => setTimeout(r, 300)); const as = asideH(); if (!as) continue; const e2 = as.querySelector(`button[aria-label="${PRIMA}"]`); if (e2 && !as.querySelector('textarea')) { letto = e2.innerText.trim(); break; } }
  return {nome, ok: letto === testo, len: (letto || '').length};
};

// Cambia la seconda casella già scritta, solo se il testo attuale è quello atteso.
window.__correggi2 = async (nome, vecchio, testo) => {
  await window.__vai(window.__IDS[nome]);
  const aside = asideH();
  if (!aside || aside.querySelector('h1').innerText.trim().split(' ')[0] !== nome) return {nome, errore: 'pagina sbagliata'};
  const ed = aside.querySelector(`button[aria-label="${SECONDA}"]`);
  if (!ed) return {nome, errore: 'nessuna seconda casella da modificare'};
  if (ed.innerText.trim() !== vecchio) return {nome, errore: 'testo attuale diverso', attuale: ed.innerText.trim().slice(0, 80)};
  ed.click();
  let ta; for (let i = 0; i < 20 && !(ta = aside.querySelector('textarea')); i++) await new Promise(r => setTimeout(r, 200));
  if (!ta) return {nome, errore: 'textarea assente'};
  if (ta.value.trim() !== vecchio) return {nome, errore: 'la textarea non mostra la seconda casella', mostra: ta.value.slice(0, 60)};
  Object.getOwnPropertyDescriptor(HTMLTextAreaElement.prototype, 'value').set.call(ta, testo);
  ta.dispatchEvent(new Event('input', {bubbles: true}));
  await new Promise(r => setTimeout(r, 300));
  const sv = [...aside.querySelectorAll('button')].find(b => b.innerText.trim() === 'Save');
  if (!sv) return {nome, errore: 'Save assente'};
  sv.click();
  let letto = null;
  for (let i = 0; i < 30; i++) { await new Promise(r => setTimeout(r, 300)); const as = asideH(); if (!as) continue; const e2 = as.querySelector(`button[aria-label="${SECONDA}"]`); if (e2 && !as.querySelector('textarea')) { letto = e2.innerText.trim(); break; } }
  return {nome, ok: letto === testo, len: (letto || '').length};
};

// Rilegge le caselle dal server, senza passare dalla pagina aperta. Vale per i testi, non per il Gear.
// Risponde solo se la risposta lo conferma punto per punto, come quella vera (guardata il 29 dicembre: un solo
// pannello con un nome, dentro un blocco che la pagina mostra dopo, col titolo «Instructions» e i pulsanti delle caselle):
// - nella risposta c'è un solo pannello con un nome, ed è il suo: accanto a quello di un altro non si sceglie;
// - nel pannello c'è il titolo «Instructions», una volta sola;
// - ogni casella si vede: o ha il suo testo, uno solo, o ha ciò che la dà per vuota. Per la prima è la scritta
//   «Give the character new instructions!» nel pannello (così nei giri dal 17 al 23 dicembre, letti dal server:
//   storico/passaggio/13-accesso-claude.md); per la seconda è il pulsante che la aggiunge.
//   Il solo titolo, senza niente sotto, non vuol dire «caselle vuote».
// In ogni altro caso (sessione scaduta, errore del sito, pagina a metà) dà «errore», col perché.
window.__server = async (nome) => {
  const dove = '/dashboard/characters/' + window.__IDS[nome];
  const r = await fetch(dove, {cache: 'no-store'});
  const d = new DOMParser().parseFromString(await r.text(), 'text/html');
  const no = perche => ({nome, errore: 'il server non ha dato la sua scheda', perche});
  if (!r.ok || new URL(r.url).pathname !== dove) return no('la risposta non viene dalla sua pagina');
  const chi = h => h.textContent.trim().split(' ')[0];
  const pannelli = [...d.querySelectorAll('aside')].filter(a => a.querySelector('h1'));
  const altri = [...d.querySelectorAll('h1')].map(chi).filter(n => n !== nome && n in window.__IDS);
  if (pannelli.length !== 1 || chi(pannelli[0].querySelector('h1')) !== nome || altri.length) return no('non un solo pannello, il suo');
  const as = pannelli[0];
  if ([...as.querySelectorAll('h2')].filter(h => h.textContent.trim().toUpperCase() === 'INSTRUCTIONS').length !== 1) return no('il titolo delle istruzioni manca o e ripetuto');
  const testi = l => [...new Set([...as.querySelectorAll(`button[aria-label="${l}"]`)].map(b => b.textContent.trim()).filter(Boolean))];
  const prime = testi(PRIMA), seconde = testi(SECONDA);
  const daScrivere = /new\s+instructions/i.test(as.textContent);
  const daAggiungere = !!as.querySelector(`button[aria-label="${AGGIUNGI}"]`);
  if (prime.length > 1 || seconde.length > 1) return no('due testi per la stessa casella');
  if (!prime.length && (!daScrivere || seconde.length)) return no('la prima casella non si vede, ne piena ne vuota');
  if (prime.length && !seconde.length && !daAggiungere) return no('la seconda casella non si vede, ne piena ne vuota');
  return {nome, prima: prime[0] ?? null, seconda: seconde[0] ?? null};
};

// Impronta di un testo, uguale a gear.hh in Python: serve a confrontare pagina e file senza copiare il testo.
window.__hh = s => { let h = 0; for (let i = 0; i < s.length; i++) h = (Math.imul(h, 31) + s.charCodeAt(i)) >>> 0; return h; };
// Seconda impronta, fatta in un altro modo (FNV-1a), uguale a gear.hf: due testi diversi che ingannano la prima non ingannano anche questa.
window.__hf = s => { let h = 2166136261; for (let i = 0; i < s.length; i++) h = Math.imul(h ^ s.charCodeAt(i), 16777619) >>> 0; return h; };
const PUL = s => s.split(/\s+/).filter(Boolean).join(' ');

// Legge tutti e undici in background in window.__R; si guarda window.__Rfine finché è true.
window.__leggiTutti = () => {
  window.__R = {}; window.__Rfine = false; window.__Rerr = null;
  (async () => { try { for (const n of Object.keys(window.__IDS)) window.__R[n] = await window.__L(n); } catch (e) { window.__Rerr = String(e); } window.__Rfine = true; })();
  return 'avviato';
};

// Per ciascuno: [voci, impronta delle impronte in ordine, impronta delle impronte ordinate, impronta della prima casella].
window.__impronte = () => { const o = {}; for (const n of Object.keys(window.__R)) { const s = window.__R[n]; const hv = s.voci.map(v => window.__hh(PUL(v))); o[n] = [hv.length, window.__hh(hv.join(',')), window.__hh(hv.slice().sort((a, b) => a - b).join(',')), window.__hh(s.prima || '')]; } return JSON.stringify(o); };

// --- La lettura leggera (28 dicembre 2026): dalla pagina esce solo ciò che il workspace non ha già. ---
// Gli stessi conti stanno in gear.py (impronta_testo, taglia_intestazione, compatta): se cambia uno, cambia l'altro.

// [impronta, lunghezza, seconda impronta] di un testo; null resta null. In Python si confrontano con gear.stessa.
window.__imp = t => t == null ? null : [window.__hh(t), t.length, window.__hf(t)];

// L'intestazione di una cronaca in tre pezzi: ciò che precede l'ordine, l'impronta dell'ordine girato, ciò che lo segue.
const FRASE = ' with the instructions ';
window.__testa = h => {
  if (!h) return null;
  const k = h.indexOf(FRASE);
  if (k < 0) return [h, null, ''];
  const a = k + FRASE.length; let z = h.lastIndexOf('\n\n'); if (z <= a) z = h.length;
  return [h.slice(0, a), window.__imp(h.slice(a, z)), h.slice(z)];
};

// Dopo __leggiTutti. `base` è ciò che stampa `python3 strumenti/gear.py impronte`: per ognuno l'impronta del Gear
// già salvato. Escono per intero le cronache; caselle e ordine girato escono come impronte, e `gear.py ricomponi`
// li riprende dai piani. Una scheda letta male esce con «errore».
// Il Gear di chi l'ha cambiato esce a righe («righe»: i posti tolti dalla lista di prima e, col loro posto, le
// righe nuove) se la pagina ha in memoria la lista che il workspace ha già: la tiene in localStorage, per ognuno
// «a» è la lista che aveva l'impronta di base e «b» l'ultima vista. Se la memoria manca o non è quella, esce il
// Gear intero («voci»). Stesso conto di gear.compatta e gear.righe_cambiate in Python.
const CHIAVE_GEAR = 'claude_gear';
const HV = v => v.map(x => window.__hh(PUL(x)));
const IMPG = hv => [hv.length, window.__hh(hv.join(',')), window.__hh(hv.slice().sort((a, b) => a - b).join(','))];
const RIGHE = (a, b) => {
  const n = a.length, m = b.length, T = Array.from({length: n + 1}, () => new Array(m + 1).fill(0));
  for (let i = n - 1; i >= 0; i--) for (let j = m - 1; j >= 0; j--) T[i][j] = a[i] === b[j] ? T[i + 1][j + 1] + 1 : Math.max(T[i + 1][j], T[i][j + 1]);
  const via = [], piu = [];
  let i = 0, j = 0;
  while (i < n && j < m) { if (a[i] === b[j]) { i++; j++; } else if (T[i + 1][j] >= T[i][j + 1]) via.push(i++); else piu.push(j++); }
  while (i < n) via.push(i++);
  while (j < m) piu.push(j++);
  return [via, piu];
};
window.__compatta = (base) => {
  const o = {_base: base._base}, N = {};
  let M = null;
  try { M = JSON.parse(localStorage.getItem(CHIAVE_GEAR) || '{}'); } catch (e) { M = null; }
  if (!M || typeof M !== 'object' || Array.isArray(M)) M = {};
  for (const n of Object.keys(window.__IDS)) {
    const s = window.__R && window.__R[n];
    if (!s || s.errore) { o[n] = {nome: n, errore: (s && s.errore) || 'non letta'}; if (M[n]) N[n] = M[n]; continue; }
    const hv = HV(s.voci);
    const g = IMPG(hv), b = base[n] || [];
    o[n] = {nome: s.nome, salute: s.salute, luogo: s.luogo, zona: s.zona, inCalcolo: s.inCalcolo, turno: s.turno,
      p: window.__imp(s.prima), s: window.__imp(s.seconda), i: window.__testa(s.intestazione), g, scene: s.scene};
    const m = M[n] && typeof M[n] === 'object' ? M[n] : {};
    const nota = [m.a, m.b].find(x => {
      if (!Array.isArray(x) || !x.every(r => typeof r === 'string') || b.length !== 3) return false;
      const f = IMPG(HV(x));
      return f[0] === b[0] && f[1] === b[1] && f[2] === b[2];
    });
    const cambiato = g[0] !== b[0] || g[1] !== b[1];
    if (cambiato && nota) { const [via, piu] = RIGHE(HV(nota), hv); o[n].righe = {via, piu: piu.map(k => [k, s.voci[k]])}; }
    else if (cambiato) o[n].voci = s.voci;
    N[n] = {a: nota || (cambiato ? null : s.voci), b: s.voci};
  }
  try { localStorage.setItem(CHIAVE_GEAR, JSON.stringify(N)); } catch (e) {}
  return JSON.stringify(o);
};

// Le caselle di tutti rilette dal server, come impronte: è ciò che vuole `piano.py segna-tutti`. Chi non si riesce
// a rileggere, nemmeno al secondo tentativo, esce null: per `segna-tutti` è «non riletto», non «casella vuota».
window.__serverImpronte = async () => JSON.stringify(Object.fromEntries(await Promise.all(Object.keys(window.__IDS).map(async n => {
  for (let k = 0; k < 2; k++) {
    try { const s = await window.__server(n); if (!s.errore) return [n, [window.__imp(s.prima), window.__imp(s.seconda)]]; } catch (e) {}
    await new Promise(r => setTimeout(r, 800));
  }
  return [n, null];
}))));
})();
