// Keeps a copy of the game on the device so it also runs without a connection
const NAME='kerbline-1beb14466126',FILES=['./','index.html','manifest.webmanifest','icon-192.png','icon-512.png'];
self.addEventListener('install',e=>e.waitUntil(caches.open(NAME).then(c=>c.addAll(FILES.map(f=>new Request(f,{cache:'reload'})))).then(()=>self.skipWaiting())));
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(n=>n.startsWith('kerbline-')&&n!==NAME).map(n=>caches.delete(n)))).then(()=>self.clients.claim())));
// newest copy first, the saved one when there is no signal
self.addEventListener('fetch',e=>{ if(e.request.method!=='GET'||e.request.url.includes('/sw.js')||new URL(e.request.url).origin!==location.origin) return; e.respondWith(fetch(e.request,{cache:'no-cache'}).then(r=>{ if(r.ok){ const c=r.clone(); caches.open(NAME).then(x=>x.put(e.request,c)); } return r; }).catch(()=>caches.match(e.request,{ignoreSearch:true}).then(r=>r||caches.match('index.html')))); });
