// Atlas oggi come app sul telefono. Con la rete si prende sempre tutto dalla rete, come senza questo file;
// quello che arriva resta da parte, e senza rete si mostra l'ultimo resoconto letto.
// Alla prima apertura si mettono subito da parte tutti i pezzi della pagina: basta averla aperta una volta.
const DA_PARTE = 'atlas-oggi-2';
const PEZZI = ['./', 'index.html', 'pagina.css', 'pagina.js', 'dati.json', 'manifest.webmanifest', 'icona-192.png', 'icona-512.png', 'icona-piena-512.png'];
// Un resoconto buono ha il turno, i turni e le persone: uno monco non prende il posto dell'ultimo buono.
const buoni = async r => { try { const d = await r.clone().json(); return !!(d && d.turno && d.turno.id && Array.isArray(d.turni) && Array.isArray(d.persone)); } catch { return false; } };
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
      const r = await fetch(e.request);
      if (r.ok && (!dati(e.request.url) || await buoni(r))) { await c.put(e.request, r.clone()); return r; }
      return (dati(e.request.url) || r.status >= 500) && await serbato() || r;
    } catch { return await serbato() || Response.error(); }
  })());
});
