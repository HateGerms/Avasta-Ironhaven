{
const $ = i => document.getElementById(i);

// A che punto è la giornata: si ricalcola da sola finché la pagina è aperta.
const s = $('stato'), T = new Date(s.dataset.turno), G = new Date(s.dataset.giro), {nome, oragiro, orafine} = s.dataset;
const dico = () => {
  const n = Date.now(), min = Math.ceil((T - n) / 6e4), h = Math.floor(min / 60), r = min % 60;
  let testo;
  if (n < T) testo = 'fra ' + [h ? h + (h > 1 ? ' ore' : ' ora') : '', r || !h ? r + (r === 1 ? ' minuto' : ' minuti') : ''].filter(Boolean).join(' e ');
  else if (n < G) testo = 'in calcolo sul sito, il giro parte alle ' + oragiro;
  else if (n - G < 40 * 6e4) testo = 'risolto: il giro delle ' + oragiro + ' aggiorna la pagina entro le ' + orafine;
  else testo = 'il giro delle ' + oragiro + ' non ha aggiornato la pagina. Se manca anche il suo messaggio, scrivi «giro» in chat';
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
const scelta = $('persona'), targhe = [...document.querySelectorAll('.gente button')], cose = JSON.parse($('cose').textContent);
const mostra = (n, vai) => {
  scelta.value = n;
  $('tutti').hidden = n !== '';
  document.querySelectorAll('.scheda').forEach(x => x.hidden = x.id !== 'scheda-' + n);
  targhe.forEach(x => x.setAttribute('aria-pressed', x.dataset.chi === n));
  const zaino = n && document.querySelector('#scheda-' + n + ' .zaino');
  if (zaino && !zaino.childElementCount) for (const [chi, voce] of cose) if (chi === n) { const li = document.createElement('li'); li.textContent = voce; zaino.append(li); }
  if (vai) $('guida').scrollIntoView({behavior: matchMedia('(prefers-reduced-motion:reduce)').matches ? 'auto' : 'smooth', block: 'start'});
};
scelta.onchange = () => mostra(scelta.value);
targhe.forEach(x => x.onclick = () => mostra(x.dataset.chi, true));
const passo = d => { const o = scelta.options; mostra(o[(scelta.selectedIndex + d + o.length) % o.length].value); };
$('prima').onclick = () => passo(-1); $('dopo').onclick = () => passo(1);
document.querySelectorAll('.torna').forEach(x => x.onclick = () => mostra('', true));
if (scelta.value) mostra(scelta.value);

// Messaggi da copiare.
document.querySelectorAll('[data-copia]').forEach(b => b.onclick = async () => {
  const t = $(b.dataset.copia);
  try { await navigator.clipboard.writeText(t.value); b.textContent = 'Copiato'; setTimeout(() => b.textContent = 'Copia il messaggio', 2500); }
  catch { t.closest('details').open = true; t.focus(); t.select(); b.textContent = 'Tieni premuto sul testo e copia'; }
});

// Dove sta una cosa: zaini e magazzino insieme.
const campo = $('cerca'), lista = $('trovati'), conto = $('conto');
const cerca = () => {
  const parole = campo.value.toLowerCase().split(/\s+/).filter(Boolean);
  lista.textContent = '';
  if (!parole.length) { conto.textContent = ''; return; }
  const trovati = cose.filter(z => parole.every(p => z[1].toLowerCase().includes(p)));
  conto.textContent = trovati.length ? trovati.length + (trovati.length === 1 ? ' voce' : ' voci') : 'Niente con queste parole. Negli zaini i nomi sono in inglese, per esempio light stone.';
  for (const [chi, voce] of trovati.slice(0, 60)) {
    const li = document.createElement('li'), n = document.createElement('span');
    n.className = 'nome'; n.textContent = chi; li.append(n, ' ' + voce); lista.append(li);
  }
};
campo.addEventListener('input', cerca); cerca();
}
