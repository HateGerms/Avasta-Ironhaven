// Atlas oggi, il resoconto. La pagina è fissa: tutto ciò che cambia a ogni turno sta in dati.json, scritto da
// strumenti/pagina.py. Qui i dati si dispongono soltanto. Nei testi di dati.json vale il **grassetto**.
// Ciò che si legge sullo schermo è in inglese (Davide, 29 dicembre 2026): si chiama «Atlas Today».

const $ = id => document.getElementById(id);
const sicuro = s => String(s ?? '').replace(/[&<>"]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]));
const ricco = s => sicuro(s).replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>').replace(/`([^`]+)`/g, '$1');
const tanti = (n, uno, molti) => `${n} ${n === 1 ? uno : molti}`;
const freccia = '<i class="arrow" aria-hidden="true"></i>';
const FASI = {'02': 'Pre-dawn', '06': 'Morning', '10': 'Noon', '14': 'Afternoon', '18': 'Evening', '22': 'Midnight'};
const ora = id => `${id.slice(-2)}:00`;
const giorno = id => new Intl.DateTimeFormat('en-US', {timeZone: 'UTC', day: 'numeric', month: 'short'}).format(new Date(`${id.slice(0, 10)}T12:00:00Z`));
const quando = id => `${giorno(id)} · ${ora(id)}`;
const pillola = (testo, tipo = '') => `<span class="pill ${tipo}">${sicuro(testo)}</span>`;
const barra = stati => `<span class="seg" aria-hidden="true">${stati.map(v => `<i class="${v}"></i>`).join('')}</span>`;
const conto = (n, N) => `<span class="val">${n}<span> / ${N}</span></span>`;
const titolo = (id, nome, nota) => `<div class="title"><h2 id="${id}-titolo">${nome}</h2><span>${sicuro(nota)}</span></div>`;
const parte = (id, dentro) => `<section id="${id}" aria-labelledby="${id}-titolo">${dentro}</section>`;
const numeri = righe => `<div class="nums">${righe.map(([n, uno, molti, classe]) => `<span class="${n ? classe : 'zero'}"><i></i><b>${n}</b> ${n === 1 ? uno : molti}</span>`).join('')}</div>`;
const altro = (nome, corpo, nota = '') =>
  `<details class="more"><summary class="sumline"><span>${sicuro(nome)}</span><span class="quiet">${sicuro(nota)}</span>${freccia}</summary><div class="foldbody">${corpo}</div></details>`;
const somma = (righe, quanto) => righe.reduce((n, x) => n + quanto(x), 0);
const voce = (k, v, destra = '') => `<div class="schedule"><div class="line"><h4>${ricco(k)}</h4>${destra}</div>${v ? `<p>${ricco(v)}</p>` : ''}</div>`;

let D;             // i dati del turno
let vecchi = false; // si sta mostrando l'ultimo resoconto messo da parte, perché quello nuovo non si legge
const fogli = {};  // i dettagli che si aprono toccando: chiave -> {sopra, titolo, corpo}
const liste = {};  // ciò che copia il tastino di ogni lista: titolo -> blocchi di testo che non si spezzano
const apre = (chiave, classe, dentro) => `<button type="button" class="${classe}" aria-haspopup="dialog" data-foglio="${chiave}">${dentro}</button>`;

// --- il tastino che copia una lista, già scritta come la vuole Discord ---

// Un messaggio di Discord tiene 2000 caratteri: una lista più lunga si divide, e il tastino copia una parte per volta.
// Nelle scorte si copia quello che si vede: quantità, descrizione, a che serve e chi l'ha detto.
const DISCORD = 2000;
const nudo = s => String(s ?? '').replace(/\*\*|`/g, '').replace(/[*_~|]/g, '\\$&');
const punto = (k, v = '', nota = '') => `- ${nudo(k)}${v ? `: **${nudo(v)}**` : ''}${nota ? ` · *${nudo(nota)}*` : ''}`;
const paragrafo = (k, v = '') => `- **${nudo(k)}**${v ? `: ${nudo(v)}` : ''}`;
const conTitolo = (nome, righe) => {  // un gruppo resta intero, col suo titolo; si spezza solo se da solo riempie mezzo messaggio
  const tutte = righe.map((r, k) => k ? r : `**${nudo(nome)}**\n${r}`), unite = tutte.join('\n');
  return unite.length > DISCORD / 2 ? tutte : unite ? [unite] : [];
};
function messaggi(nome) {
  const piede = `-# ${D.turno.nome} of ${giorno(D.turno.id)}`, posto = DISCORD - nome.length - piede.length - 20, parti = [[]];
  for (const b of liste[nome]) {
    if (parti.at(-1).length && [...parti.at(-1), b].join('\n').length > posto) parti.push([]);
    parti.at(-1).push(b);
  }
  return parti.map((p, k) => [`### ${nudo(nome)}${parti.length > 1 ? ` (${k + 1}/${parti.length})` : ''}`, ...p, piede].join('\n'));
}
// Solo l'icona, come sul sito di Avasta (Davide, 29 dicembre 2026); accanto, la parte che copia se sono più d'una.
const disegno = (d, classe) => `<svg class="${classe}" viewBox="0 0 24 24" aria-hidden="true"><path d="${d}"/></svg>`;
const ICONE = disegno('M10.5 8.5h8a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2h-8a2 2 0 0 1-2-2v-8a2 2 0 0 1 2-2zM5.5 15.5a2 2 0 0 1-2-2v-8a2 2 0 0 1 2-2h8a2 2 0 0 1 2 2', 'prima') + disegno('M5 12.5l4.5 4.5L19 7.5', 'dopo');
const etichetta = (k, N) => N > 1 ? `${k + 1}/${N}` : '';
function tasto(nome, blocchi) {
  liste[nome] = blocchi;
  const parti = messaggi(nome).length;
  return `<div class="copylist${parti > 1 ? ' larga' : ''}"><button type="button" data-lista="${sicuro(nome)}" data-parte="0" aria-label="Copy the list">${ICONE}<span role="status">${etichetta(0, parti)}</span></button></div>`;
}
async function negliAppunti(testo) {
  try { await navigator.clipboard.writeText(testo); return true; }
  catch {  // dove il telefono non lo permette, come si faceva prima
    const t = document.createElement('textarea');
    t.value = testo; t.readOnly = true; t.style.cssText = 'position:fixed;top:0;opacity:0'; document.body.append(t); t.select();
    try { return document.execCommand('copy'); } catch { return false; } finally { t.remove(); }
  }
}

// --- esiti: com'è andato ogni turno ---

const PAROLE = {ok: 'Done', parte: 'Partly', no: 'Failed'}, PESO = {no: 0, parte: 1, ok: 2};
const quanti = (esiti, segno) => esiti.filter(e => e.segno === segno).length;

function persona(e) {
  return `<article class="person"><div class="line"><h3>${sicuro(e.chi)}</h3>${pillola(PAROLE[e.segno], e.segno === 'ok' ? '' : e.segno)}</div>` +
    `<dl><dt>Asked</dt><dd>${ricco(e.richiesta)}</dd><dt>Result</dt><dd class="result">${ricco(e.racconto)}` +
    `${e.numeri ? `<span class="number ${e.segno}">${sicuro(e.numeri)}</span>` : ''}</dd></dl></article>`;
}

function esiti() {
  const risolti = D.turni.filter(t => !t.arriva).reverse(), tutti = risolti.flatMap(t => t.esiti), arrivo = D.turni.filter(t => t.arriva);
  const riga = t => {
    const ok = quanti(t.esiti, 'ok'), N = t.esiti.length, storti = t.esiti.filter(e => e.segno !== 'ok');
    fogli[`t${t.id}`] = {sopra: `${quando(t.id)} · ${ok} of ${N} done`, titolo: t.nome,
      corpo: [...t.esiti].sort((a, b) => PESO[a.segno] - PESO[b.segno]).map(persona).join('')};
    return apre(`t${t.id}`, `turn${t.id === D.turno.id ? ' fresh' : ''}`,
      `<span class="rowtop"><span class="clock">${t.id.slice(0, 10) === D.turno.id.slice(0, 10) ? ora(t.id) : quando(t.id)}</span><span class="phase">${sicuro(t.nome)}</span>` +
      `<span class="status" aria-label="${ok} done out of ${N}">${barra(t.esiti.map(e => e.segno).sort((a, b) => PESO[b] - PESO[a]))}${conto(ok, N)}</span>${freccia}</span>` +
      `<span class="brief">${storti.length ? storti.map(e => `<strong>${sicuro(e.chi)}</strong> · ${ricco(e.nota)}`).join('<br>') : N ? 'Every job got done.' : 'Results not recorded yet.'}</span>`);
  };
  return parte('esiti', titolo('esiti', 'Turn results', risolti.length === 1 ? 'the last turn' : `the last ${risolti.length} turns`) +
    numeri([[quanti(tutti, 'ok'), 'done', 'done', ''], [quanti(tutti, 'parte'), 'partly', 'partly', 'parte'], [quanti(tutti, 'no'), 'failed', 'failed', 'no']]) +
    `<div class="panel">${risolti.map(riga).join('')}</div>` +
    (arrivo.length ? `<div class="pending"><span>Coming up</span><span class="list">${arrivo.map(t => `<a href="#aspettative">${ora(t.id)} ${sicuro(t.nome)}</a>`).join('')}</span></div>` : ''));
}

// --- aspettative: che cosa arriva, che cosa viene dopo, che cosa ci aspettavamo ---

function aspettative() {
  const risolti = D.turni.filter(t => !t.arriva).reverse(), prossime = D.attese.filter(a => a.prossimo);
  const riga = (nome, testo) => testo ? `<dt>${nome}</dt><dd>${ricco(testo)}</dd>` : '';
  const previsione = t => {
    const punti = t.id === D.prossimo.id ? prossime : [], con = D.persone.map((p, k) => [k + 1, p, p.ordini.find(o => o.turno === t.id)]).filter(x => x[2]);
    fogli[`o${t.id}`] = {sopra: `${quando(t.id)} · ${tanti(con.length, 'order', 'orders')}`, titolo: t.nome, corpo: con.map(([k, p, o]) =>
      `<article class="person"><h3><span>${k}</span>${sicuro(p.nome)}</h3><p>${sicuro(o.breve)}</p><details><summary>Full order</summary><p>${sicuro(o.testo)}</p></details></article>`).join('') +
      '<p class="quiet">To change one, tell me its number.</p>'};
    if (punti.length) fogli.attese = {sopra: `${quando(t.id)} · ${tanti(punti.length, 'thing', 'things')} to watch`, titolo: 'What we expect', corpo: punti.map(a =>
      `<article class="person"><h3>${ricco(a.titolo)}</h3><p>${ricco(a.ora)}</p><dl>${riga('So far', a.finora)}${riga('Comes from', a.origine)}${riga('Who, where', a.chi)}</dl></article>`).join('')};
    return `<article class="forecast" id="f${t.id}"><div class="rowtop"><span class="clock">${ora(t.id)}</span><h3 class="phase">${sicuro(t.nome)}</h3>${pillola(tanti(con.length, 'order', 'orders'))}</div>` +
      (punti.length ? `<ul>${punti.slice(0, 4).map(a => `<li><b>${ricco(a.titolo)}</b> · ${sicuro(a.corto)}</li>`).join('')}</ul>` : '') +
      `<div class="acts">${punti.length ? apre('attese', 'inline-act', `${punti.length > 4 ? `All ${punti.length} of them` : 'Details'}${freccia}`) : ''}` +
      `${con.length ? apre(`o${t.id}`, 'inline-act', `Read the orders${freccia}`) : ''}</div></article>`;
  };
  const dopo = {};  // ciò che è già in calendario per i turni seguenti: attese con una scadenza e passi della scala con un turno
  for (const a of D.attese) if (!a.prossimo) (dopo[a.turno] ??= []).push([a.titolo, a.corto]);
    else if (a.turno > D.prossimo.id) (dopo[a.turno] ??= []).push([a.titolo, 'Deadline. It is already among the things to watch now.']);
  for (const p of D.scala.filter(p => p.tipo === 'attivo')) for (const x of p.pezzi)
    if (x.segno !== 'fatto' && x.turno > D.prossimo.id) (dopo[x.turno] ??= []).push([`${x.nome}, ${p.titolo}`, x.corto]);
  const poi = Object.keys(dopo).sort();
  return parte('aspettative', titolo('aspettative', 'Expected', '') + '<div class="panel">' + D.turni.filter(t => t.arriva).map(previsione).join('') +
    (poi.length ? altro('Later turns', poi.map(id => `<div class="schedule"><h4>${quando(id)} · ${FASI[id.slice(-2)]}</h4>` +
      dopo[id].map(([k, v]) => `<p><strong>${ricco(k)}</strong> · ${sicuro(v)}</p>`).join('') + '</div>').join(''), tanti(poi.length, 'turn', 'turns')) : '') +
    (risolti.length ? altro('What we expected before', risolti.map(t => apre(`t${t.id}`, 'past',
      `<span class="line"><b>${quando(t.id)} · ${sicuro(t.nome)}</b>${freccia}</span><span class="brief">${sicuro([...new Set(t.esiti.map(e => e.chiesto))].join(' · '))}</span>`)).join(''),
      tanti(risolti.length, 'turn', 'turns')) : '') + '</div>');
}

// --- scala tecnologica ---

function progetto(p) {
  const per = k => p.pezzi.filter(x => x.segno === k), fatti = per('fatto').length, N = p.pezzi.length;
  const sintesi = per('adesso').length ? `In progress: ${per('adesso').map(x => x.nome).join(', ')}.${per('manca').length ? ` Then: ${per('manca')[0].nome}.` : ''}`
    : per('manca').length ? `To do: ${per('manca')[0].nome}.` : p.obiettivo;
  const passo = x => `<li class="step"><div class="step-head"><b>${ricco(x.nome)}</b><span class="when">${x.turno ? quando(x.turno) : {manca: 'Date to set', adesso: 'In progress'}[x.segno] ?? ''}</span></div>` +
    `${x.corto ? `<p>${sicuro(x.corto)}</p>` : ''}</li>`;
  const gruppi = [['adesso', 'In progress'], ['manca', 'To do'], ['fermo', 'Paused'], ['fatto', 'Done']].filter(([k]) => per(k).length).map(([k, nome]) =>
    `<div class="step-group ${k}"><h4 class="eyebrow">${nome} · ${per(k).length}</h4><ul>${per(k).map(passo).join('')}</ul></div>`).join('');
  const copia = tasto(`${p.titolo} · ${fatti}/${N}`, [['adesso', 'In progress'], ['manca', 'To do'], ['fermo', 'Paused'], ['fatto', 'Done']].flatMap(([k, nome]) =>
    conTitolo(nome, per(k).map(x => k === 'fatto' ? punto(x.nome) : paragrafo(x.nome, x.corto)))));
  return `<details class="project"><summary><div class="project-title"><h3>${ricco(p.titolo)}</h3><span aria-label="${fatti} steps done out of ${N}">${conto(fatti, N)}</span>${freccia}</div>` +
    `${barra(['fatto', 'adesso', 'manca', 'fermo'].flatMap(k => per(k).map(() => k)))}<p>${ricco(sintesi)}</p></summary><div class="steps">${copia}${gruppi}</div></details>`;
}

function riassunto(p) {  // un progetto in corso, per chi lo legge su Discord: a che punto è, che cosa si fa, che cosa manca
  const nomi = k => p.pezzi.filter(x => x.segno === k).map(x => nudo(x.nome)).join('; '), riga = (nome, k) => nomi(k) ? `\n- ${nome}: ${nomi(k)}` : '';
  return `**${nudo(p.titolo)}** · ${p.pezzi.filter(x => x.segno === 'fatto').length}/${p.pezzi.length} steps done${riga('In progress', 'adesso')}${riga('To do', 'manca')}${riga('Paused', 'fermo')}`;
}

function scala() {
  const di = tipo => D.scala.filter(p => p.tipo === tipo), attivi = di('attivo'), coda = tipo => D.coda.filter(x => x.tipo === tipo).map(x => [x.titolo, x.testo]);
  const elenco = (nome, righe) => righe.length ? altro(nome, tasto(`Technology · ${nome}`, righe.map(([k, v]) => paragrafo(k, v))) + righe.map(([k, v]) => voce(k, v)).join(''), String(righe.length)) : '';
  const chiave = '<div class="key"><span><i></i>Done</span><span class="adesso"><i></i>In progress</span><span class="manca"><i></i>To do</span></div>';
  return parte('scala', titolo('scala', 'Technology', tanti(attivi.length, 'active project', 'active projects')) + '<div class="panel">' +
    (attivi.length ? altro('In progress', tasto('Technology · In progress', attivi.map(riassunto)) + chiave + attivi.map(progetto).join(''), String(attivi.length)) : '') + elenco('Next', coda('prossimo')) +
    elenco('Paused', [...di('fermo').map(p => [p.titolo, p.nota]), ...coda('fermo')]) + elenco('Done', di('finito').map(p => [p.titolo, p.obiettivo || p.nota])) + '</div>');
}

// --- scorte: quanto c'è di ogni cosa e quanto rende un turno. I numeri stanno solo qui, non nei passi della scala ---

function scorte() {
  const S = D.scorte;
  if (!S?.gruppi?.length) return '';
  const insieme = righe => righe.filter(([, v]) => v).map(([k, v]) => `${k}: ${v}`).join(' · '), nota = righe => insieme(righe) ? `<p class="quiet">${ricco(insieme(righe))}</p>` : '';
  // Aperta la categoria si vede tutto, senza una seconda tendina per voce (Davide, 29 dicembre 2026).
  const riga = x => `<div class="schedule"><div class="line"><h4>${ricco(x.voce)}</h4><b class="qty">${ricco(x.quanto)}</b></div>${x.dettagli ? `<p>${ricco(x.dettagli)}</p>` : ''}${nota([['For', x.per], ['Source', x.fonte]])}</div>`;
  const pezzo = x => `<li>${ricco(x.nome)}${nota([['With', x.chi], ['Last examined', x.visto]])}</li>`;  // un componente alieno del catalogo
  const pezzi = c => `<div class="schedule"><div class="line"><h4>${ricco(c.nome)}</h4><b class="qty">${tanti(c.pezzi.length, 'part', 'parts')}</b></div><ul class="parts">${c.pezzi.map(pezzo).join('')}</ul></div>`;
  const sotto = x => [x.dettagli && nudo(x.dettagli), x.per && `For: ${nudo(x.per)}`, x.fonte && `*${nudo(x.fonte)}*`].filter(Boolean).join(' · ');
  const copia = (nome, voci, catalogo = []) => tasto(`Stock · ${nome}`, [...voci.map(x => punto(x.voce, x.quanto) + (sotto(x) ? `\n  - ${sotto(x)}` : '')),
    ...catalogo.flatMap(c => conTitolo(c.nome, c.pezzi.map(p => punto(p.nome, '', insieme([['With', p.chi], ['Last examined', p.visto]])))))]);
  const gruppo = g => altro(g.nome, copia(g.nome, g.voci, g.catalogo) + g.voci.map(riga).join('') + (g.catalogo ?? []).map(pezzi).join(''),
    String(g.voci.length + somma(g.catalogo ?? [], c => c.pezzi.length)));
  const resa = x => `<div class="schedule"><h4>${ricco(x.lavoro)}</h4><p>${ricco(x.resa)}</p>${nota([['Source', x.fonte]])}</div>`;
  const tutte = S.gruppi.flatMap(g => g.voci), nuove = [...tutte, ...S.finite].filter(x => x.nuova), rese = S.rese ?? [];
  return parte('scorte', titolo('scorte', 'Stock', tanti(tutte.length, 'item', 'items')) + '<div class="panel">' +
    (S.carenze ? `<article class="forecast"><span class="eyebrow">${sicuro(S.carenze.titolo)}</span><p>${ricco(S.carenze.testo)}</p></article>` : '') +
    (nuove.length ? altro('Updated in the last turn', copia('Updated in the last turn', nuove) + nuove.map(riga).join(''), String(nuove.length)) : '') + S.gruppi.map(gruppo).join('') +
    (S.finite.length ? altro('Used up', copia('Used up', S.finite) + S.finite.map(riga).join(''), String(S.finite.length)) : '') + '</div>' +
    (rese.length ? `<div class="panel apart">${altro('What one turn yields', rese.map(g => altro(g.nome, tasto(`One turn yields · ${g.nome}`, g.voci.map(x => punto(x.lavoro, x.resa, x.fonte))) + g.voci.map(resa).join(''), String(g.voci.length))).join(''),
      String(somma(rese, g => g.voci.length)))}</div>` : ''));
}

// --- macchine da tenere vive nel racconto ---

function macchine() {
  const M = D.macchine, di = (...stati) => M.voci.filter(x => stati.includes(x.stato)), male = {assente: 'no', scaduta: 'warn', fuori: 'warn', domani: 'warn'};
  const perRatiba = {mandato: 'Reported to Ratiba, waiting for an answer.', risolto: 'Reported to Ratiba and fixed.'};
  const testa = (x, pill) => `<div class="rowtop"><h3 class="phase">${sicuro(x.nome)}</h3>${pill}</div>`;
  const assente = x => `<article class="forecast">${testa(x, pillola('Not found', 'no'))}<p>${sicuro(x.dettaglio)}.${perRatiba[x.ratiba] ? ` ${perRatiba[x.ratiba]}` : ''}</p>` +
    (perRatiba[x.ratiba] ? '' : `<div class="acts"><a class="inline-act" href="#ratiba">To report to Ratiba${freccia}</a></div>`) + '</article>';
  const riga = x => `<div class="schedule"><div class="line"><h4>${sicuro(x.nome)}</h4>${pillola(x.stato === 'assente' ? 'Not found' : x.dettaglio, male[x.stato])}</div>` +
    `${x.vista ? `<p class="quiet">Last named: ${sicuro(x.vista)}</p>` : ''}</div>`;
  const elenco = (nome, voci) => altro(nome, tasto(`Machines · ${nome}`, voci.map(x => punto(x.nome, x.stato === 'assente' ? 'Not found' : x.dettaglio, x.vista && `last named ${x.vista}`))) + voci.map(riga).join(''), String(voci.length));
  const gruppi = {};  // le categorie, nell'ordine in cui arrivano
  for (const x of M.voci) (gruppi[x.gruppo] ??= []).push(x);
  return parte('macchine', titolo('macchine', 'Machines', `${M.vive} of ${M.tutte} in good order`) +
    numeri([[M.vive, 'in good order', 'in good order', ''], [di('scaduta', 'fuori').length, 'to be named', 'to be named', 'parte'], [di('assente').length, 'not found', 'not found', 'no']]) +
    `<div class="panel">${di('assente').map(assente).join('')}${di('scaduta', 'domani').map(x => `<article class="forecast">${testa(x, pillola(x.dettaglio, 'warn'))}</article>`).join('')}` +
    `${di('fuori').length ? elenco('To be named, outside the walls', di('fuori')) : ''}` +
    `${Object.keys(gruppi).map(g => elenco(g, gruppi[g])).join('')}</div>`);
}

// --- per Ratiba ---

// L'indirizzo email dell'account non sta nei dati, che sono pubblici: nei messaggi c'è un segnaposto, e l'indirizzo
// lo scrivi una volta qui. Resta in questo telefono e la pagina lo mette nel messaggio quando lo copi.
const SEGNAPOSTO = '[account email]';
const posta = () => { try { return localStorage.getItem('atlas-email') || ''; } catch { return ''; } };
const conPosta = m => posta() ? m.split(SEGNAPOSTO).join(posta()) : m;

function ratiba() {
  const r = D.ratiba, n = r.messaggi.length;
  let dentro = '';
  const serve = r.messaggi.some(m => m.includes(SEGNAPOSTO));
  const email = !serve ? '' : posta() ? `<p class="mail">Account email: <b>${sicuro(posta())}</b>, only on this phone. <button type="button" data-posta="cambia">Change</button></p>`
    : '<div class="mail"><label for="posta">Account email: write it once. It stays only on this phone, never in the public files.</label>' +
      '<div class="mailrow"><input id="posta" type="email" inputmode="email" autocomplete="email" autocapitalize="off"><button type="button" data-posta="salva">Save</button></div></div>';
  if (n) dentro += `<article class="forecast"><span class="eyebrow">To send</span>${r.domande.map(x => `<p>${ricco(x)}</p>`).join('')}${email}` +
    r.messaggi.map((m, k) => `<button type="button" class="copy" data-copia="messaggio${k + 1}">Copy the message</button>`).join('') + '</article>' +
    r.messaggi.map((m, k) => altro(n > 1 ? `Read message ${k + 1}` : 'Read the message',
      `<div><textarea class="msg" id="messaggio${k + 1}" readonly aria-label="Message for Ratiba">${sicuro(conPosta(m))}</textarea></div>`)).join('');
  for (const [chiave, nome] of [['mandati', 'Sent, waiting for an answer'], ['aperti', 'Still open'], ['risolti', 'Solved']])
    if (r[chiave].length) dentro += altro(nome, r[chiave].map(x => voce(x, '')).join(''), String(r[chiave].length));
  return parte('ratiba', titolo('ratiba', 'For Ratiba', n ? tanti(n, 'message to send', 'messages to send') : 'nothing to send') +
    `<div class="panel">${dentro || '<p class="turn">Nothing to report.</p>'}</div>`);
}

function disegna() {
  $('prossimo').textContent = `${D.prossimo.nome} · ${ora(D.prossimo.id)}`;
  const tue = [...D.tocca.map(ricco), ...(D.ratiba.messaggi.length ? [`<a href="#ratiba">${D.ratiba.messaggi.length > 1 ? 'Messages' : 'Message'} for Ratiba to send</a>`] : [])];
  $('tocca').innerHTML = `<b>Your call</b><ul>${tue.map(x => `<li>${x}</li>`).join('')}</ul>`;
  $('tocca').hidden = !tue.length;
  $('contenuto').innerHTML = esiti() + aspettative() + scala() + scorte() + macchine() + ratiba();
  const feriti = D.persone.filter(p => p.salute !== 'Healthy').map(p => `${p.nome}, ${p.salute || 'health not read'}`);
  $('origine').textContent = `Report after ${D.turno.nome}, ${quando(D.turno.id)} · ${feriti.length ? `To heal: ${feriti.join('; ')}` : 'Everyone healthy'}`;
}

// --- i tocchi ---

function avvia() {
  // A che punto è la giornata: si ricalcola da sola finché la pagina è aperta.
  const orologio = d => new Intl.DateTimeFormat('en-GB', {hour: '2-digit', minute: '2-digit', hourCycle: 'h23', timeZone: 'Europe/Dublin'}).format(d);
  const dico = () => {
    const T = new Date(D.prossimo.quando), G = new Date(D.prossimo.giro);
    const n = Date.now(), min = Math.ceil((T - n) / 6e4), h = Math.floor(min / 60), r = min % 60, tardi = n - G >= 40 * 6e4;
    $('tra').textContent = n < T ? `in ${[h ? `${h} h` : '', r || !h ? `${r} min` : ''].filter(Boolean).join(' ')}`
      : n < G ? 'the site is computing' : tardi ? 'round is late' : `round in progress until ${orologio(new Date(+G + 40 * 6e4))}`;
    const senzaRete = navigator.onLine === false;
    $('avviso').textContent = senzaRete ? 'Offline: this is the last report read.'
      : vecchi ? 'The new data cannot be read: this is the last report read.'
      : tardi ? `The ${orologio(G)} round has not updated the page. If its message is missing too, write “giro” in the chat.` : '';
    $('avviso').hidden = !tardi && !senzaRete && !vecchi;
  };
  dico(); setInterval(dico, 3e4);

  // I dettagli: un foglio che sale dal basso. Dove la pagina non ha uno schermo suo, si aprono sotto la riga toccata.
  const foglio = $('foglio'), lungo = !foglio.showModal || innerHeight > screen.height + 120;
  const riempi = chiave => {
    const f = fogli[chiave];
    foglio.dataset.chiave = chiave; $('foglio-sopra').textContent = f.sopra; $('foglio-titolo').textContent = f.titolo; $('foglio-corpo').innerHTML = f.corpo;
  };
  const apri = (chiave, da, fermo = false) => {  // fermo: si rimette com'era dopo un aggiornamento, senza spostare la pagina
    const f = fogli[chiave];
    if (!f) return;
    if (!lungo) {
      riempi(chiave);
      foglio.showModal(); foglio.scrollTop = 0;
      return;
    }
    const vecchio = document.querySelector('.sotto'), stesso = vecchio?.dataset.chiave === chiave;
    vecchio?.remove();
    if (stesso && !fermo) return;
    da.closest('.panel').insertAdjacentHTML('afterend', `<div class="sotto" data-chiave="${chiave}"><div class="sheet-h sheet-line"><div><span class="eyebrow">${sicuro(f.sopra)}</span>` +
      `<h2>${sicuro(f.titolo)}</h2></div><button type="button" data-chiudi aria-label="Close">×</button></div><div class="sheet">${f.corpo}</div></div>`);
    if (!fermo) document.querySelector('.sotto').scrollIntoView({block: 'start'});
  };
  const liscio = () => matchMedia('(prefers-reduced-motion:reduce)').matches ? 'auto' : 'smooth';
  document.addEventListener('click', async e => {
    const b = e.target.closest('[data-foglio],[data-chiudi],[data-copia],[data-lista],[data-posta],a[href^="#"]');
    if (e.target === foglio && e.clientY < foglio.getBoundingClientRect().top || e.target.closest('#chiudi')) return foglio.close();
    if (!b) return;
    if (b.dataset.foglio) return apri(b.dataset.foglio, b);
    if ('chiudi' in b.dataset) return b.closest('.sotto').remove();
    if (b.dataset.lista) {  // una lista per Discord, una parte per volta se non ci sta in un messaggio
      const parti = messaggi(b.dataset.lista), k = Number(b.dataset.parte) % parti.length, scritta = b.querySelector('span');
      const fatto = await negliAppunti(parti[k]), poi = fatto ? (k + 1) % parti.length : k;
      b.dataset.parte = poi; b.classList.toggle('fatto', fatto);
      b.setAttribute('aria-label', fatto ? 'Copied' : 'Copy the list');
      if (!fatto) scritta.textContent = 'Cannot copy here';
      setTimeout(() => { b.classList.remove('fatto'); b.setAttribute('aria-label', 'Copy the list'); scritta.textContent = etichetta(poi, parti.length); }, 1600);
      return;
    }
    if (b.dataset.copia) {  // il messaggio per Ratiba
      const t = $(b.dataset.copia);
      const manca = t.value.includes(SEGNAPOSTO);
      try { await navigator.clipboard.writeText(t.value); b.textContent = manca ? 'Copied, but without the email: add it yourself' : 'Copied'; setTimeout(() => b.textContent = 'Copy the message', manca ? 6000 : 2500); }
      catch { t.closest('details').open = true; t.focus(); t.select(); b.textContent = 'Press and hold the text, then copy'; }
      return;
    }
    if (b.dataset.posta) {  // l'email dell'account: resta in questo telefono
      const campo = document.getElementById('posta'), scritta = (campo?.value ?? '').trim();
      if (b.dataset.posta === 'salva' && !/^\S+@\S+\.\S+$/.test(scritta)) return campo?.focus();
      try { b.dataset.posta === 'salva' ? localStorage.setItem('atlas-email', scritta) : localStorage.removeItem('atlas-email'); } catch {}
      return ridisegna();
    }
    e.preventDefault();  // un salto dentro la pagina
    document.querySelector(b.getAttribute('href'))?.scrollIntoView({behavior: liscio(), block: 'start'});
  });

  // La parte che stai leggendo si accende in alto.
  const salti = [...document.querySelectorAll('#nav a')];
  let scelto = -1;  // il salto appena toccato: in fondo alla pagina le ultime parti sono corte e non arrivano tutte in cima
  const dove = () => {
    let i = 0;
    salti.forEach((a, k) => { if (document.querySelector(a.hash)?.getBoundingClientRect().top <= 76) i = k; });
    if (innerHeight + scrollY >= document.documentElement.scrollHeight - 3) i = scelto >= 0 ? scelto : salti.length - 1;
    salti.forEach((a, k) => k === i ? a.setAttribute('aria-current', 'location') : a.removeAttribute('aria-current'));
  };
  for (const gesto of ['touchmove', 'wheel']) addEventListener(gesto, () => { scelto = -1; }, {passive: true});
  $('nav').addEventListener('click', e => { scelto = salti.indexOf(e.target.closest('a')); dove(); });
  addEventListener('scroll', dove, {passive: true}); addEventListener('resize', dove); dove();

  // Ridisegna la pagina lasciandoti dove eri: restano aperti i riquadri e il dettaglio che stavi leggendo, che prende
  // i dati nuovi (un ordine corretto non resta quello di prima), e resta il punto a cui eri arrivato.
  function ridisegna(nuovi) {
    // Il nome del riquadro senza il conto accanto, preceduto da quelli che lo contengono: se il conto cambia resta aperto, e due
    // riquadri con lo stesso nome in due categorie non si confondono.
    const nome = x => { const nomi = []; for (let d = x.parentElement; d; d = d.parentElement.closest('details')) { const s = d.querySelector(':scope > summary'); nomi.unshift((s.querySelector('h3, span') ?? s).textContent); }
      return (x.closest('section')?.id ?? '') + ' › ' + nomi.join(' › '); };
    const aperti = el => [...(el?.querySelectorAll('details[open] > summary') ?? [])].map(nome);
    const riapri = (el, quali) => { for (const x of el?.querySelectorAll('details > summary') ?? []) if (quali.includes(nome(x))) x.parentElement.open = true; };
    const sotto = document.querySelector('.sotto'), nel = foglio.open ? foglio.dataset.chiave : '', inline = sotto?.dataset.chiave;
    const fuori = aperti($('contenuto')), dentro = aperti(nel ? $('foglio-corpo') : sotto), y = scrollY, su = foglio.scrollTop;
    const prima = D, pulisci = () => { for (const x of [fogli, liste]) for (const k of Object.keys(x)) delete x[k]; };
    if (nuovi) D = nuovi;
    pulisci();
    let riuscito = true;
    try { disegna(); }
    catch (errore) {  // i dati nuovi non si riescono a disegnare: si resta all'ultimo resoconto buono, e lo si dice
      console.error(errore); riuscito = false; vecchi = true; D = prima; pulisci(); disegna();
    }
    dico();
    riapri($('contenuto'), fuori);
    if (nel) { if (fogli[nel]) { riempi(nel); riapri($('foglio-corpo'), dentro); foglio.scrollTop = su; } else foglio.close(); }
    const da = inline && fogli[inline] && document.querySelector(`[data-foglio="${inline}"]`);
    if (da) { apri(inline, da, true); riapri(document.querySelector('.sotto'), dentro); }
    scrollTo(0, y); dove();
    return riuscito;
  }

  // Se il giro ha scritto dati nuovi mentre la pagina era aperta, si ridisegna da sola: quando torni sulla pagina
  // e, passata l'ora del giro, ogni due minuti.
  if ($('dati')) return;  // file unico di prova: i dati sono dentro la pagina
  let ultima = Date.now();
  const fresca = async () => {
    if (document.hidden || Date.now() - ultima < 5e4) return;
    ultima = Date.now();
    try {
      const nuovi = await leggi(), prima = vecchi;
      if (!nuovi && altraForma) return location.reload();
      if (!nuovi) { vecchi = true; return dico(); }  // arrivati monchi: resta in pagina l'ultimo resoconto buono, e lo si dice
      vecchi = false;
      if (JSON.stringify(nuovi) === JSON.stringify(D)) return prima && dico();
      if (ridisegna(nuovi)) serba(nuovi);  // da parte va solo un resoconto che si è disegnato bene
    } catch {}  // rete assente: resta ciò che c'è, si riprova dopo
  };
  document.addEventListener('visibilitychange', fresca);
  setInterval(() => { if (Date.now() >= new Date(D.prossimo.giro)) fresca(); }, 12e4);

  // Installata come app: sw.js tiene da parte l'ultimo resoconto, per quando non c'è rete. Quello della cartella
  // sopra tiene da parte la pagina del collegamento corto, che rimanda qui.
  navigator.serviceWorker?.register('sw.js').catch(() => {});
  navigator.serviceWorker?.register('../sw.js').catch(() => {});
  addEventListener('online', () => { dico(); ultima = 0; fresca(); }); addEventListener('offline', dico);
}

// --- si parte: i dati stanno dentro la pagina (file unico di prova) oppure accanto, in dati.json ---

// Dati buoni: sono interi (vedi sotto), e soprattutto si lasciano disegnare. L'ultimo resoconto che si è
// disegnato bene resta da parte in questo telefono, e si mostra quando quello nuovo non arriva, arriva monco o non si
// riesce a disegnare: è la pagina stessa a dire se i dati vanno bene, non un elenco di voci da tenere allineato.
// Un resoconto intero: ha tutte le sue parti, le persone sono gli undici, fra i turni risolti c'è quello che il
// resoconto dà per ultimo, e ogni turno risolto ha un esito per ciascuno degli undici e per nessun altro. Uno monco
// non prende il posto dell'ultimo buono. Queste righe stanno uguali, parola per parola, in pagina.js e in sw.js,
// e gli undici sono quelli di strumenti/pagina.py: lo controlla test_pagina.py.
const UNDICI = ['Vera', 'Nyx', 'Iris', 'Julia', 'Varrik', 'Aeryth', 'Drogath', 'Nymeris', 'Gromm', 'Baldrik', 'Durin'];
const intero = d => {
  const liste = ['persone', 'turni', 'attese', 'tocca', 'scala', 'coda'], undici = nomi => nomi.length === UNDICI.length && UNDICI.every(n => nomi.includes(n));
  if (!(d && d.turno && d.turno.id && d.prossimo && d.prossimo.id && liste.every(k => Array.isArray(d[k])))) return false;
  if (!(d.macchine && Array.isArray(d.macchine.voci) && d.ratiba && Array.isArray(d.ratiba.messaggi))) return false;
  return undici(d.persone.map(p => p && p.nome)) && d.turni.some(t => t && !t.arriva && t.id === d.turno.id) &&
    d.turni.every(t => t && t.id && Array.isArray(t.esiti) && (t.arriva || undici(t.esiti.map(e => e && e.chi))));
};
// La forma dei dati ha un numero, FORMA in strumenti/pagina.py. Se i dati ne hanno un altro è cambiata la pagina: una rimasta aperta
// si ricarica, invece di disegnarli a metà.
const FORMA = 2;
let altraForma = false;
function buoni(d) { return intero(d) && d.forma === FORMA; }
// I dati di adesso; null quando arrivano ma non sono un resoconto intero. Senza rete l'errore sale a chi chiama.
async function leggi() {
  const r = await fetch('dati.json', {cache: 'no-cache'});
  try { const d = await r.json(); altraForma = d.forma !== FORMA; return buoni(d) ? d : null; } catch { return null; }
}
function serba(d) { try { localStorage.setItem(`atlas-dati-${FORMA}`, JSON.stringify(d)); localStorage.removeItem('atlas-dati'); } catch {} }
function serbati() { try { const d = JSON.parse(localStorage.getItem(`atlas-dati-${FORMA}`)); return buoni(d) ? d : null; } catch { return null; } }

function mostra(dati) {  // vero se quei dati si disegnano
  try { D = dati; disegna(); return true; } catch (errore) { console.error(errore); return false; }
}

try {
  const dentro = JSON.parse($('dati')?.textContent ?? 'null');
  let nuovi = dentro;
  if (!nuovi) try { nuovi = await leggi(); } catch (errore) { console.error(errore); }
  if (nuovi && mostra(nuovi)) { if (!dentro) serba(nuovi); }
  else {
    vecchi = true;
    const ultimi = serbati();
    if (!ultimi || !mostra(ultimi)) throw new Error('no report to show');
  }
  avvia();
} catch (errore) {
  $('tra').textContent = 'data not read';
  $('avviso').textContent = 'Cannot read the data. Try again in a while, or write “pagina” in the chat.';
  $('avviso').hidden = false;
  console.error(errore);
}
