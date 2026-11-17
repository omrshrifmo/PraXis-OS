// PraXis Command — Offline-First Service Worker
const CACHE_NAME = 'praxis-command-v1';
const ASSETS = [
  '/web/command_cockpit.html',
  '/web/genesis_portal.html',
  '/web/time_travel.html',
  '/web/interactive_app.html',
  '/web/kb_prompt_studio.html',
  '/web/motion_studio.html',
  '/web/stitch_preview.html',
  '/web/data_sheet.html',
  '/web/whiteboard.html',
  '/assets/brand/praxis-theme.css',
  '/assets/brand/praxis-icon.svg',
  '/assets/brand/praxis-logo.svg'
];

self.addEventListener('install', (event) => {
  event.waitUntil(
    caches.open(CACHE_NAME).then((cache) => cache.addAll(ASSETS)).then(() => self.skipWaiting())
  );
});

self.addEventListener('activate', (event) => {
  event.waitUntil(self.clients.claim());
});

self.addEventListener('fetch', (event) => {
  if (event.request.method !== 'GET') return;
  event.respondWith(
    caches.match(event.request).then((cached) => {
      return cached || fetch(event.request).catch(() => caches.match('/web/command_cockpit.html'));
    })
  );
});
