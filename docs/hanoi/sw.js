const C="hanoi-v1";
self.addEventListener("install",e=>{self.skipWaiting();e.waitUntil(caches.open(C).then(c=>c.addAll(["./","index.html","manifest.json","icon-192.png","icon-512.png"].map(u=>new Request(u,{cache:"reload"})))));});
self.addEventListener("activate",e=>e.waitUntil(clients.claim()));
// primero la red, así llegan los cambios; sin conexión usa lo guardado
self.addEventListener("fetch",e=>e.respondWith(fetch(e.request).catch(()=>caches.match(e.request,{ignoreSearch:true}))));
