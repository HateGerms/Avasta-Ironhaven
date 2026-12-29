// Atlas oggi come app sul telefono. Con la rete si prende sempre tutto dalla rete, come senza questo file;
// quello che arriva resta da parte, e senza rete si mostra l'ultimo resoconto letto.
// Alla prima apertura si mettono subito da parte tutti i pezzi della pagina: basta averla aperta una volta.
const DA_PARTE = 'atlas-oggi-3';
const PEZZI = ['./', 'index.html', 'pagina.css', 'pagina.js', 'dati.json', 'manifest.webmanifest', 'icona-192.png', 'icona-512.png', 'icona-piena-512.png'];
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
const buoni = async r => { try { return intero(await r.clone().json()); } catch { return false; } };
const dati = url => new URL(url, location.href).pathname.endsWith('/dati.json');
self.addEventListener('install', e => {
  self.skipWaiting();
  e.waitUntil(caches.open(DA_PARTE).then(c => Promise.allSettled(PEZZI.map(async u => {
    const r = await fetch(u, {cache: 'no-cache'});
    if (r.ok && (!dati(u) || await buoni(r))) await c.put(u, r);
  }))));
});
// Le raccolte delle versioni di prima si buttano; quelle di altre pagine dello stesso sito non si toccano.
self.addEventListener('activate', e => e.waitUntil((async () => {
  for (const k of await caches.keys()) if (k.startsWith('atlas-oggi-') && k !== DA_PARTE) await caches.delete(k);
  await self.clients.claim();
})()));
self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET' || new URL(e.request.url).origin !== location.origin) return;
  e.respondWith((async () => {
    const c = await caches.open(DA_PARTE), serbato = () => c.match(e.request, {ignoreSearch: true});
    try {
      const r = await fetch(e.request, {cache: 'no-cache'});  // chiede sempre se c'è una versione nuova: GitHub lascia tenere i file dieci minuti
      if (r.ok && (!dati(e.request.url) || await buoni(r))) { await c.put(e.request, r.clone()); return r; }
      if (r.ok) return r;  // un resoconto monco non si mette da parte e passa com'è: la pagina lo scarta, mostra l'ultimo buono e lo dice
      return (dati(e.request.url) || r.status >= 500) && await serbato() || r;
    } catch { return await serbato() || Response.error(); }
  })());
});
