/* Funciona sin conexión: guarda la app, los precios y la vista 3D en el móvil.
   La página y prices.json se piden primero a la red (para tener siempre lo último) y, si no hay conexión, salen de la copia guardada.
   Sube VERSION cuando cambie la lista de archivos de abajo. */
const VERSION = 'despiece-v1';
const BASICOS = [
  './', './index.html', './prices.json', './manifest.webmanifest',
  './icons/icon-192.png', './icons/icon-512.png', './icons/icon-maskable-512.png', './icons/apple-touch-icon.png',
  './vendor/three.module.min.js', './vendor/OrbitControls.js',
];

self.addEventListener('install', (e) => {
  e.waitUntil(caches.open(VERSION).then(c => c.addAll(BASICOS)).then(() => self.skipWaiting()));
});

self.addEventListener('activate', (e) => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== VERSION).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});

const guardar = (req, res) => { if (res && (res.ok || res.type === 'opaque')) { const c = res.clone(); caches.open(VERSION).then(cache => cache.put(req, c)); } return res; };

self.addEventListener('fetch', (e) => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  const propio = url.origin === self.location.origin;
  if (propio && (req.mode === 'navigate' || url.pathname.endsWith('/index.html') || url.pathname.endsWith('/prices.json'))) {
    // Red primero; sin conexión, la copia guardada (la página, aunque lleve #p=… u otros parámetros).
    e.respondWith(fetch(req).then(r => guardar(req.mode === 'navigate' ? './index.html' : req, r))
      .catch(() => caches.match(req, { ignoreSearch: true }).then(r => r || caches.match('./index.html'))));
    return;
  }
  if (propio) {
    e.respondWith(caches.match(req).then(r => r || fetch(req).then(res => guardar(req, res))));
    return;
  }
  if (/fonts\.(googleapis|gstatic)\.com$/.test(url.hostname)) {
    // Tipografías: la copia guardada al momento y se renueva por detrás.
    e.respondWith(caches.match(req).then(r => { const red = fetch(req).then(res => guardar(req, res)).catch(() => r); return r || red; }));
  }
});
