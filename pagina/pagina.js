// Ironhaven oggi. La pagina è fissa: tutto ciò che cambia a ogni turno sta in dati.json, scritto da strumenti/pagina.py.
// Qui i dati si dispongono soltanto. Nei testi di dati.json vale il **grassetto**; tutto il resto è testo semplice.

const $ = i => document.getElementById(i);
const sicuro = s => String(s ?? '').replace(/[&<>"]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]));
const ricco = s => sicuro(s).replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>').replace(/`([^`]+)`/g, '<code>$1</code>');
const oro = s => `<span class="oro">${s}</span>`;
const arte = n => self.ARTE?.[n] ?? `arte/${n}.webp`;
const voce = (davanti, sommario, dentro, classe = '') =>
  `<details class="voce ${classe}"><summary>${davanti ? `<b>${davanti}</b>` : ''}<span>${sommario}</span></summary><div>${dentro}</div></details>`;
const quadro = (classe, scena, corpo) =>
  `<article class="quadro ${classe}"><img class="scena" src="${arte(scena)}" alt="" width="720" height="343" loading="lazy"><div class="corpo">${corpo}</div></article>`;

let D;  // i dati del turno

// --- i pezzi della pagina ---

function esito(r, testa) {
  const bollo = r.segno === 'ok' ? '' : `<span class="bollo">${sicuro(r.parola)}</span> `;
  return voce(`<span class="segno ${r.segno}"></span><span class="solo-voce">${sicuro(r.parola)}</span>`,
    `${testa} ${bollo}${sicuro(r.corto)}`, `<p>${ricco(r.racconto)}</p>`, r.segno);
}

function pannello(t) {
  if (t.arriva)
    return `<h2>${oro('Ordini')}</h2><p class="sotto">${sicuro(t.nome)}. Per cambiarne uno dimmi il numero.</p>` + D.persone.map((p, k) => {
      const o = p.ordini.find(x => x.turno === t.id);
      return o ? voce(k + 1, `<span class="nome">${sicuro(p.nome)}</span> ${sicuro(o.it)}`, `<p lang="en">${sicuro(o.en)}</p>`) : '';
    }).join('');
  const parole = [['riuscito', 'riusciti'], ['in parte', 'in parte'], ['non riuscito', 'non riusciti']].map(([uno, tanti]) => {
    const n = t.esiti.filter(r => r.parola === uno).length;
    return n ? `${n} ${n === 1 ? uno : tanti}` : '';
  }).filter(Boolean);
  const peso = {no: 0, parte: 1, ok: 2};
  return `<h2>${oro(sicuro(t.nome))}</h2><p class="sotto">${sicuro(t.giorno)}: ${parole.join(', ')}.</p>` +
    [...t.esiti].sort((a, b) => peso[a.segno] - peso[b.segno]).map(r => esito(r, `<span class="nome">${sicuro(r.chi)}</span>`)).join('');
}

function scheda(p, k) {
  const posto = D.luoghi[p.luogo]?.nome ?? (p.posto || 'Posto non letto');
  let h = `<div class="capo"><span>${sicuro(posto)}</span><span>${k} di ${D.persone.length}</span></div><h3>${oro(sicuro(p.nome))}</h3>`;
  for (const o of p.ordini) {
    const t = D.turni.find(x => x.id === o.turno);
    h += `<h4>${sicuro(t.nome)}, alle ${t.ora}:00</h4><p class="ordine">${sicuro(o.it)}</p>` + voce('', 'Il testo inglese', `<p lang="en">${sicuro(o.en)}</p>`, 'largo');
  }
  const andata = D.turni.filter(t => !t.arriva).reverse()
    .flatMap(t => t.esiti.filter(r => r.chi === p.nome).map(r => esito(r, `<span class="quando">${sicuro(t.nome)}</span>`))).join('');
  if (andata) h += `<h4>Com'è andata</h4>${andata}`;
  h += voce('', `Lo zaino, ${p.zaino.length} voci`, `<ul class="dettagli zaino" lang="en">${p.zaino.map(v => `<li>${sicuro(v)}</li>`).join('')}</ul>`, 'largo');
  return `<article class="scheda" id="scheda-${sicuro(p.nome)}" hidden>${h}<button type="button" class="torna">Torna a tutti</button></article>`;
}

function targhe() {
  return Object.entries(D.luoghi).map(([k, l]) => {
    const qui = D.persone.filter(p => p.luogo === k);
    return qui.length ? `<div class="gente ${k}" style="left:${l.sinistra}%;top:${l.alto}%;width:${l.largo}%">` + qui.map(p =>
      `<button type="button" data-chi="${sicuro(p.nome)}" aria-pressed="false" aria-label="${sicuro(p.nome)}, ${sicuro(l.nome)}">${sicuro(p.nome)}</button>`).join('') + '</div>' : '';
  }).join('');
}

function posta() {
  const r = D.ratiba;
  let h = '';
  if (r.messaggi.length) {
    h += `<h3>${oro('Da mandare')}</h3>` + r.domande.map(x => `<p class="domanda">${ricco(x)}</p>`).join('');
    r.messaggi.forEach((m, k) => {
      h += `<button type="button" class="copia" data-copia="messaggio${k + 1}">Copia il messaggio</button>` +
        voce('', 'Leggi il messaggio', `<textarea id="messaggio${k + 1}" readonly lang="en" aria-label="Messaggio per Ratiba">${sicuro(m)}</textarea>`);
    });
  }
  for (const [chiave, titolo, segno] of [['mandati', 'Mandati, aspetto la risposta', 'mandato'], ['aperti', 'Ancora aperti', 'manca'], ['risolti', 'Risolti', 'fatto']])
    if (r[chiave].length) h += `<h3>${titolo}</h3><ul class="pezzi">${r[chiave].map(n => `<li class="${segno}">${ricco(n)}</li>`).join('')}</ul>`;
  return h || '<p>Niente da segnalare.</p>';
}

function obiettivo(p) {
  const per = Object.fromEntries(['fatto', 'adesso', 'manca', 'fermo'].map(k => [k, p.pezzi.filter(x => x.segno === k)]));
  const lingotti = Object.values(per).flat().map(x => `<i class="${x.segno}"></i>`).join('');
  const elenco = [['adesso', 'Si lavora adesso'], ['manca', 'Da fare'], ['fermo', 'Fermo']].filter(([k]) => per[k].length).map(([k, titolo]) =>
    `<h4 class="${k}">${titolo}</h4><ul>${per[k].map(x => `<li class="${k}">${ricco(x.nome)}</li>`).join('')}</ul>`).join('');
  const tutto = `<p>${ricco(p.obiettivo)}</p><ul class="dettagli">` + ['adesso', 'manca', 'fermo', 'fatto'].flatMap(k => per[k])
    .map(x => `<li><strong>${ricco(x.nome)}:</strong> ${ricco(x.testo)}</li>`).join('') + '</ul>';
  return quadro('meta', p.scena, `<h3>${oro(ricco(p.titolo))}</h3><p class="conto">${per.fatto.length} pezzi pronti su ${p.pezzi.length}</p>` +
    `<div class="lingotti" role="img" aria-label="${per.fatto.length} pronti, ${per.adesso.length} in lavorazione, ${per.manca.length} da fare">${lingotti}</div>` +
    `<div class="pezzi">${elenco}</div>` + voce('', 'Tutti i pezzi, uno per uno', tutto, 'largo'));
}

function disegna() {
  $('turno').innerHTML = oro(sicuro(D.prossimo.nome));
  const feriti = D.persone.filter(p => p.salute && p.salute !== 'Healthy').map(p => `${p.nome}, ${p.salute}`);
  const altrove = D.persone.filter(p => !D.luoghi[p.luogo]).map(p => `${p.nome}, ${p.posto || 'posto non letto'}`);
  $('salute').textContent = (feriti.length ? `Da curare: ${feriti.join('; ')}` : 'Tutti e undici in salute') + ` dopo ${D.turno.con_articolo}.` +
    (altrove.length ? ` Fuori dalla mappa: ${altrove.join('; ')}.` : '');
  const avvisi = [], nm = D.ratiba.messaggi.length, nd = D.tocca.length;
  if (nm) avvisi.push(`<a href="#ratiba">${nm === 1 ? 'Un messaggio' : `${nm} messaggi`} per Ratiba</a>`);
  if (nd) avvisi.push(`<a href="#tocca">${nd === 1 ? 'Una decisione tua' : `${nd} decisioni tue`}</a>`);
  $('avvisi').innerHTML = avvisi.join('');
  $('avvisi').hidden = !avvisi.length;

  $('mappa').insertAdjacentHTML('beforeend', targhe());
  $('persona').insertAdjacentHTML('beforeend', D.persone.map(p => `<option value="${sicuro(p.nome)}">${sicuro(p.nome)}</option>`).join(''));
  const scelto = (D.turni.find(t => t.arriva) ?? D.turni.at(-1)).id;
  $('turni').innerHTML = D.turni.map(t => {
    const ora = t.id.slice(-2), qui = t.id === scelto;
    const sotto = t.arriva ? 'in arrivo' : `${t.esiti.filter(r => r.segno === 'ok').length} su ${t.esiti.length}`;
    return `<button type="button" role="tab" id="t${ora}" aria-controls="p${ora}" aria-selected="${qui}"${qui ? '' : ' tabindex="-1"'} class="${t.arriva ? 'arriva' : ''}">` +
      `<b>${t.ora}</b><span>${sicuro(t.nome)}</span><i>${sotto}</i></button>`;
  }).join('');
  $('pannelli').innerHTML = D.turni.map(t =>
    `<div role="tabpanel" id="p${t.id.slice(-2)}" aria-labelledby="t${t.id.slice(-2)}"${t.id === scelto ? '' : ' hidden'}>${pannello(t)}</div>`).join('');
  $('schede').innerHTML = D.persone.map((p, k) => scheda(p, k + 1)).join('');

  $('decisioni').innerHTML = D.tocca.map(x => `<li>${ricco(x)}</li>`).join('');
  $('tocca').hidden = !nd;
  $('posta').innerHTML = posta();
  $('mete').innerHTML = D.obiettivi.map(obiettivo).join('');
  if (D.magazzino.finendo) {
    $('finendo').innerHTML = `<b>Sta finendo:</b> ${ricco(D.magazzino.finendo)}.`;
    $('finendo').hidden = false;
  }
  $('scorte').innerHTML = D.magazzino.gruppi.map(g => voce('', g.nome === 'Grezzo' ? 'Grezzo, da lavorare' : sicuro(g.nome), g.voci.map(r =>
    `<details class="voce scorta"><summary><span>${ricco(r.voce)}</span><span>${sicuro(r.poco)}</span></summary><div><p>${ricco(r.quanto)}</p><p>${ricco(r.fonte)}</p></div></details>`).join(''), 'gruppo')).join('');
  $('altro').innerHTML = D.resto.map(g => voce('', sicuro(g.titolo),
    `<ul class="dettagli">${g.righe.map(([a, b]) => `<li><strong>${ricco(a)}:</strong> ${ricco(b)}</li>`).join('')}</ul>`, 'gruppo')).join('');
}

// --- i tocchi ---

function avvia(prima = {}) {
  // Ciò che stavi guardando torna com'era quando il giro aggiorna la pagina.
  const stato = {persona: D.persone.some(p => p.nome === prima.persona) ? prima.persona : '', cerca: typeof prima.cerca === 'string' ? prima.cerca : ''};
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
    else testo = `il giro delle ${oragiro} non ha aggiornato la pagina. Se manca anche il suo messaggio, scrivi «giro» in chat`;
    $('tra').textContent = testo;
  };
  dico(); setInterval(dico, 3e4);

  // I sei turni.
  const tasti = [...document.querySelectorAll('[role=tab]')];
  const apri = t => tasti.forEach(x => { const q = x === t; x.setAttribute('aria-selected', q); x.tabIndex = q ? 0 : -1; $(x.getAttribute('aria-controls')).hidden = !q; });
  tasti.forEach((t, i) => {
    t.onclick = () => apri(t);
    t.onkeydown = e => { const d = {ArrowRight: 1, ArrowLeft: -1}[e.key]; if (d) { e.preventDefault(); const x = tasti[(i + d + tasti.length) % tasti.length]; apri(x); x.focus(); } };
  });

  // Una persona alla volta: dalla mappa, dal menu o con le frecce.
  const scelta = $('persona'), nomi = [...document.querySelectorAll('.gente button')];
  const mostra = (n, vai) => {
    scelta.value = stato.persona = n;
    $('tutti').hidden = n !== '';
    document.querySelectorAll('.scheda').forEach(x => x.hidden = x.id !== 'scheda-' + n);
    nomi.forEach(x => x.setAttribute('aria-pressed', x.dataset.chi === n));
    if (vai) $('guida').scrollIntoView({behavior: matchMedia('(prefers-reduced-motion:reduce)').matches ? 'auto' : 'smooth', block: 'start'});
  };
  scelta.onchange = () => mostra(scelta.value);
  nomi.forEach(x => x.onclick = () => mostra(x.dataset.chi, true));
  const passo = d => { const o = scelta.options; mostra(o[(scelta.selectedIndex + d + o.length) % o.length].value); };
  $('prima').onclick = () => passo(-1); $('dopo').onclick = () => passo(1);
  document.querySelectorAll('.torna').forEach(x => x.onclick = () => mostra('', true));
  if (stato.persona) mostra(stato.persona);

  // Messaggi da copiare.
  document.querySelectorAll('[data-copia]').forEach(b => b.onclick = async () => {
    const t = $(b.dataset.copia);
    try { await navigator.clipboard.writeText(t.value); b.textContent = 'Copiato'; setTimeout(() => b.textContent = 'Copia il messaggio', 2500); }
    catch { t.closest('details').open = true; t.focus(); t.select(); b.textContent = 'Tieni premuto sul testo e copia'; }
  });

  // Dove sta una cosa: zaini e magazzino insieme.
  const semplice = s => s.replace(/\*\*|`/g, '');
  const cose = [...D.persone.flatMap(p => p.zaino.map(v => [p.nome, v])),
    ...D.magazzino.gruppi.flatMap(g => g.voci.map(r => ['Magazzino', `${semplice(r.voce)}: ${semplice(r.quanto)}`]))];
  const campo = $('cerca'), lista = $('trovati'), conto = $('conto');
  const cerca = () => {
    const parole = (stato.cerca = campo.value).toLowerCase().split(/\s+/).filter(Boolean);
    lista.textContent = '';
    if (!parole.length) { conto.textContent = ''; return; }
    const trovati = cose.filter(z => parole.every(p => z[1].toLowerCase().includes(p)));
    conto.textContent = trovati.length ? trovati.length + (trovati.length === 1 ? ' voce' : ' voci') : 'Niente con queste parole. Negli zaini i nomi sono in inglese, per esempio light stone.';
    for (const [chi, v] of trovati.slice(0, 60)) {
      const li = document.createElement('li'), n = document.createElement('span');
      n.className = 'nome'; n.textContent = chi; li.append(n, ' ' + v); lista.append(li);
    }
  };
  campo.addEventListener('input', cerca);
  campo.value = stato.cerca; cerca();
}

// --- si parte: i dati stanno dentro la pagina (file unico di prova) oppure accanto, in dati.json ---

try {
  D = JSON.parse($('dati')?.textContent ?? 'null') ?? await (await fetch('dati.json', {cache: 'no-cache'})).json();
  disegna();
  const caldo = self.claude?.hot;
  caldo?.ready ? caldo.ready(avvia) : avvia(caldo?.data ?? {});
} catch (errore) {
  $('tra').textContent = 'Non riesco a leggere i dati della pagina. Riprova fra poco, o scrivi «pagina» in chat.';
  console.error(errore);
}
