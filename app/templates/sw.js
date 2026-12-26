/* Ne garde que le décor (styles, dessins, police). Jamais les pages ni les données des patients. */
const V = 'myphysio-{{ version }}', HORS = '/hors-ligne';
const DECOR = [HORS, '/static/css/amine.css?v={{ version }}', '/static/js/bonhomme.js?v={{ version }}', '/static/js/commun.js?v={{ version }}'];
self.addEventListener('install', (e) => e.waitUntil(caches.open(V).then((c) => c.addAll(DECOR)).then(() => self.skipWaiting())));
self.addEventListener('activate', (e) => e.waitUntil(caches.keys().then((k) => Promise.all(k.filter((x) => x !== V).map((x) => caches.delete(x)))).then(() => self.clients.claim())));
self.addEventListener('fetch', (e) => {
  const u = new URL(e.request.url);
  if (e.request.method !== 'GET' || u.origin !== location.origin || u.pathname.startsWith('/static/video/')) return;
  if (u.pathname.startsWith('/static/')) e.respondWith(caches.match(e.request).then((r) => r || fetch(e.request).then((n) => { if (n.ok) { const k = n.clone(); caches.open(V).then((c) => c.put(e.request, k)); } return n; })));
  else if (e.request.mode === 'navigate') e.respondWith(fetch(e.request).catch(() => caches.match(HORS)));
});
