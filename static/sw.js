// Service Worker para SB Cosméticos PWA
const CACHE_NAME = 'sb-cosmeticos-v1';

const urlsToCache = [
    '/',
    '/static/img/logo.png',
    '/static/admin/admin_personalizado.css',
];

// Instalar el Service Worker
self.addEventListener('install', function(event) {
    event.waitUntil(
        caches.open(CACHE_NAME)
            .then(function(cache) {
                console.log('Cache abierto');
                return cache.addAll(urlsToCache);
            })
    );
});

// Estrategia: Network first, fallback to cache
self.addEventListener('fetch', function(event) {
    event.respondWith(
        fetch(event.request)
            .then(function(response) {
                // Guardar en cache la respuesta
                let responseClone = response.clone();
                caches.open(CACHE_NAME).then(function(cache) {
                    cache.put(event.request, responseClone);
                });
                return response;
            })
            .catch(function() {
                return caches.match(event.request);
            })
    );
});