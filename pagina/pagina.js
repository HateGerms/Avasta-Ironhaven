// Atlas oggi, il resoconto. La pagina è fissa: tutto ciò che cambia a ogni turno sta in dati.json, scritto da
// strumenti/pagina.py. Qui i dati si dispongono soltanto. Nei testi di dati.json vale il **grassetto**.

const $ = i => document.getElementById(i);
const sicuro = s => String(s ?? '').replace(/[&<>"]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]));
const ricco = s => sicuro(s).replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>').replace(/`([^`]+)`/g, '<code>$1</code>');
const oro = s => `<span class="oro">${s}</span>`;
const tanti = (n, uno, molti) => `${n} ${n === 1 ? uno : molti}`;
const voce = (davanti, sommario, dentro, classe = '') =>
  `<details class="voce ${classe}"><summary>${davanti ? `<b>${davanti}</b>` : ''}<span>${sommario}</span></summary><div>${dentro}</div></details>`;

let D;  // i dati del turno

// --- i turni: com'è andata, e che cosa arriva ---

function esito(r) {
  const bollo = r.segno === 'ok' ? '' : `<span class="bollo">${sicuro(r.parola)}</span> `;
  return voce(`<span class="segno ${r.segno}"></span><span class="solo-voce">${sicuro(r.parola)}</span>`,
    `<span class="nome">${sicuro(r.chi)}</span> ${bollo}${sicuro(r.chiesto)}${r.numeri ? `<span class="numeri">${sicuro(r.numeri)}</span>` : ''}`,
    `<p>${ricco(r.racconto)}</p>`, r.segno);
}

function pannello(t) {
  if (t.arriva) {
    const attese = t.id === D.prossimo.id ? D.attese.filter(a => a.prossimo) : [];
    return `<div class="rapporto"><p class="giorno">In arrivo, ${sicuro(t.giorno)}</p><h3>${oro(sicuro(t.nome))}</h3><p class="conto">Si calcola alle ${t.ora}:00.</p>` +
      (attese.length ? `<h4>Ci aspettiamo</h4><ul class="righe">${attese.map(a => `<li><strong>${ricco(a.titolo)}:</strong> ${sicuro(a.corto)}</li>`).join('')}</ul>` +
        '<button type="button" class="altre" data-va="attese">Tutte le attese</button>' : '') +
      '<h4>Gli ordini</h4>' + D.persone.map((p, k) => {
        const o = p.ordini.find(x => x.turno === t.id);
        return o ? voce(k + 1, `<span class="nome">${sicuro(p.nome)}</span> ${sicuro(o.it)}`, `<p lang="en">${sicuro(o.en)}</p>`) : '';
      }).join('') + '<p class="nota">Per cambiarne uno dimmi il numero.</p></div>';
  }
  const n = q => t.esiti.filter(r => r.segno === q).length;
  const conto = [`${tanti(n('ok'), 'riuscito', 'riusciti')} su ${t.esiti.length}`, n('parte') ? `${n('parte')} in parte` : '',
    n('no') ? tanti(n('no'), 'non riuscito', 'non riusciti') : ''].filter(Boolean).join(', ');
  const storti = t.esiti.filter(r => r.segno !== 'ok'), peso = {no: 0, parte: 1, ok: 2};
  return `<div class="rapporto"><p class="giorno">${sicuro(t.giorno)}</p><h3>${oro(sicuro(t.nome))}</h3><p class="conto">${conto}.</p>` +
    `<div class="punti" role="img" aria-label="${conto}">${t.esiti.map(r => `<span class="segno ${r.segno}"></span>`).join('')}</div>` +
    (storti.length ? `<div class="sapere"><h4>Da sapere</h4><ul>${storti.map(r =>
      `<li class="${r.segno}"><span class="nome">${sicuro(r.chi)}</span> <span class="bollo">${sicuro(r.parola)}</span>${ricco(r.nota)}</li>`).join('')}</ul></div>` : '') +
    '<h4>Uno per uno</h4>' + [...t.esiti].sort((a, b) => peso[a.segno] - peso[b.segno]).map(esito).join('') + '</div>';
}

// --- le attese, per scadenza ---

function attese() {
  const gruppi = {};
  for (const a of D.attese) (gruppi[a.entro] ??= []).push(a);
  const pezzo = (etichetta, testo) => testo ? `<span class="etichetta">${etichetta}</span><p>${ricco(testo)}</p>` : '';
  return Object.entries(gruppi).map(([entro, v]) => `<h4>${sicuro(entro)}</h4>` + v.map(a =>
    voce('', `<span class="titolo">${ricco(a.titolo)}</span><span>${sicuro(a.corto)}</span>`,
      `<p>${ricco(a.ora)}</p>` + pezzo('Finora', a.finora) + pezzo('Da dove nasce', a.origine) + pezzo('Chi e dove', a.chi), 'largo attesa')).join('')).join('');
}

// --- la scala tecnologica ---

function meta(p) {
  const per = k => p.pezzi.filter(x => x.segno === k), fatti = per('fatto');
  const lingotti = ['fatto', 'adesso', 'manca', 'fermo'].flatMap(per).map(x => `<i class="${x.segno}"></i>`).join('');
  const passo = (x, senza) => `<li class="${x.segno}">` + voce('',
    `<span class="quando">${sicuro(x.quando || senza)}</span><span class="passo">${ricco(x.nome)}</span>${sicuro(x.corto)}`, `<p>${ricco(x.testo)}</p>`, 'largo') + '</li>';
  const gradini = (fatti.length ? '<li class="fatto">' + voce('', `<span class="passo">${tanti(fatti.length, 'passo fatto', 'passi fatti')}</span>`,
    `<ul class="fatti">${fatti.map(x => `<li><span>${ricco(x.nome)}</span><i>${sicuro(x.quando)}</i></li>`).join('')}</ul>`, 'largo') + '</li>' : '') +
    per('adesso').map(x => passo(x, 'in corso')).join('') + per('manca').map(x => passo(x, 'da programmare')).join('') + per('fermo').map(x => passo(x, 'fermo')).join('');
  const conto = `${tanti(fatti.length, 'passo fatto', 'passi fatti')} su ${p.pezzi.length}`;
  return `<article class="meta"><h3>${oro(ricco(p.titolo))}</h3><p class="conto">${conto}</p>` +
    `<div class="lingotti" role="img" aria-label="${conto}, ${per('adesso').length} in corso">${lingotti}</div><ol class="gradini">${gradini}</ol></article>`;
}

function scala() {
  const di = tipo => D.scala.filter(p => p.tipo === tipo);
  const gruppo = (titolo, righe) => righe.length ? voce('', `${titolo}, ${righe.length}`,
    `<ul class="righe">${righe.map(([a, b]) => `<li><strong>${ricco(a)}:</strong> ${ricco(b)}</li>`).join('')}</ul>`, 'largo gruppo') : '';
  return di('attivo').map(meta).join('') + gruppo('Fermi', di('fermo').map(p => [p.titolo, p.nota])) +
    gruppo('In coda', D.coda.map(x => [x.titolo, x.testo])) + gruppo('Finiti', di('finito').map(p => [p.titolo, p.obiettivo || p.nota]));
}

// --- le macchine da tenere vive nel racconto ---

function macchine() {
  const v = D.macchine.voci, di = stato => v.filter(x => x.stato === stato);
  const perRatiba = {mandato: 'Segnalata a Ratiba, aspetto la risposta.', risolto: 'Segnalata a Ratiba, risolta.'};
  const riga = x => `<li class="${x.stato}"><b>${sicuro(x.nome)}</b>` + (x.stato === 'assente'
    ? `<i>non trovata</i><em>${sicuro(x.dettaglio)}. ${perRatiba[x.ratiba] ?? '<button type="button" class="verso" data-va="ratiba">Da segnalare a Ratiba</button>'}</em>`
    : `<i>${sicuro(x.dettaglio)}</i>`) + '</li>';
  const blocco = ([stato, titolo]) => di(stato).length ? `<h4>${titolo}</h4><ul class="macchine">${di(stato).map(riga).join('')}</ul>` : '';
  return [['assente', 'Non trovate'], ['scaduta', 'Da far nominare, in casa'], ['domani', 'Scadono domani'], ['fuori', 'Da far nominare, fuori dalle mura']].map(blocco).join('') +
    voce('', `Le altre ${di('viva').length}, a posto`, `<ul class="macchine">${di('viva').map(riga).join('')}</ul>`, 'largo gruppo');
}

// --- per Ratiba ---

function posta() {
  const r = D.ratiba;
  let h = '';
  if (r.messaggi.length) {
    h += '<h4>Da mandare</h4>' + r.domande.map(x => `<p class="domanda">${ricco(x)}</p>`).join('');
    r.messaggi.forEach((m, k) => {
      h += `<button type="button" class="copia" data-copia="messaggio${k + 1}">Copia il messaggio</button>` +
        voce('', 'Leggi il messaggio', `<textarea id="messaggio${k + 1}" readonly lang="en" aria-label="Messaggio per Ratiba">${sicuro(m)}</textarea>`, 'largo');
    });
  }
  for (const [chiave, titolo, segno] of [['mandati', 'Mandati, aspetto la risposta', 'mandato'], ['aperti', 'Ancora aperti', 'manca'], ['risolti', 'Risolti', 'fatto']])
    if (r[chiave].length) h += `<h4>${titolo}</h4><ul class="casi">${r[chiave].map(n => `<li class="${segno}">${ricco(n)}</li>`).join('')}</ul>`;
  return h || '<p>Niente da segnalare.</p>';
}

function disegna() {
  $('turno').textContent = D.prossimo.nome;
  const feriti = D.persone.filter(p => p.salute && p.salute !== 'Healthy').map(p => `${p.nome}, ${p.salute}`);
  $('salute').textContent = (feriti.length ? `Da curare: ${feriti.join('; ')}` : 'Tutti e undici in salute') + ` dopo ${D.turno.con_articolo}.`;
  const nm = D.ratiba.messaggi.length;
  $('avvisi').innerHTML = nm ? `<button type="button" data-va="ratiba">${nm === 1 ? 'Un messaggio' : `${nm} messaggi`} per Ratiba</button>` : '';
  $('avvisi').hidden = !nm;
  $('decisioni').innerHTML = D.tocca.map(x => `<li>${ricco(x)}</li>`).join('');
  $('tocca').hidden = !D.tocca.length;

  const scelto = D.turni.some(t => t.id === D.turno.id) ? D.turno.id : D.turni[0].id;  // si apre sull'ultimo turno risolto
  $('lista-turni').innerHTML = D.turni.map(t => {
    const ora = t.id.slice(-2), qui = t.id === scelto;
    const sotto = t.arriva ? 'in arrivo' : `${t.esiti.filter(r => r.segno === 'ok').length} su ${t.esiti.length}`;
    return `<button type="button" role="tab" id="t${ora}" aria-controls="p${ora}" aria-selected="${qui}"${qui ? '' : ' tabindex="-1"'} class="${t.arriva ? 'arriva' : ''}">` +
      `<b>${t.ora}</b><span>${sicuro(t.nome)}</span><i>${sotto}</i></button>`;
  }).join('');
  $('pannelli').innerHTML = D.turni.map(t =>
    `<div role="tabpanel" id="p${t.id.slice(-2)}" aria-labelledby="t${t.id.slice(-2)}"${t.id === scelto ? '' : ' hidden'}>${pannello(t)}</div>`).join('');

  $('elenco-attese').innerHTML = attese();
  $('mete').innerHTML = scala();
  $('vive').textContent = `${D.macchine.vive} su ${D.macchine.tutte} nominate negli ultimi cinque giorni.`;
  $('elenco-macchine').innerHTML = macchine();
  $('posta').innerHTML = posta();
  const ultimo = D.turni.find(t => t.id === D.turno.id);
  $('piede').textContent = `Resoconto dopo ${D.turno.con_articolo}${ultimo ? ` del ${ultimo.giorno}` : ''}. Si aggiorna a ogni giro.`;
}

// --- i tocchi ---

function avvia(prima = {}) {
  // Ciò che stavi guardando torna com'era quando il giro aggiorna la pagina.
  const parti = [...document.querySelectorAll('.sezioni button')], corpo = document.documentElement.dataset;
  const stato = {sezione: parti.some(b => b.dataset.va === prima.sezione) ? prima.sezione : 'turni',
    forma: ['schede', 'colonna'].includes(prima.forma) ? prima.forma : corpo.forma, aspetto: ['notte', 'pergamena'].includes(prima.aspetto) ? prima.aspetto : corpo.aspetto};
  self.claude?.hot?.snapshot?.(() => stato);

  // A che punto è la giornata: si ricalcola da sola finché la pagina è aperta.
  const T = new Date(D.prossimo.quando), G = new Date(D.prossimo.giro);
  const ora = d => new Intl.DateTimeFormat('it-IT', {hour: '2-digit', minute: '2-digit', hourCycle: 'h23', timeZone: 'Europe/Dublin'}).format(d);
  const oragiro = ora(G), orafine = ora(new Date(+G + 40 * 6e4));
  const dico = () => {
    const n = Date.now(), min = Math.ceil((T - n) / 6e4), h = Math.floor(min / 60), r = min % 60;
    let testo;
    if (n < T) testo = 'fra ' + [h ? h + (h > 1 ? ' ore' : ' ora') : '', r || !h ? r + (r === 1 ? ' minuto' : ' minuti') : ''].filter(Boolean).join(' e ');
    else if (n < G) testo = `in calcolo sul sito, il giro parte alle ${oragiro}`;
    else if (n - G < 40 * 6e4) testo = `risolto: il giro delle ${oragiro} aggiorna la pagina entro le ${orafine}`;
    else testo = `risolto, ma il giro delle ${oragiro} non ha aggiornato la pagina. Se manca anche il suo messaggio, scrivi «giro» in chat`;
    $('tra').textContent = testo;
  };
  dico(); setInterval(dico, 3e4);

  // Le parti del resoconto: a schede se ne vede una alla volta, in colonna ci si salta.
  const va = (id, scorri) => {
    const parte = parti.find(b => b.dataset.va === id);
    if (parte) {
      stato.sezione = id;
      parti.forEach(b => b.setAttribute('aria-current', b === parte));
      document.querySelectorAll('main > section').forEach(s => s.classList.toggle('qui', s.id === id));
    }
    if (!scorri) return;
    const dove = corpo.forma === 'schede' && parte ? $('sezioni') : $(id), liscio = matchMedia('(prefers-reduced-motion:reduce)').matches ? 'auto' : 'smooth';
    if (dove !== $('sezioni') || $('sezioni').getBoundingClientRect().top <= 0) dove.scrollIntoView({behavior: liscio, block: 'start'});
  };
  document.addEventListener('click', e => { const b = e.target.closest('[data-va]'); if (b) va(b.dataset.va, true); });
  va(stato.sezione);

  // I sei turni.
  const tasti = [...document.querySelectorAll('[role=tab]')];
  const apri = t => tasti.forEach(x => { const q = x === t; x.setAttribute('aria-selected', q); x.tabIndex = q ? 0 : -1; $(x.getAttribute('aria-controls')).hidden = !q; });
  tasti.forEach((t, i) => {
    t.onclick = () => apri(t);
    t.onkeydown = e => { const d = {ArrowRight: 1, ArrowLeft: -1}[e.key]; if (d) { e.preventDefault(); const x = tasti[(i + d + tasti.length) % tasti.length]; apri(x); x.focus(); } };
  });

  // Messaggi da copiare.
  document.querySelectorAll('[data-copia]').forEach(b => b.onclick = async () => {
    const t = $(b.dataset.copia);
    try { await navigator.clipboard.writeText(t.value); b.textContent = 'Copiato'; setTimeout(() => b.textContent = 'Copia il messaggio', 2500); }
    catch { t.closest('details').open = true; t.focus(); t.select(); b.textContent = 'Tieni premuto sul testo e copia'; }
  });

  // Solo per la prova: forma e aspetto a scelta.
  const scelte = [...document.querySelectorAll('.prova button')];
  const vesti = () => {
    corpo.forma = stato.forma; corpo.aspetto = stato.aspetto;
    scelte.forEach(b => b.setAttribute('aria-pressed', b.dataset.forma === stato.forma || b.dataset.aspetto === stato.aspetto));
  };
  scelte.forEach(b => b.onclick = () => { Object.assign(stato, b.dataset); vesti(); });
  vesti();
}

// --- si parte: i dati stanno dentro la pagina (file unico di prova) oppure accanto, in dati.json ---

try {
  D = JSON.parse($('dati')?.textContent ?? 'null') ?? await (await fetch('dati.json', {cache: 'no-cache'})).json();
  disegna();
  const caldo = self.claude?.hot;
  caldo?.ready ? caldo.ready(avvia) : avvia(caldo?.data ?? {});
} catch (errore) {
  $('tra').textContent = 'Non riesco a leggere i dati. Riprova fra poco, o scrivi «pagina» in chat.';
  console.error(errore);
}
