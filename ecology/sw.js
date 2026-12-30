const prefix = 'ecology-';
const cacheName = prefix + '72cf57295208';
const root = self.registration.scope;
const assets = ['index.html', 'manifest.webmanifest', 'icon-180.png', 'icon-192.png', 'icon-512.png'];
const urls = assets.map(p => new URL(p, root).href);
self.addEventListener('install', e => e.waitUntil((async () => {
  const cache = await caches.open(cacheName);
  await cache.addAll(urls.map(url => new Request(url, { cache: 'reload' })));
  await self.skipWaiting();
})()));
self.addEventListener('activate', e => e.waitUntil((async () => {
  const keys = await caches.keys();
  await Promise.all(keys.filter(k => k.startsWith(prefix) && k !== cacheName).map(k => caches.delete(k)));
  await self.clients.claim();
})()));
self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET') return;
  const u = new URL(e.request.url);
  u.search = u.hash = '';
  const url = u.href === root ? urls[0] : u.href;
  // Only this course's own directory entry and named assets belong to this worker.
  if (!urls.includes(url)) return;
  e.respondWith((async () => {
    const cache = await caches.open(cacheName);
    const cached = await cache.match(url);
    if (url !== urls[0] && cached) return cached;
    try {
      const response = await fetch(e.request);
      if (response.ok) {
        try { await cache.put(url, response.clone()); } catch (_) {}
        return response;
      }
      return cached || response;
    } catch (_) {
      return cached || Response.error();
    }
  })());
});
