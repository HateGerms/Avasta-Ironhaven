// Atlas oggi come app sul telefono. Con la rete si prende sempre tutto dalla rete, come senza questo file;
// quello che arriva resta da parte, e senza rete si mostra l'ultimo resoconto letto.
const DA_PARTE = 'atlas-oggi-1';
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', e => e.waitUntil(self.clients.claim()));
self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET' || new URL(e.request.url).origin !== location.origin) return;
  e.respondWith(fetch(e.request).then(r => {
    if (r.ok) { const copia = r.clone(); caches.open(DA_PARTE).then(c => c.put(e.request, copia)); }
    return r;
  }).catch(async () => (await caches.match(e.request, {ignoreSearch: true})) || Response.error()));
});
