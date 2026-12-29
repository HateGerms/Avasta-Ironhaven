// Atlas oggi, il resoconto. La pagina è fissa: tutto ciò che cambia a ogni turno sta in dati.json, scritto da
// strumenti/pagina.py. Qui i dati si dispongono soltanto. Nei testi di dati.json vale il **grassetto**.

const $ = id => document.getElementById(id);
const sicuro = s => String(s ?? '').replace(/[&<>"]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]));
const ricco = s => sicuro(s).replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>').replace(/`([^`]+)`/g, '$1');
const tanti = (n, uno, molti) => `${n} ${n === 1 ? uno : molti}`;
const freccia = '<i class="arrow" aria-hidden="true"></i>';
const FASI = {'02': 'Pre-dawn', '06': 'Morning', '10': 'Noon', '14': 'Afternoon', '18': 'Evening', '22': 'Midnight'};
const ora = id => `${id.slice(-2)}:00`;
const giorno = id => new Intl.DateTimeFormat('it-IT', {timeZone: 'UTC', day: 'numeric', month: 'short'}).format(new Date(`${id.slice(0, 10)}T12:00:00Z`));
const quando = id => `${giorno(id)} · ${ora(id)}`;
const pillola = (testo, tipo = '') => `<span class="pill ${tipo}">${sicuro(testo)}</span>`;
const barra = stati => `<span class="seg" aria-hidden="true">${stati.map(v => `<i class="${v}"></i>`).join('')}</span>`;
const conto = (n, N) => `<span class="val">${n}<span> / ${N}</span></span>`;
const titolo = (id, nome, nota) => `<div class="title"><h2 id="${id}-titolo">${nome}</h2><span>${sicuro(nota)}</span></div>`;
const parte = (id, dentro) => `<section id="${id}" aria-labelledby="${id}-titolo">${dentro}</section>`;
const numeri = righe => `<div class="nums">${righe.map(([n, uno, molti, classe]) => `<span class="${n ? classe : 'zero'}"><i></i><b>${n}</b> ${n === 1 ? uno : molti}</span>`).join('')}</div>`;
const altro = (nome, corpo, nota = '') =>
  `<details class="more"><summary class="sumline"><span>${sicuro(nome)}</span><span class="quiet">${sicuro(nota)}</span>${freccia}</summary><div class="foldbody">${corpo}</div></details>`;
const voce = (k, v, destra = '') => `<div class="schedule"><div class="line"><h4>${ricco(k)}</h4>${destra}</div>${v ? `<p>${ricco(v)}</p>` : ''}</div>`;

let D;             // i dati del turno
let vecchi = false; // si sta mostrando l'ultimo resoconto messo da parte, perché quello nuovo non si legge
const fogli = {};  // i dettagli che si aprono toccando: chiave -> {sopra, titolo, corpo}
const apre = (chiave, classe, dentro) => `<button type="button" class="${classe}" aria-haspopup="dialog" data-foglio="${chiave}">${dentro}</button>`;

// --- esiti: com'è andato ogni turno ---

const PAROLE = {ok: 'Riuscito', parte: 'In parte', no: 'Non riuscito'}, PESO = {no: 0, parte: 1, ok: 2};
const quanti = (esiti, segno) => esiti.filter(e => e.segno === segno).length;

function persona(e) {
  return `<article class="person"><div class="line"><h3>${sicuro(e.chi)}</h3>${pillola(PAROLE[e.segno], e.segno === 'ok' ? '' : e.segno)}</div>` +
    `<dl><dt>Richiesta</dt><dd>${ricco(e.richiesta)}</dd><dt>Esito</dt><dd class="result">${ricco(e.racconto)}` +
    `${e.numeri ? `<span class="number ${e.segno}">${sicuro(e.numeri)}</span>` : ''}</dd></dl></article>`;
}

function esiti() {
  const risolti = D.turni.filter(t => !t.arriva).reverse(), tutti = risolti.flatMap(t => t.esiti), arrivo = D.turni.filter(t => t.arriva);
  const riga = t => {
    const ok = quanti(t.esiti, 'ok'), N = t.esiti.length, storti = t.esiti.filter(e => e.segno !== 'ok');
    fogli[`t${t.id}`] = {sopra: `${quando(t.id)} · ${ok} su ${N} riusciti`, titolo: t.nome,
      corpo: [...t.esiti].sort((a, b) => PESO[a.segno] - PESO[b.segno]).map(persona).join('')};
    return apre(`t${t.id}`, `turn${t.id === D.turno.id ? ' fresh' : ''}`,
      `<span class="rowtop"><span class="clock">${t.id.slice(0, 10) === D.turno.id.slice(0, 10) ? ora(t.id) : quando(t.id)}</span><span class="phase">${sicuro(t.nome)}</span>` +
      `<span class="status" aria-label="${ok} riusciti su ${N}">${barra(t.esiti.map(e => e.segno).sort((a, b) => PESO[b] - PESO[a]))}${conto(ok, N)}</span>${freccia}</span>` +
      `<span class="brief">${storti.length ? storti.map(e => `<strong>${sicuro(e.chi)}</strong> · ${ricco(e.nota)}`).join('<br>') : N ? 'Tutti gli incarichi sono riusciti.' : 'Esiti non ancora registrati.'}</span>`);
  };
  return parte('esiti', titolo('esiti', 'Esiti dei turni', risolti.length === 1 ? "l'ultimo turno" : `gli ultimi ${risolti.length} turni`) +
    numeri([[quanti(tutti, 'ok'), 'riuscito', 'riusciti', ''], [quanti(tutti, 'parte'), 'in parte', 'in parte', 'parte'], [quanti(tutti, 'no'), 'non riuscito', 'non riusciti', 'no']]) +
    `<div class="panel">${risolti.map(riga).join('')}</div>` +
    (arrivo.length ? `<div class="pending"><span>In arrivo</span><span class="list">${arrivo.map(t => `<a href="#aspettative">${ora(t.id)} ${sicuro(t.nome)}</a>`).join('')}</span></div>` : ''));
}

// --- aspettative: che cosa arriva, che cosa viene dopo, che cosa ci aspettavamo ---

function aspettative() {
  const risolti = D.turni.filter(t => !t.arriva).reverse(), prossime = D.attese.filter(a => a.prossimo);
  const riga = (nome, testo) => testo ? `<dt>${nome}</dt><dd>${ricco(testo)}</dd>` : '';
  const previsione = t => {
    const punti = t.id === D.prossimo.id ? prossime : [], con = D.persone.map((p, k) => [k + 1, p, p.ordini.find(o => o.turno === t.id)]).filter(x => x[2]);
    fogli[`o${t.id}`] = {sopra: `${quando(t.id)} · ${tanti(con.length, 'ordine', 'ordini')}`, titolo: t.nome, corpo: con.map(([k, p, o]) =>
      `<article class="person"><h3><span>${k}</span>${sicuro(p.nome)}</h3><p>${sicuro(o.it)}</p><details><summary>Testo inglese</summary><p lang="en">${sicuro(o.en)}</p></details></article>`).join('') +
      '<p class="quiet">Per cambiarne uno dimmi il numero.</p>'};
    if (punti.length) fogli.attese = {sopra: `${quando(t.id)} · ${tanti(punti.length, 'attesa', 'attese')}`, titolo: 'Che cosa ci aspettiamo', corpo: punti.map(a =>
      `<article class="person"><h3>${ricco(a.titolo)}</h3><p>${ricco(a.ora)}</p><dl>${riga('Finora', a.finora)}${riga('Nasce da', a.origine)}${riga('Chi e dove', a.chi)}</dl></article>`).join('')};
    return `<article class="forecast" id="f${t.id}"><div class="rowtop"><span class="clock">${ora(t.id)}</span><h3 class="phase">${sicuro(t.nome)}</h3>${pillola(tanti(con.length, 'ordine', 'ordini'))}</div>` +
      (punti.length ? `<ul>${punti.slice(0, 4).map(a => `<li><b>${ricco(a.titolo)}</b> · ${sicuro(a.corto)}</li>`).join('')}</ul>` : '') +
      `<div class="acts">${punti.length ? apre('attese', 'inline-act', `${punti.length > 4 ? `Tutte e ${punti.length} le attese` : 'I dettagli'}${freccia}`) : ''}` +
      `${con.length ? apre(`o${t.id}`, 'inline-act', `Leggi gli ordini${freccia}`) : ''}</div></article>`;
  };
  const dopo = {};  // ciò che è già in calendario per i turni seguenti: attese con una scadenza e passi della scala con un turno
  for (const a of D.attese) if (!a.prossimo) (dopo[a.turno] ??= []).push([a.titolo, a.corto]);
    else if (a.turno > D.prossimo.id) (dopo[a.turno] ??= []).push([a.titolo, 'Scadenza. È già fra le attese di adesso.']);
  for (const p of D.scala.filter(p => p.tipo === 'attivo')) for (const x of p.pezzi)
    if (x.segno !== 'fatto' && x.turno > D.prossimo.id) (dopo[x.turno] ??= []).push([`${x.nome}, ${p.titolo}`, x.corto]);
  const poi = Object.keys(dopo).sort();
  return parte('aspettative', titolo('aspettative', 'Aspettative', '') + '<div class="panel">' + D.turni.filter(t => t.arriva).map(previsione).join('') +
    (poi.length ? altro('Turni successivi', poi.map(id => `<div class="schedule"><h4>${quando(id)} · ${FASI[id.slice(-2)]}</h4>` +
      dopo[id].map(([k, v]) => `<p><strong>${ricco(k)}</strong> · ${sicuro(v)}</p>`).join('') + '</div>').join(''), tanti(poi.length, 'turno', 'turni')) : '') +
    (risolti.length ? altro('Che cosa ci aspettavamo', risolti.map(t => apre(`t${t.id}`, 'past',
      `<span class="line"><b>${quando(t.id)} · ${sicuro(t.nome)}</b>${freccia}</span><span class="brief">${sicuro([...new Set(t.esiti.map(e => e.chiesto))].join(' · '))}</span>`)).join(''),
      tanti(risolti.length, 'turno', 'turni')) : '') + '</div>');
}

// --- scala tecnologica ---

function progetto(p) {
  const per = k => p.pezzi.filter(x => x.segno === k), fatti = per('fatto').length, N = p.pezzi.length;
  const sintesi = per('adesso').length ? `In corso: ${per('adesso').map(x => x.nome).join(', ')}.${per('manca').length ? ` Poi: ${per('manca')[0].nome}.` : ''}`
    : per('manca').length ? `Da fare: ${per('manca')[0].nome}.` : p.obiettivo;
  const passo = x => `<li class="step"><div class="step-head"><b>${ricco(x.nome)}</b><span class="when">${x.turno ? quando(x.turno) : {manca: 'Data da fissare', adesso: 'In corso'}[x.segno] ?? ''}</span></div>` +
    `${x.corto ? `<p>${sicuro(x.corto)}</p>` : ''}</li>`;
  const gruppi = [['adesso', 'In corso'], ['manca', 'Da fare'], ['fermo', 'In pausa'], ['fatto', 'Fatto']].filter(([k]) => per(k).length).map(([k, nome]) =>
    `<div class="step-group ${k}"><h4 class="eyebrow">${nome} · ${per(k).length}</h4><ul>${per(k).map(passo).join('')}</ul></div>`).join('');
  return `<details class="project"><summary><div class="project-title"><h3>${ricco(p.titolo)}</h3><span aria-label="${fatti} passi fatti su ${N}">${conto(fatti, N)}</span>${freccia}</div>` +
    `${barra(['fatto', 'adesso', 'manca', 'fermo'].flatMap(k => per(k).map(() => k)))}<p>${ricco(sintesi)}</p></summary><div class="steps">${gruppi}</div></details>`;
}

function scala() {
  const di = tipo => D.scala.filter(p => p.tipo === tipo), attivi = di('attivo');
  const fermi = [...di('fermo').map(p => [p.titolo, p.nota]), ...D.coda.map(x => [x.titolo, x.testo])], finiti = di('finito').map(p => [p.titolo, p.obiettivo || p.nota]);
  const elenco = (nome, righe) => righe.length ? altro(nome, righe.map(([k, v]) => voce(k, v)).join(''), String(righe.length)) : '';
  return parte('scala', titolo('scala', 'Scala tecnologica', tanti(attivi.length, 'progetto attivo', 'progetti attivi')) +
    '<div class="key"><span><i></i>Fatto</span><span class="adesso"><i></i>In corso</span><span class="manca"><i></i>Da fare</span></div>' +
    `<div class="panel">${attivi.map(progetto).join('')}${elenco('In pausa e in coda', fermi)}${elenco('Obiettivi raggiunti', finiti)}</div>`);
}

// --- scorte: quanto c'è di ogni cosa e quanto rende un turno. I numeri stanno solo qui, non nei passi della scala ---

function scorte() {
  const S = D.scorte;
  if (!S?.voci?.length) return '';  // un resoconto di prima che ci fosse questa parte
  const sotto = x => [x.per && `Per: ${x.per}`, x.fonte && `Fonte: ${x.fonte}`].filter(Boolean).join(' · ');
  const riga = (nome, quanto, nota) => `<div class="schedule"><h4>${ricco(nome)}</h4><p>${ricco(quanto)}</p>${nota ? `<p class="quiet">${sicuro(nota)}</p>` : ''}</div>`;
  const voce_ = x => riga(x.voce, x.quanto, sotto(x)), in_ordine = (righe, chiave) => [...righe].sort((a, b) => a[chiave].localeCompare(b[chiave], 'it'));
  const nuove = S.voci.filter(x => x.nuova), rese = S.rese ?? [];
  return parte('scorte', titolo('scorte', 'Scorte', tanti(S.voci.length, 'voce', 'voci')) + '<div class="panel">' +
    (S.carenze ? `<article class="forecast"><span class="eyebrow">${sicuro(S.carenze.titolo)}</span><p>${ricco(S.carenze.testo)}</p></article>` : '') +
    (nuove.length ? altro("Aggiornate all'ultimo turno", nuove.map(voce_).join(''), String(nuove.length)) : '') +
    altro('Tutte le scorte', in_ordine(S.voci, 'voce').map(voce_).join(''), String(S.voci.length)) +
    (rese.length ? altro('Quanto rende un turno', in_ordine(rese, 'lavoro').map(x => riga(x.lavoro, x.resa, x.fonte && `Fonte: ${x.fonte}`)).join(''), String(rese.length)) : '') + '</div>');
}

// --- macchine da tenere vive nel racconto ---

function macchine() {
  const M = D.macchine, di = (...stati) => M.voci.filter(x => stati.includes(x.stato));
  const perRatiba = {mandato: 'Segnalata a Ratiba, in attesa di risposta.', risolto: 'Segnalata a Ratiba e risolta.'};
  const testa = (x, pill) => `<div class="rowtop"><h3 class="phase">${sicuro(x.nome)}</h3>${pill}</div>`;
  const assente = x => `<article class="forecast">${testa(x, pillola('Non trovata', 'no'))}<p>${sicuro(x.dettaglio)}.${perRatiba[x.ratiba] ? ` ${perRatiba[x.ratiba]}` : ''}</p>` +
    (perRatiba[x.ratiba] ? '' : `<div class="acts"><a class="inline-act" href="#ratiba">Da segnalare a Ratiba${freccia}</a></div>`) + '</article>';
  const elenco = (nome, righe, tipo) => righe.length ? altro(nome, righe.map(x => voce(x.nome, '', pillola(x.dettaglio, tipo))).join(''), String(righe.length)) : '';
  return parte('macchine', titolo('macchine', 'Macchine', `${M.vive} di ${M.tutte} a posto`) +
    numeri([[M.vive, 'a posto', 'a posto', ''], [di('scaduta', 'fuori').length, 'da far nominare', 'da far nominare', 'parte'], [di('assente').length, 'non trovata', 'non trovate', 'no']]) +
    `<div class="panel">${di('assente').map(assente).join('')}${di('scaduta', 'domani').map(x => `<article class="forecast">${testa(x, pillola(x.dettaglio, 'warn'))}</article>`).join('')}` +
    `${elenco('Da far nominare, fuori dalle mura', di('fuori'), 'warn')}${elenco('A posto', di('viva'), '')}</div>`);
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
  const email = !serve ? '' : posta() ? `<p class="mail">Email dell'account: <b>${sicuro(posta())}</b>, solo su questo telefono. <button type="button" data-posta="cambia">Cambia</button></p>`
    : '<div class="mail"><label for="posta">Email dell\'account: scrivila una volta. Resta solo su questo telefono, nei file pubblici non c\'è.</label>' +
      '<div class="mailrow"><input id="posta" type="email" inputmode="email" autocomplete="email" autocapitalize="off"><button type="button" data-posta="salva">Salva</button></div></div>';
  if (n) dentro += `<article class="forecast"><span class="eyebrow">Da mandare</span>${r.domande.map(x => `<p>${ricco(x)}</p>`).join('')}${email}` +
    r.messaggi.map((m, k) => `<button type="button" class="copy" data-copia="messaggio${k + 1}">Copia il messaggio</button>`).join('') + '</article>' +
    r.messaggi.map((m, k) => altro(n > 1 ? `Leggi il messaggio ${k + 1}` : 'Leggi il messaggio',
      `<div><textarea class="msg" id="messaggio${k + 1}" readonly lang="en" aria-label="Messaggio per Ratiba">${sicuro(conPosta(m))}</textarea></div>`, 'in inglese')).join('');
  for (const [chiave, nome] of [['mandati', 'Mandati, in attesa di risposta'], ['aperti', 'Ancora aperti'], ['risolti', 'Risolti']])
    if (r[chiave].length) dentro += altro(nome, r[chiave].map(x => voce(x, '')).join(''), String(r[chiave].length));
  return parte('ratiba', titolo('ratiba', 'Per Ratiba', n ? tanti(n, 'messaggio da mandare', 'messaggi da mandare') : 'niente da mandare') +
    `<div class="panel">${dentro || '<p class="turn">Niente da segnalare.</p>'}</div>`);
}

function disegna() {
  $('prossimo').textContent = `${D.prossimo.nome} · ${ora(D.prossimo.id)}`;
  const tue = [...D.tocca.map(ricco), ...(D.ratiba.messaggi.length ? [`<a href="#ratiba">${D.ratiba.messaggi.length > 1 ? 'Messaggi' : 'Messaggio'} per Ratiba da mandare</a>`] : [])];
  $('tocca').innerHTML = `<b>Tocca a te</b><ul>${tue.map(x => `<li>${x}</li>`).join('')}</ul>`;
  $('tocca').hidden = !tue.length;
  $('contenuto').innerHTML = esiti() + aspettative() + scala() + scorte() + macchine() + ratiba();
  const feriti = D.persone.filter(p => p.salute !== 'Healthy').map(p => `${p.nome}, ${p.salute || 'salute non letta'}`);
  $('origine').textContent = `Resoconto dopo ${D.turno.con_articolo} del ${quando(D.turno.id)} · ${feriti.length ? `Da curare: ${feriti.join('; ')}` : 'Tutti in salute'}`;
}

// --- i tocchi ---

function avvia() {
  // A che punto è la giornata: si ricalcola da sola finché la pagina è aperta.
  const orologio = d => new Intl.DateTimeFormat('it-IT', {hour: '2-digit', minute: '2-digit', hourCycle: 'h23', timeZone: 'Europe/Dublin'}).format(d);
  const dico = () => {
    const T = new Date(D.prossimo.quando), G = new Date(D.prossimo.giro);
    const n = Date.now(), min = Math.ceil((T - n) / 6e4), h = Math.floor(min / 60), r = min % 60, tardi = n - G >= 40 * 6e4;
    $('tra').textContent = n < T ? `fra ${[h ? `${h} h` : '', r || !h ? `${r} min` : ''].filter(Boolean).join(' ')}`
      : n < G ? 'in calcolo sul sito' : tardi ? 'giro in ritardo' : `giro in corso fino alle ${orologio(new Date(+G + 40 * 6e4))}`;
    const senzaRete = navigator.onLine === false;
    $('avviso').textContent = senzaRete ? 'Senza rete: questo è l\'ultimo resoconto letto.'
      : vecchi ? 'I dati nuovi non si leggono: questo è l\'ultimo resoconto letto.'
      : tardi ? `Il giro delle ${orologio(G)} non ha aggiornato la pagina. Se manca anche il suo messaggio, scrivi «giro» in chat.` : '';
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
      `<h2>${sicuro(f.titolo)}</h2></div><button type="button" data-chiudi aria-label="Chiudi">×</button></div><div class="sheet">${f.corpo}</div></div>`);
    if (!fermo) document.querySelector('.sotto').scrollIntoView({block: 'start'});
  };
  const liscio = () => matchMedia('(prefers-reduced-motion:reduce)').matches ? 'auto' : 'smooth';
  document.addEventListener('click', async e => {
    const b = e.target.closest('[data-foglio],[data-chiudi],[data-copia],[data-posta],a[href^="#"]');
    if (e.target === foglio && e.clientY < foglio.getBoundingClientRect().top || e.target.closest('#chiudi')) return foglio.close();
    if (!b) return;
    if (b.dataset.foglio) return apri(b.dataset.foglio, b);
    if ('chiudi' in b.dataset) return b.closest('.sotto').remove();
    if (b.dataset.copia) {  // il messaggio per Ratiba
      const t = $(b.dataset.copia);
      const manca = t.value.includes(SEGNAPOSTO);
      try { await navigator.clipboard.writeText(t.value); b.textContent = manca ? 'Copiato, ma senza l\'email: aggiungila tu' : 'Copiato'; setTimeout(() => b.textContent = 'Copia il messaggio', manca ? 6000 : 2500); }
      catch { t.closest('details').open = true; t.focus(); t.select(); b.textContent = 'Tieni premuto sul testo e copia'; }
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
  const dove = () => {
    let i = 0;
    salti.forEach((a, k) => { if (document.querySelector(a.hash)?.getBoundingClientRect().top <= 76) i = k; });
    if (innerHeight + scrollY >= document.documentElement.scrollHeight - 3) i = salti.length - 1;
    salti.forEach((a, k) => k === i ? a.setAttribute('aria-current', 'location') : a.removeAttribute('aria-current'));
  };
  addEventListener('scroll', dove, {passive: true}); addEventListener('resize', dove); dove();

  // Ridisegna la pagina lasciandoti dove eri: restano aperti i riquadri e il dettaglio che stavi leggendo, che prende
  // i dati nuovi (un ordine corretto non resta quello di prima), e resta il punto a cui eri arrivato.
  function ridisegna(nuovi) {
    const nome = x => (x.querySelector('h3, span') ?? x).textContent;  // il nome del riquadro senza il conto accanto: se il conto cambia resta aperto
    const aperti = el => [...(el?.querySelectorAll('details[open] > summary') ?? [])].map(nome);
    const riapri = (el, quali) => { for (const x of el?.querySelectorAll('details > summary') ?? []) if (quali.includes(nome(x))) x.parentElement.open = true; };
    const sotto = document.querySelector('.sotto'), nel = foglio.open ? foglio.dataset.chiave : '', inline = sotto?.dataset.chiave;
    const fuori = aperti($('contenuto')), dentro = aperti(nel ? $('foglio-corpo') : sotto), y = scrollY, su = foglio.scrollTop;
    const prima = D, pulisci = () => { for (const k of Object.keys(fogli)) delete fogli[k]; };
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
function buoni(d) { return intero(d); }
// I dati di adesso; null quando arrivano ma non sono un resoconto intero. Senza rete l'errore sale a chi chiama.
async function leggi() {
  const r = await fetch('dati.json', {cache: 'no-cache'});
  try { const d = await r.json(); return buoni(d) ? d : null; } catch { return null; }
}
function serba(d) { try { localStorage.setItem('atlas-dati', JSON.stringify(d)); } catch {} }
function serbati() { try { const d = JSON.parse(localStorage.getItem('atlas-dati')); return buoni(d) ? d : null; } catch { return null; } }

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
    if (!ultimi || !mostra(ultimi)) throw new Error('nessun resoconto da mostrare');
  }
  avvia();
} catch (errore) {
  $('tra').textContent = 'dati non letti';
  $('avviso').textContent = 'Non riesco a leggere i dati. Riprova fra poco, o scrivi «pagina» in chat.';
  $('avviso').hidden = false;
  console.error(errore);
}
